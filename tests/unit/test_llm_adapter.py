"""Unit-тесты LLM adapter — конфигурация ключей и ошибки импорта."""
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.services.llm.adapter import (
    _is_configured_api_key,
    extract_structured_json,
)


class TestConfiguredApiKey:
    def test_empty_is_not_configured(self):
        assert not _is_configured_api_key("")
        assert not _is_configured_api_key("   ")

    def test_placeholder_is_not_configured(self):
        assert not _is_configured_api_key("your-yandex-key")
        assert not _is_configured_api_key("your-folder-id")

    def test_real_key_is_configured(self):
        assert _is_configured_api_key("sk-or-v1-abc123")


@pytest.mark.asyncio
async def test_extract_structured_json_maps_http_error_to_value_error():
    response = httpx.Response(403, request=httpx.Request("POST", "https://example.com"))
    with patch("app.services.llm.adapter.settings") as mock_settings:
        mock_settings.openrouter_api_key = "sk-or-v1-test"
        mock_settings.yandex_gpt_api_key = "your-yandex-key"
        mock_settings.yandex_gpt_folder_id = "your-folder-id"
        mock_settings.openrouter_base_url = "https://openrouter.ai/api/v1"
        mock_settings.openrouter_model = "anthropic/claude-sonnet-4-5"
        with patch(
            "app.services.llm.adapter._call_openrouter",
            new=AsyncMock(side_effect=httpx.HTTPStatusError("Forbidden", request=response.request, response=response)),
        ):
            with pytest.raises(ValueError, match="PDF/DOCX"):
                await extract_structured_json("prompt", "system")
