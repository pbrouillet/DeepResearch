"""Tests for agent creation."""

from __future__ import annotations

import sys
from types import ModuleType
from unittest.mock import MagicMock, patch

import pytest

from deep_research.config import DeepResearchConfig


class TestAgentConfig:
    def test_config_for_openai(self):
        config = DeepResearchConfig(provider="openai", max_iterations=5, max_function_calls=10)
        assert config.provider == "openai"
        assert config.max_iterations == 5
        assert config.max_function_calls == 10

    def test_config_for_foundry(self):
        config = DeepResearchConfig(
            provider="foundry",
            foundry_endpoint="https://test.services.ai.azure.com",
            foundry_model="gpt-4o",
        )
        assert config.provider == "foundry"
        assert config.foundry_endpoint == "https://test.services.ai.azure.com"

    def test_config_with_mcp(self):
        config = DeepResearchConfig(
            mcp_url="https://api.githubcopilot.com/mcp/",
            mcp_headers={"Authorization": "Bearer test"},
            mcp_name="GitHub",
        )
        assert config.mcp_url == "https://api.githubcopilot.com/mcp/"
        assert config.mcp_name == "GitHub"


class TestAgentCreation:
    """Test agent factory with mocked agent_framework."""

    def _setup_mock_framework(self):
        """Install mock agent_framework modules and return mocks."""
        mock_af = ModuleType("agent_framework")
        mock_af.Agent = MagicMock(name="Agent")
        mock_af.tool = MagicMock(name="tool", side_effect=lambda **kw: lambda fn: fn)

        mock_openai = ModuleType("agent_framework.openai")
        mock_client_instance = MagicMock()
        mock_client_instance.function_invocation_configuration = {}
        mock_client_instance.get_mcp_tool = MagicMock(return_value="mcp_tool_obj")
        mock_openai.OpenAIChatClient = MagicMock(return_value=mock_client_instance)

        sys.modules["agent_framework"] = mock_af
        sys.modules["agent_framework.openai"] = mock_openai

        return mock_openai.OpenAIChatClient, mock_client_instance, mock_af.Agent

    def teardown_method(self):
        for mod in list(sys.modules):
            if mod.startswith("agent_framework"):
                del sys.modules[mod]
        # Force re-import
        for mod in list(sys.modules):
            if mod.startswith("deep_research.agent") or mod.startswith("deep_research.mcp") or mod.startswith("deep_research.tools"):
                del sys.modules[mod]

    def test_openai_client_receives_api_key_and_model(self):
        MockClient, mock_instance, MockAgent = self._setup_mock_framework()

        from deep_research.agent import _create_client

        config = DeepResearchConfig(
            provider="openai",
            openai_api_key="sk-test-key",
            openai_model="gpt-4o-mini",
            max_iterations=7,
            max_function_calls=15,
        )
        client = _create_client(config)

        MockClient.assert_called_once_with(api_key="sk-test-key", model="gpt-4o-mini")
        assert client.function_invocation_configuration["max_iterations"] == 7
        assert client.function_invocation_configuration["max_function_calls"] == 15

    def test_openai_client_no_args_when_not_configured(self):
        MockClient, mock_instance, MockAgent = self._setup_mock_framework()

        from deep_research.agent import _create_client

        config = DeepResearchConfig(provider="openai", max_iterations=3, max_function_calls=5)
        _create_client(config)

        MockClient.assert_called_once_with()

    def test_function_invocation_limits_wired(self):
        MockClient, mock_instance, MockAgent = self._setup_mock_framework()

        from deep_research.agent import _create_client

        config = DeepResearchConfig(max_iterations=20, max_function_calls=50)
        client = _create_client(config)

        assert client.function_invocation_configuration["max_iterations"] == 20
        assert client.function_invocation_configuration["max_function_calls"] == 50


class TestResearchInstructions:
    def test_instructions_content(self):
        # Use ast to read the instructions without importing agent_framework
        import ast

        with open("deep_research/agent.py") as f:
            tree = ast.parse(f.read())

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "RESEARCH_INSTRUCTIONS":
                        value = ast.literal_eval(node.value)
                        assert "deep research" in value.lower()
                        assert "web_search" in value
                        assert "executive summary" in value.lower()
                        return

        pytest.fail("RESEARCH_INSTRUCTIONS not found in agent.py")
