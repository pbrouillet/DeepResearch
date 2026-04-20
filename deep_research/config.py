"""Configuration for the Deep Research Agent."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass
class DeepResearchConfig:
    """Settings loaded from environment variables / .env file or constructor args."""

    # Provider selection
    provider: str = ""
    # OpenAI settings
    openai_api_key: str | None = None
    openai_model: str | None = None
    openai_base_url: str | None = None
    # Azure AI Foundry settings
    foundry_endpoint: str | None = None
    foundry_model: str | None = None
    # Tool call limits
    max_iterations: int = 0
    max_function_calls: int = 0
    # Web search
    search_api_key: str | None = None
    # MCP configuration
    mcp_url: str | None = None
    mcp_headers: dict[str, str] | None = None
    mcp_name: str = ""

    def __post_init__(self):
        """Fill unset fields from environment variables."""
        def _env(key: str, default: str = "") -> str:
            return os.environ.get(key, default)

        if not self.provider:
            self.provider = _env("DEEP_RESEARCH_PROVIDER", "openai")
        if self.openai_api_key is None:
            val = _env("OPENAI_API_KEY")
            self.openai_api_key = val or None
        if self.openai_model is None:
            val = _env("OPENAI_MODEL")
            self.openai_model = val or None
        if self.openai_base_url is None:
            val = _env("OPENAI_BASE_URL", _env("OPENAI_API_BASE"))
            self.openai_base_url = val or None
        if self.foundry_endpoint is None:
            val = _env("DEEP_RESEARCH_FOUNDRY_ENDPOINT")
            self.foundry_endpoint = val or None
        if self.foundry_model is None:
            val = _env("DEEP_RESEARCH_FOUNDRY_MODEL")
            self.foundry_model = val or None
        if self.max_iterations == 0:
            self.max_iterations = int(_env("DEEP_RESEARCH_MAX_ITERATIONS", "10"))
        if self.max_function_calls == 0:
            self.max_function_calls = int(_env("DEEP_RESEARCH_MAX_FUNCTION_CALLS", "25"))
        if self.search_api_key is None:
            val = _env("DEEP_RESEARCH_SEARCH_API_KEY")
            self.search_api_key = val or None
        if self.mcp_url is None:
            val = _env("DEEP_RESEARCH_MCP_URL")
            self.mcp_url = val or None
        if self.mcp_headers is None:
            raw = _env("DEEP_RESEARCH_MCP_HEADERS")
            if raw:
                self.mcp_headers = json.loads(raw)
        if not self.mcp_name:
            self.mcp_name = _env("DEEP_RESEARCH_MCP_NAME", "MCP")

        # Validation
        if self.max_iterations < 1:
            raise ValueError("max_iterations must be >= 1")
        if self.max_function_calls < 1:
            raise ValueError("max_function_calls must be >= 1")
