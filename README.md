# Deep Research Agent

A deep research agent built on the [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) that performs multi-step research using **web search** and **MCP tools** for context building.

## Features

- 🔍 **Web Search** — Built-in web search tool (Bing Search API) for gathering information
- 🔌 **MCP Tools** — Connect to remote MCP servers (e.g., GitHub MCP) for additional context
- ⚙️ **Configurable Tool Limits** — Control max LLM roundtrips and total tool invocations
- 🔄 **Streaming** — Real-time output as the agent researches
- 🏗️ **Dual Provider** — Supports both OpenAI and Azure AI Foundry backends
- 💻 **CLI + API** — Use from the command line or as a Python library

## Installation

```bash
pip install -e .
```

For Azure AI Foundry support:
```bash
pip install -e ".[foundry]"
```

For development:
```bash
pip install -e ".[dev]"
```

## Quick Start

### 1. Configure Environment

Copy the example environment file and fill in your keys:

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required variables:
- `OPENAI_API_KEY` — Your OpenAI API key
- `OPENAI_MODEL` — Model to use (e.g., `gpt-4o`)
- `DEEP_RESEARCH_SEARCH_API_KEY` — Bing Search API key (optional, for live web search)

### 2. CLI Usage

```bash
# Basic research query
deep-research research "What are the latest advances in quantum computing?"

# With custom limits
deep-research research "AI safety research trends" --max-iterations 15 --max-tool-calls 30

# Without streaming
deep-research research "History of the internet" --no-stream

# Using Azure AI Foundry
deep-research research "Climate change solutions" --provider foundry

# With MCP tools (e.g., GitHub)
deep-research research "Popular Python web frameworks" --mcp-url "https://api.githubcopilot.com/mcp/"
```

### 3. Python API

```python
import asyncio
from deep_research import DeepResearchConfig, run_research, run_research_stream

config = DeepResearchConfig(
    provider="openai",
    max_iterations=10,
    max_function_calls=25,
)

# Full response
result = asyncio.run(run_research("What is quantum computing?", config))
print(result)

# Streaming
async def stream_example():
    async for chunk in run_research_stream("AI safety trends", config):
        print(chunk, end="", flush=True)

asyncio.run(stream_example())
```

### 4. With MCP Tools

```python
import asyncio
from deep_research import DeepResearchConfig, run_research

config = DeepResearchConfig(
    mcp_url="https://api.githubcopilot.com/mcp/",
    mcp_headers={"Authorization": "Bearer <your-github-pat>"},
    mcp_name="GitHub",
)

result = asyncio.run(run_research("What are the most popular Python testing frameworks on GitHub?", config))
```

## Configuration Reference

| Environment Variable | Default | Description |
|---|---|---|
| `DEEP_RESEARCH_PROVIDER` | `openai` | LLM provider: `openai` or `foundry` |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OPENAI_MODEL` | — | OpenAI model ID |
| `DEEP_RESEARCH_FOUNDRY_ENDPOINT` | — | Azure AI Foundry project endpoint |
| `DEEP_RESEARCH_FOUNDRY_MODEL` | — | Azure AI Foundry model |
| `DEEP_RESEARCH_MAX_ITERATIONS` | `10` | Max LLM roundtrips |
| `DEEP_RESEARCH_MAX_FUNCTION_CALLS` | `25` | Max total tool invocations |
| `DEEP_RESEARCH_SEARCH_API_KEY` | — | Bing Search API key |
| `DEEP_RESEARCH_MCP_URL` | — | Remote MCP server URL |
| `DEEP_RESEARCH_MCP_HEADERS` | — | JSON-encoded MCP auth headers |
| `DEEP_RESEARCH_MCP_NAME` | `MCP` | Display name for MCP tool |

## Tool Call Control

The agent uses the Microsoft Agent Framework's built-in tool call control mechanisms:

- **`max_iterations`** — Caps the number of LLM roundtrips. Each roundtrip may invoke one or more tools in parallel.
- **`max_function_calls`** — Caps the total number of individual function invocations across all iterations. This is the primary knob for cost control.

Example: With `max_iterations=10` and `max_function_calls=25`, the agent can make up to 10 LLM roundtrips, but no more than 25 total tool calls across all of them.

## Architecture

```
DeepResearchConfig (dataclass + env vars)
        │
        ▼
create_research_agent()
  ├─ _create_client() → OpenAIChatClient | FoundryChatClient
  ├─ create_web_search_tool() → @tool web_search
  └─ create_mcp_tools() → MCP remote tools
        │
        ▼
    Agent (Microsoft Agent Framework)
  ├─ run() → full response
  └─ run(stream=True) → streaming chunks
```

## License

MIT
