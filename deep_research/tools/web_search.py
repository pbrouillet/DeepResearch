"""Built-in web_search tool for the Deep Research Agent."""

from __future__ import annotations

from typing import Annotated

from agent_framework import tool

_BING_SEARCH_ENDPOINT = "https://api.bing.microsoft.com/v7.0/search"


def create_web_search_tool(api_key: str | None = None):
    """Create a web_search tool pre-configured with an API key.

    Returns the @tool-decorated function with the API key bound via closure.
    """
    bound_key = api_key or ""

    @tool(approval_mode="never_require")
    async def web_search(
        query: Annotated[str, "The search query to look up on the web."],
    ) -> str:
        """Search the web for information on a topic. Returns titles, snippets, and URLs."""
        if not bound_key:
            return (
                f"[web_search] No search API key configured. "
                f"Would have searched for: '{query}'. "
                f"Set DEEP_RESEARCH_SEARCH_API_KEY to enable live web search."
            )

        import httpx

        headers = {"Ocp-Apim-Subscription-Key": bound_key}
        params = {"q": query, "count": "5", "textDecorations": "false", "textFormat": "Raw"}

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(_BING_SEARCH_ENDPOINT, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()

        results: list[str] = []
        for page in data.get("webPages", {}).get("value", []):
            title = page.get("name", "")
            snippet = page.get("snippet", "")
            url = page.get("url", "")
            results.append(f"- **{title}**\n  {snippet}\n  {url}")

        if not results:
            return f"[web_search] No results found for: '{query}'"

        return f"[web_search] Results for '{query}':\n\n" + "\n\n".join(results)

    return web_search
