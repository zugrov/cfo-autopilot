"""
LLMAdapter — вызов LLM через llm-router (см. репозиторий llm-router, POST /v1/complete).

Логика:
- extraction (извлечение из PDF/DOCX) и financial_analysis (AI-чат) идут через llm-router —
  он сам выбирает модель по task_type, делает retry/fallback и логирует расходы.
- _call_openrouter/_call_yandexgpt и circuit breaker (_should_use_fallback/_record_openrouter_*)
  оставлены в файле как временная страховка на случай отката llm-router — новым кодом не
  вызываются, удаление — отдельным follow-up после подтверждённой стабильности в проде.
- PII redact перед отправкой
- Кеш ответов ask_llm по (company_id, user_id, task_type, prompt_hash, system_hash, model_policy_version)
"""
from __future__ import annotations

import hashlib
import re
import time

import httpx

from app.core.config import get_settings

settings = get_settings()

# Простой in-memory кеш (в production: Redis)
_response_cache: dict[str, dict] = {}

# Метрика деградации OpenRouter
_openrouter_errors = 0
_openrouter_last_check = time.time()
_USE_FALLBACK = False


def _should_use_fallback() -> bool:
    global _USE_FALLBACK
    return _USE_FALLBACK


def _record_openrouter_error() -> None:
    global _openrouter_errors, _USE_FALLBACK
    _openrouter_errors += 1
    if _openrouter_errors >= 3:
        _USE_FALLBACK = True


def _record_openrouter_success() -> None:
    global _openrouter_errors, _USE_FALLBACK
    _openrouter_errors = max(0, _openrouter_errors - 1)
    if _openrouter_errors == 0:
        _USE_FALLBACK = False


# Regex для PII redaction
_PII_PATTERNS = [
    (re.compile(r"\b\d{10}\b"), "[ИНН]"),           # ИНН 10 цифр
    (re.compile(r"\b\d{12}\b"), "[ИНН]"),           # ИНН 12 цифр (физлицо)
    (re.compile(r"\b\d{4}\s\d{6}\b"), "[ПАСПОРТ]"),  # Серия номер паспорта
]


def redact_pii(text: str) -> str:
    """Маскирует ИНН, паспортные данные из текста."""
    for pattern, replacement in _PII_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


# Версия модельной политики llm-router — увеличивать вручную при смене таблицы
# primary/fallback моделей в routing.py, чтобы старые закэшированные ответы инвалидировались.
MODEL_POLICY_VERSION = "1"


def _cache_key(
    company_id: str,
    user_id: str,
    task_type: str,
    prompt: str,
    system: str,
) -> str:
    """Ключ кэша ответов ask_llm. company_id/user_id разделяют кэш между компаниями и
    пользователями, prompt уже включает контекст компании (см. ask_llm), поэтому отдельная
    data_version не нужна — при изменении данных компании меняется сам prompt."""
    prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
    system_hash = hashlib.sha256(system.encode()).hexdigest()
    raw = f"{company_id}|{user_id}|{task_type}|{prompt_hash}|{system_hash}|{MODEL_POLICY_VERSION}"
    return hashlib.sha256(raw.encode()).hexdigest()


def _is_configured_api_key(value: str) -> bool:
    if not value or not value.strip():
        return False
    return not value.strip().lower().startswith("your-")


def _llm_unavailable_message() -> str:
    return (
        "PDF/DOCX/MD требуют LLM (llm-router). "
        "Загрузите CSV или Excel, либо настройте LLM_ROUTER_INTERNAL_SECRET на сервере."
    )


class LlmRouterError(Exception):
    """Ошибка ответа llm-router (см. репозиторий llm-router, POST /v1/complete)."""

    def __init__(self, error_code: str | None, message: str):
        self.error_code = error_code
        super().__init__(message)


async def _call_llm_router(task_type: str, prompt: str, system: str, max_tokens: int = 500) -> str:
    """Единая точка вызова LLM — заменяет прямые вызовы OpenRouter/YandexGPT ниже.
    llm-router сам выбирает модель по task_type и делает retry/fallback на технических ошибках.
    """
    timeout = 60.0 if max_tokens > 500 else 20.0
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            f"{settings.llm_router_url}/v1/complete",
            headers={"X-Internal-Secret": settings.llm_router_internal_secret},
            json={
                "project": "cfo-autopilot",
                "task_type": task_type,
                "system": system,
                "prompt": prompt,
                "max_tokens": max_tokens,
            },
        )
        if resp.status_code >= 400:
            error_code = None
            try:
                error_code = resp.json().get("detail", {}).get("error_code")
            except ValueError:
                pass
            raise LlmRouterError(error_code, f"llm-router вернул HTTP {resp.status_code}")
        return resp.json()["content"]


