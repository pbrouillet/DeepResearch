"""Tests for DeepResearchConfig."""

from __future__ import annotations

import os

import pytest

from deep_research.config import DeepResearchConfig


class TestDefaults:
    def test_default_provider(self, monkeypatch):
        monkeypatch.delenv("DEEP_RESEARCH_PROVIDER", raising=False)
        config = DeepResearchConfig()
        assert config.provider == "openai"

    def test_default_iterations(self, monkeypatch):
        monkeypatch.delenv("DEEP_RESEARCH_MAX_ITERATIONS", raising=False)
        config = DeepResearchConfig()
        assert config.max_iterations == 10

    def test_default_function_calls(self, monkeypatch):
        monkeypatch.delenv("DEEP_RESEARCH_MAX_FUNCTION_CALLS", raising=False)
        config = DeepResearchConfig()
        assert config.max_function_calls == 25

    def test_default_mcp_name(self, monkeypatch):
        monkeypatch.delenv("DEEP_RESEARCH_MCP_NAME", raising=False)
        config = DeepResearchConfig()
        assert config.mcp_name == "MCP"

    def test_mcp_not_configured(self, monkeypatch):
        monkeypatch.delenv("DEEP_RESEARCH_MCP_URL", raising=False)
        monkeypatch.delenv("DEEP_RESEARCH_MCP_HEADERS", raising=False)
        config = DeepResearchConfig()
        assert config.mcp_url is None
        assert config.mcp_headers is None


class TestOverrides:
    def test_override_provider(self):
        config = DeepResearchConfig(provider="foundry")
        assert config.provider == "foundry"

    def test_override_limits(self):
        config = DeepResearchConfig(max_iterations=5, max_function_calls=10)
        assert config.max_iterations == 5
        assert config.max_function_calls == 10

    def test_override_mcp(self):
        config = DeepResearchConfig(
            mcp_url="https://example.com/mcp/",
            mcp_headers={"Authorization": "Bearer test"},
        )
        assert config.mcp_url == "https://example.com/mcp/"
        assert config.mcp_headers == {"Authorization": "Bearer test"}


class TestMCPHeadersParsing:
    def test_json_string_headers(self, monkeypatch):
        monkeypatch.setenv(
            "DEEP_RESEARCH_MCP_HEADERS", '{"Authorization": "Bearer tok123"}'
        )
        config = DeepResearchConfig(mcp_url="https://example.com/mcp/")
        assert config.mcp_headers == {"Authorization": "Bearer tok123"}

    def test_dict_headers(self):
        config = DeepResearchConfig(
            mcp_headers={"X-Custom": "value"},
        )
        assert config.mcp_headers == {"X-Custom": "value"}


class TestValidation:
    def test_min_iterations(self):
        with pytest.raises(ValueError):
            DeepResearchConfig(max_iterations=-1)

    def test_min_function_calls(self):
        with pytest.raises(ValueError):
            DeepResearchConfig(max_function_calls=-1)
