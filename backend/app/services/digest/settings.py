"""
Настройки Telegram-дайджеста (время по компании).
"""
from __future__ import annotations

DEFAULT_DIGEST_TIME_MSK = "08:00"

ALLOWED_DIGEST_TIMES_MSK = frozenset(
    {"07:30", "08:00", "08:30", "09:00", "09:30"}
)


def normalize_digest_time(value: str | None) -> str:
    if value and value in ALLOWED_DIGEST_TIMES_MSK:
        return value
    return DEFAULT_DIGEST_TIME_MSK


def digest_time_from_settings(settings_json: dict | None) -> str:
    if not settings_json:
        return DEFAULT_DIGEST_TIME_MSK
    return normalize_digest_time(settings_json.get("telegram_digest_time"))
