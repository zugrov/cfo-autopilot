"""Unit-тесты LLM adapter — вызов llm-router, конфигурация ключей, кэш ask_llm."""
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.services.llm.adapter import (
    LlmRouterError,
    _call_llm_router,
    _is_configured_api_key,
    ask_llm,
    extract_structured_json,
)


class _FakeAsyncClient:
    """Заглушка httpx.AsyncClient для мока POST-запроса к llm-router без реальной сети."""

    def __init__(self, response: httpx.Response):
        self._response = response

    async def __aenter__(self) -> "_FakeAsyncClient":
        return self

    async def __aexit__(self, *exc_info) -> bool:
        return False

    async def post(self, *args, **kwargs) -> httpx.Response:
        return self._response


class TestConfiguredApiKey:
    def test_empty_is_not_configured(self):
        assert not _is_configured_api_key("")
        assert not _is_configured_api_key("   ")

    def test_placeholder_is_not_configured(self):
        assert not _is_configured_api_key("your-yandex-key")
        assert not _is_configured_api_key("your-folder-id")

    def test_real_key_is_configured(self):
        assert _is_configured_api_key("sk-or-v1-abc123")


class TestCallLlmRouter:
    @pytest.mark.asyncio
    async def test_success_returns_content(self):
        response = httpx.Response(
            200,
            json={
                "request_id": "r1",
                "content": "42",
                "model_requested": "z-ai/glm-5.3-flash",
                "model_actual": "z-ai/glm-5.3-flash",
            },
        )
        with patch(
            "app.services.llm.adapter.httpx.AsyncClient",
            return_value=_FakeAsyncClient(response),
        ):
            content = await _call_llm_router("extraction", "prompt", "system", 100)
        assert content == "42"

    @pytest.mark.asyncio
    async def test_error_response_raises_llm_router_error_with_code(self):
        # llm-router оборачивает ошибку через FastAPI HTTPException(detail={...}) —
        # реальное тело ответа: {"detail": {"request_id": ..., "error_code": ...}}.
        response = httpx.Response(
            502, json={"detail": {"request_id": "r2", "error_code": "MODEL_UNAVAILABLE"}}
        )
        with patch(
            "app.services.llm.adapter.httpx.AsyncClient",
            return_value=_FakeAsyncClient(response),
        ):
            with pytest.raises(LlmRouterError) as exc_info:
                await _call_llm_router("extraction", "prompt", "system", 100)
        assert exc_info.value.error_code == "MODEL_UNAVAILABLE"

    @pytest.mark.asyncio
    async def test_unauthorized_raises_llm_router_error(self):
        response = httpx.Response(401, json={"detail": {"error_code": "UNAUTHORIZED"}})
        with patch(
            "app.services.llm.adapter.httpx.AsyncClient",
            return_value=_FakeAsyncClient(response),
        ):
            with pytest.raises(LlmRouterError) as exc_info:
                await _call_llm_router("extraction", "prompt", "system", 100)
        assert exc_info.value.error_code == "UNAUTHORIZED"


class TestExtractStructuredJson:
    @pytest.mark.asyncio
    async def test_not_configured_raises_value_error(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = ""
            with pytest.raises(ValueError, match="llm-router"):
                await extract_structured_json("prompt", "system")

    @pytest.mark.asyncio
    async def test_router_error_maps_to_value_error(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(side_effect=LlmRouterError("MODEL_UNAVAILABLE", "boom")),
            ):
                with pytest.raises(ValueError, match="llm-router"):
                    await extract_structured_json("prompt", "system")

    @pytest.mark.asyncio
    async def test_network_error_maps_to_value_error(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(side_effect=httpx.ConnectError("boom")),
            ):
                with pytest.raises(ValueError, match="временно недоступен"):
                    await extract_structured_json("prompt", "system")

    @pytest.mark.asyncio
    async def test_success_returns_content(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(return_value='{"type": "bank_statement"}'),
            ):
                result = await extract_structured_json("prompt", "system")
        assert result == '{"type": "bank_statement"}'


class TestAskLlmCache:
    @pytest.mark.asyncio
    async def test_different_companies_do_not_share_cache(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            answers = iter(["ответ-компании-A", "ответ-компании-B"])
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(side_effect=lambda *a, **kw: next(answers)),
            ) as mock_call:
                r1 = await ask_llm(
                    "Сколько денег на счету у companyA?", "контекст-А",
                    company_id="company-a", user_id="user-1",
                )
                r2 = await ask_llm(
                    "Сколько денег на счету у companyA?", "контекст-А",
                    company_id="company-b", user_id="user-1",
                )
        assert r1["answer"] != r2["answer"]
        assert mock_call.call_count == 2

    @pytest.mark.asyncio
    async def test_different_users_same_company_do_not_share_cache(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(return_value="ответ"),
            ) as mock_call:
                await ask_llm(
                    "Вопрос про разных пользователей одной компании", "контекст",
                    company_id="company-e", user_id="user-1",
                )
                await ask_llm(
                    "Вопрос про разных пользователей одной компании", "контекст",
                    company_id="company-e", user_id="user-2",
                )
        assert mock_call.call_count == 2

    @pytest.mark.asyncio
    async def test_same_params_hit_cache_on_second_call(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(return_value="ответ"),
            ) as mock_call:
                r1 = await ask_llm(
                    "Уникальный вопрос про кэш", "контекст",
                    company_id="company-c", user_id="user-1",
                )
                r2 = await ask_llm(
                    "Уникальный вопрос про кэш", "контекст",
                    company_id="company-c", user_id="user-1",
                )
        assert r1["cached"] is False
        assert r2["cached"] is True
        assert mock_call.call_count == 1

    @pytest.mark.asyncio
    async def test_not_configured_uses_local_fallback(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = ""
            result = await ask_llm(
                "Вопрос без настроенного llm-router", "Данные не загружены",
                company_id="company-d", user_id="user-1",
            )
        assert result["provider"] == "local"

    @pytest.mark.asyncio
    async def test_router_failure_falls_back_to_local_answer(self):
        with patch("app.services.llm.adapter.settings") as mock_settings:
            mock_settings.llm_router_internal_secret = "secret"
            with patch(
                "app.services.llm.adapter._call_llm_router",
                new=AsyncMock(side_effect=httpx.ConnectError("boom")),
            ):
                result = await ask_llm(
                    "Вопрос при недоступном llm-router", "Данные не загружены",
                    company_id="company-f", user_id="user-1",
                )
        assert result["provider"] == "local"