async def _call_openrouter(prompt: str, system: str, max_tokens: int = 500) -> str:
    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://cfo-autopilot.ru",
    }
    payload = {
        "model": settings.openrouter_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.0 if max_tokens > 500 else 0.1,
    }
    timeout = 30.0 if max_tokens > 500 else 14.0
    start = time.time()
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            f"{settings.openrouter_base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        elapsed = time.time() - start
        if elapsed > 12:
            _record_openrouter_error()
        else:
            _record_openrouter_success()
        return resp.json()["choices"][0]["message"]["content"]


async def _call_yandexgpt(prompt: str, system: str, max_tokens: int = 500) -> str:
    headers = {
        "Authorization": f"Api-Key {settings.yandex_gpt_api_key}",
        "Content-Type": "application/json",
        "x-folder-id": settings.yandex_gpt_folder_id,
    }
    payload = {
        "modelUri": f"gpt://{settings.yandex_gpt_folder_id}/yandexgpt/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.0 if max_tokens > 500 else 0.1,
            "maxTokens": max_tokens,
        },
        "messages": [
            {"role": "system", "text": system},
            {"role": "user", "text": prompt},
        ],
    }
    timeout = 30.0 if max_tokens > 500 else 14.0
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        return resp.json()["result"]["alternatives"][0]["message"]["text"]


def _local_fallback_answer(question: str, context: str) -> str:
    """Ответ без LLM — по контексту из БД (MVP без ключей)."""
    q = question.lower()
    if not context or context == "Данные не загружены":
        return "Загрузите банковскую выписку, чтобы я мог ответить по вашим цифрам."

    if any(w in q for w in ("сколько", "остат", "счет", "счёт", "денег")):
        for line in context.split("\n"):
            if "Остаток" in line:
                return line

    if any(w in q for w in ("разрыв", "дефицит", "кассов")):
        for line in context.split("\n"):
            if "разрыв" in line.lower():
                return line
        return "По текущим данным кассовый разрыв в ближайшие 30 дней не прогнозируется."

    if any(w in q for w in ("изменил", "почему", "7 дней", "недел")):
        return f"Кратко по данным:\n{context}"

    return f"По имеющимся данным:\n{context}"


async def extract_structured_json(
    prompt: str,
    system: str,
    max_tokens: int = 4000,
) -> str:
    """
    Запрос к llm-router для извлечения структурированных данных (JSON) из PDF/DOCX.
    task_type=extraction — модель (GLM 5.3 Flash / DeepSeek V4 Pro) выбирает llm-router.
    """
    clean_prompt = redact_pii(prompt)
    clean_system = redact_pii(system)

    if not _is_configured_api_key(settings.llm_router_internal_secret):
        raise ValueError(_llm_unavailable_message())

    try:
        return await _call_llm_router("extraction", clean_prompt, clean_system, max_tokens)
    except LlmRouterError:
        raise ValueError(_llm_unavailable_message())
    except httpx.RequestError:
        raise ValueError("LLM временно недоступен. Попробуйте CSV или Excel.")


async def ask_llm(
    question: str,
    context: str,
    company_id: str,
    user_id: str,
) -> dict:
    """
    Задаёт финансовый вопрос через llm-router (task_type=financial_analysis) с кешированием
    и PII redact. При недоступности llm-router — локальный fallback без LLM (последний рубеж).
    Возвращает {answer, provider, cached}.
    """
    clean_question = redact_pii(question)
    clean_context = redact_pii(context)

    system = (
        "Ты — финансовый аналитик компании. Отвечай кратко (2-3 предложения) "
        "только на основе предоставленных данных. "
        "Если данных недостаточно, скажи: 'Не могу ответить по имеющимся данным.'"
    )
    prompt = f"Данные компании:\n{clean_context}\n\nВопрос: {clean_question}"

    cache_k = _cache_key(company_id, user_id, "financial_analysis", prompt, system)
    if cache_k in _response_cache:
        cached = _response_cache[cache_k]
        return {**cached, "cached": True}

    if not _is_configured_api_key(settings.llm_router_internal_secret):
        result = {
            "answer": _local_fallback_answer(clean_question, clean_context),
            "provider": "local",
        }
        _response_cache[cache_k] = result
        return {**result, "cached": False}

    try:
        answer = await _call_llm_router("financial_analysis", prompt, system, max_tokens=500)
        provider = "llm-router"
    except Exception:
        answer = _local_fallback_answer(clean_question, clean_context)
        provider = "local"

    result = {"answer": answer, "provider": provider}
    _response_cache[cache_k] = result
    return {**result, "cached": False}
