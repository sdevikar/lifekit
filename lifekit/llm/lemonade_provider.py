"""lifekit.llm.lemonade_provider -- Lemonade backend for the provider protocol.

Lemonade serves the OpenAI chat-completions shape at ``<baseURL>/chat/completions``
(the same ``/api/v1`` endpoint OpenCode's own settings use), so this reuses the
OpenRouter transport. Lemonade ignores the bearer token, so no key is needed.
"""
from __future__ import annotations

from lifekit.llm.config import DEFAULT_LEMONADE_BASE_URL
from lifekit.llm.openrouter_provider import OpenRouterProvider


class LemonadeProvider(OpenRouterProvider):
    def __init__(self, base_url: str | None = None):
        super().__init__(api_key="lemonade", base_url=base_url or DEFAULT_LEMONADE_BASE_URL)
