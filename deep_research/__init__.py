"""Deep Research Agent — built on the Microsoft Agent Framework."""

from deep_research.config import DeepResearchConfig


def create_research_agent(*args, **kwargs):
    from deep_research.agent import create_research_agent as _create
    return _create(*args, **kwargs)


async def run_research(*args, **kwargs):
    from deep_research.agent import run_research as _run
    return await _run(*args, **kwargs)


async def run_research_stream(*args, **kwargs):
    from deep_research.agent import run_research_stream as _stream
    async for chunk in _stream(*args, **kwargs):
        yield chunk


__all__ = [
    "DeepResearchConfig",
    "create_research_agent",
    "run_research",
    "run_research_stream",
]
