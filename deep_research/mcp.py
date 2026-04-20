"""MCP tool integration for the Deep Research Agent."""

from __future__ import annotations

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from deep_research.config import DeepResearchConfig


def create_mcp_tools(
    client: Any,
    config: DeepResearchConfig,
) -> Any | None:
    """Create remote MCP tools from configuration.

    Uses ``client.get_mcp_tool(...)`` to connect to a remote MCP server.
    Returns the MCP tool object suitable for passing to Agent(tools=...),
    or None if MCP is not configured.
    """
    if not config.mcp_url:
        return None

    mcp_tool = client.get_mcp_tool(
        name=config.mcp_name,
        url=config.mcp_url,
        headers=config.mcp_headers or {},
        approval_mode="never_require",
    )
    return mcp_tool
