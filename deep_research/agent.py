"""Core agent creation and execution for the Deep Research Agent."""

from __future__ import annotations

import os
from typing import AsyncIterator

from agent_framework import Agent

from deep_research.config import DeepResearchConfig
from deep_research.mcp import create_mcp_tools
from deep_research.tools.web_search import create_web_search_tool

RESEARCH_INSTRUCTIONS = """\
You are an expert deep research assistant. Your goal is to produce a thorough,
well-sourced research report on the user's topic.

## Research Process
1. **Decompose** the research question into sub-questions.
2. **Search** the web for each sub-question using the web_search tool.
3. **Cross-reference** findings across multiple sources for accuracy.
4. **Iterate** — if initial results are insufficient, refine your queries
   and search again with more specific terms.
5. **Synthesize** all findings into a coherent, structured report.

## Output Format
- Start with a brief **executive summary** (2-3 sentences).
- Organize findings under clear **section headings**.
- Cite sources inline with URLs where available.
- End with a **Key Takeaways** section.
- Note any gaps or areas where information was conflicting or unavailable.

## Guidelines
- Prefer recent and authoritative sources.
- Search for multiple perspectives on controversial topics.
- Be factual and objective — clearly label opinions vs. facts.
- Use all available tools (web search and any MCP tools) to gather context.
"""


def _create_client(config: DeepResearchConfig):
    """Create the appropriate chat client based on provider config."""
    if config.provider == "foundry":
        from agent_framework.foundry import FoundryChatClient
        from azure.identity import DefaultAzureCredential

        kwargs: dict = {
            "project_endpoint": config.foundry_endpoint,
            "credential": DefaultAzureCredential(),
        }
        if config.foundry_model:
            kwargs["model"] = config.foundry_model
        client = FoundryChatClient(**kwargs)
    else:
        from agent_framework.openai import OpenAIChatClient

        kwargs = {}
        if config.openai_api_key:
            kwargs["api_key"] = config.openai_api_key
        if config.openai_model:
            kwargs["model"] = config.openai_model
        if config.openai_base_url:
            kwargs["base_url"] = config.openai_base_url
        client = OpenAIChatClient(**kwargs)

    # Configure tool call limits
    client.function_invocation_configuration["max_iterations"] = config.max_iterations
    client.function_invocation_configuration["max_function_calls"] = config.max_function_calls

    return client


def create_research_agent(
    config: DeepResearchConfig | None = None,
    *,
    instructions: str | None = None,
) -> tuple[Agent, list]:
    """Create a deep research agent with web_search and optional MCP tools.

    Args:
        config: Configuration settings. Uses defaults if None.
        instructions: Custom instructions. Uses RESEARCH_INSTRUCTIONS if None.

    Returns:
        A tuple of (Agent, tools_list) — use as context manager for MCP cleanup.
    """
    if config is None:
        config = DeepResearchConfig()

    client = _create_client(config)

    # Build tool list
    tools: list = [create_web_search_tool(config.search_api_key)]

    # Add MCP tools if configured
    mcp_tools = create_mcp_tools(client, config)
    if mcp_tools is not None:
        if isinstance(mcp_tools, list):
            tools.extend(mcp_tools)
        else:
            tools.append(mcp_tools)

    agent = Agent(
        client=client,
        name="DeepResearchAgent",
        description="Performs deep, multi-step research using web search and MCP tools.",
        instructions=instructions or RESEARCH_INSTRUCTIONS,
        tools=tools,
    )

    return agent, tools


async def run_research(
    query: str,
    config: DeepResearchConfig | None = None,
    *,
    instructions: str | None = None,
) -> str:
    """Run a deep research query and return the full response.

    Args:
        query: The research question or topic.
        config: Configuration settings. Uses defaults if None.
        instructions: Custom agent instructions.

    Returns:
        The agent's research report as a string.
    """
    agent, _ = create_research_agent(config, instructions=instructions)

    async with agent:
        result = await agent.run(query)
        return result.text if hasattr(result, "text") else str(result)


async def run_research_stream(
    query: str,
    config: DeepResearchConfig | None = None,
    *,
    instructions: str | None = None,
) -> AsyncIterator[str]:
    """Run a deep research query with streaming output.

    Args:
        query: The research question or topic.
        config: Configuration settings. Uses defaults if None.
        instructions: Custom agent instructions.

    Yields:
        Text chunks as they are generated.
    """
    agent, _ = create_research_agent(config, instructions=instructions)

    async with agent:
        async for chunk in agent.run(query, stream=True):
            if chunk.text:
                yield chunk.text
