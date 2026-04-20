"""CLI interface for the Deep Research Agent."""

from __future__ import annotations

import asyncio
import sys

import click

from deep_research.config import DeepResearchConfig


@click.group()
@click.version_option(version="0.1.0", prog_name="deep-research")
def cli():
    """Deep Research Agent — multi-step research using web search and MCP tools."""


@cli.command()
@click.argument("query")
@click.option(
    "--provider",
    type=click.Choice(["openai", "foundry"]),
    default=None,
    help="LLM provider (default: from config/env)",
)
@click.option(
    "--max-iterations",
    type=int,
    default=None,
    help="Max LLM roundtrips (default: 10)",
)
@click.option(
    "--max-tool-calls",
    type=int,
    default=None,
    help="Max total tool invocations (default: 25)",
)
@click.option(
    "--mcp-url",
    type=str,
    default=None,
    help="Remote MCP server URL",
)
@click.option(
    "--stream/--no-stream",
    default=True,
    help="Stream output in real-time (default: stream)",
)
def research(
    query: str,
    provider: str | None,
    max_iterations: int | None,
    max_tool_calls: int | None,
    mcp_url: str | None,
    stream: bool,
):
    """Run a deep research query on the given QUERY topic."""
    # Build config with CLI overrides
    overrides: dict = {}
    if provider is not None:
        overrides["provider"] = provider
    if max_iterations is not None:
        overrides["max_iterations"] = max_iterations
    if max_tool_calls is not None:
        overrides["max_function_calls"] = max_tool_calls
    if mcp_url is not None:
        overrides["mcp_url"] = mcp_url

    config = DeepResearchConfig(**overrides)

    click.echo(f"🔍 Researching: {query}")
    click.echo(
        f"   Provider: {config.provider} | "
        f"Max iterations: {config.max_iterations} | "
        f"Max tool calls: {config.max_function_calls}"
    )
    if config.mcp_url:
        click.echo(f"   MCP: {config.mcp_url}")
    click.echo()

    asyncio.run(_run(query, config, stream))


async def _run(query: str, config: DeepResearchConfig, stream: bool):
    """Async entry point for running research."""
    if stream:
        from deep_research.agent import run_research_stream

        async for chunk in run_research_stream(query, config):
            click.echo(chunk, nl=False)
        click.echo()
    else:
        from deep_research.agent import run_research

        result = await run_research(query, config)
        click.echo(result)


def main():
    """Entrypoint for the CLI."""
    cli()


if __name__ == "__main__":
    main()
