# Agentic Exploratory

Experimentation repository for building AI agents using **Pydantic AI** with **Model Context Protocol (MCP)** integration.

## Overview

This project provides a playground for experimenting with AI agents that can:
- Have natural conversations
- Use external tools via MCP servers (using FastMCP client)
- Extract structured data from unstructured text
- Integrate with various LLM providers (OpenAI, Anthropic, Ollama)

## Features

- 🤖 **Simple Conversational Agent** - Basic chat interface without external tools
- 🔧 **Tool-Using Agent** - Dynamic tool integration via MCP protocol
- 📊 **Structured Output Agent** - Extract typed data using Pydantic models
- 📓 **Jupyter Notebooks** - Interactive examples and experimentation
- 🦙 **Ollama Support** - Run models locally without API keys
- 🚀 **Modern Python Stack** - Python 3.12+, UV package manager, Ruff formatter/linter
- ⚡ **Easy Setup** - Justfile commands for common tasks

## Architecture

```mermaid
graph TB
    User[User/Developer]
    Agent[Pydantic AI Agent]
    MCPClient[MCP Client Module]
    MCPServer[External MCP Server]
    LLM[LLM Provider]
    Tools[Available Tools]
    
    User -->|"sends query"| Agent
    Agent -->|"calls"| LLM
    Agent -->|"requests tools"| MCPClient
    MCPClient -->|"connects via HTTP"| MCPServer
    MCPServer -->|"provides"| Tools
    MCPClient -->|"executes"| Tools
    Tools -->|"results"| Agent
    LLM -->|"responses"| Agent
    Agent -->|"returns result"| User
```

The MCP client dynamically discovers and loads tools from your external MCP server, making them available to Pydantic AI agents at runtime.

## Prerequisites

- Python 3.12 or newer
- [UV](https://github.com/astral-sh/uv) - Fast Python package manager
- [Just](https://github.com/casey/just) - Command runner (optional but recommended)
- **One of the following** for LLM access:
  - OpenAI API key
  - Anthropic API key
  - [Ollama](https://ollama.ai) installed locally (free, no API key needed!)
- (Optional) MCP server for tool integration

### Installing UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pip
pip install uv
```

### Installing Just

```bash
# macOS
brew install just

# Linux
cargo install just

# Or download from: https://github.com/casey/just/releases
```

### Installing Ollama (Optional)

For running models locally without API keys:

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows - download from https://ollama.ai

# After installation, pull a model
ollama pull llama3.2
ollama pull llama3.2:1b  # Smaller, faster model
```

## Quick Start

### 1. Clone and Setup

```bash
# Navigate to the project directory
cd agentic-exploratory

# Set up virtual environment and install dependencies
just setup

# Or manually:
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e ".[dev]"
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp env.example .env

# Edit .env and add your API keys
# Required: OPENAI_API_KEY or ANTHROPIC_API_KEY
# Optional: MCP server configuration
```

Example `.env` file:

```bash
# LLM Provider (choose one or more)

# Option 1: OpenAI
OPENAI_API_KEY=sk-...

# Option 2: Anthropic
# ANTHROPIC_API_KEY=sk-ant-...

# Option 3: Ollama (local, free!)
# Requires Ollama running locally
# OLLAMA_BASE_URL=http://localhost:11434/v1

# MCP Server (optional, for tool integration)
MCP_SERVER_URL=http://localhost:8000
```

### 3. Run Jupyter Notebooks

```bash
# Activate virtual environment
source .venv/bin/activate

# Launch Jupyter Lab (recommended)
just jupyter

# Or launch Jupyter Notebook
just notebook

# Or launch manually
jupyter lab notebooks/
```

The repository includes three interactive notebooks:
- `01_simple_agent.ipynb` - Basic conversational agent
- `02_agent_with_tools.ipynb` - Agent with MCP tools
- `03_structured_outputs.ipynb` - Structured data extraction

## Project Structure

```
agentic-exploratory/
├── src/agentic_exploratory/
│   ├── __init__.py
│   ├── mcp_client.py          # MCP server integration
│   └── agents/
│       ├── simple_agent.py    # Basic conversational agent
│       ├── tool_using_agent.py # Agent with MCP tools
│       └── structured_agent.py # Structured output extraction
├── notebooks/                 # Jupyter notebooks
│   ├── 01_simple_agent.ipynb
│   ├── 02_agent_with_tools.ipynb
│   └── 03_structured_outputs.ipynb
├── tests/                     # Test files
├── pyproject.toml            # Dependencies
├── justfile                  # Command shortcuts
├── ruff.toml                # Code formatting/linting config
└── README.md                # This file
```

## Usage Examples

### Simple Conversational Agent

Basic chat with an LLM without external tools:

```python
from agentic_exploratory.agents.simple_agent import create_simple_agent, chat_with_agent

# Create agent
agent = create_simple_agent(model="openai:gpt-4o-mini")

# Chat
response = await chat_with_agent(agent, "What is Python?")
print(response)
```

### Agent with MCP Tools

Connect to an external MCP server and use its tools:

```python
from agentic_exploratory.agents.tool_using_agent import create_tool_using_agent

# Create agent with MCP tools
agent, mcp_client = await create_tool_using_agent(
    mcp_server_url="http://localhost:8000",
    model="openai:gpt-4o"
)

# Use agent (it will automatically use MCP tools when needed)
result = await agent.run("Use the available tools to help me...")

# Clean up
await mcp_client.disconnect()
```

### Structured Output Extraction

Extract typed data from unstructured text:

```python
from agentic_exploratory.agents.structured_agent import extract_contact_info

text = """
Hi, I'm Jane Doe at Acme Corp.
Email: jane@acme.com, Phone: 555-0123
"""

contact = await extract_contact_info(text)
print(contact.name)      # "Jane Doe"
print(contact.email)     # "jane@acme.com"
print(contact.company)   # "Acme Corp"
```

## MCP Server Integration

### Setting Up an MCP Server

This project uses **FastMCP** to connect to external MCP servers running as HTTP services. The MCP server code runs independently from this repository.

You can connect to:
1. **FastMCP-based servers**: Built with the [FastMCP](https://github.com/jlowin/fastmcp) framework
2. **Any MCP-compatible HTTP server**: Following the MCP specification

### Prerequisites

Your MCP server should be:
- Running as an HTTP service (e.g., on `http://localhost:8000`)
- Exposing MCP tools via the standard protocol
- Accessible from this project

### Configuration

In your `.env` file:

```bash
# MCP Server URL - point to your running server
MCP_SERVER_URL=http://localhost:8000

# Or use a different host/port
# MCP_SERVER_URL=http://192.168.1.100:3000
```

### Connection Type

- ✅ **HTTP** - FastMCP client connects to external HTTP-based MCP servers

## Development

### Available Commands

```bash
# Setup project
just setup

# Format code
just format

# Lint code
just lint

# Check formatting and linting
just check

# Fix auto-fixable lint issues
just fix

# Run tests
just test

# Launch IPython shell
just shell

# Launch Jupyter Lab
just jupyter

# Launch Jupyter Notebook
just notebook

# Clean generated files
just clean
```

### Code Quality

This project uses:
- **Ruff** for fast Python linting and formatting
- **Pytest** for testing
- Type hints throughout (Python 3.12+ syntax)

```bash
# Format code
ruff format src/ tests/

# Lint and auto-fix
ruff check --fix src/ tests/

# Type checking (optional)
mypy src/
```

## Supported Models

Pydantic AI has **native support** for multiple providers - no LiteLLM or proxy needed!

### OpenAI
- `openai:gpt-4o`
- `openai:gpt-4o-mini`
- `openai:gpt-4-turbo`

**Setup**: Set `OPENAI_API_KEY` in `.env`

### Anthropic
- `anthropic:claude-3-5-sonnet-20241022`
- `anthropic:claude-3-5-haiku-20241022`
- `anthropic:claude-3-opus-20240229`

**Setup**: Set `ANTHROPIC_API_KEY` in `.env`

### Ollama (Local Models - No API Key Required!)
- `ollama:llama3.2` (recommended)
- `ollama:llama3.2:1b` (faster, smaller)
- `ollama:llama3.1`
- `ollama:mistral`
- `ollama:codellama`
- Any model from [Ollama library](https://ollama.ai/library)

**Setup**:
1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama3.2`
3. Ollama automatically runs at `http://localhost:11434`
4. (Optional) Set `OLLAMA_BASE_URL=http://localhost:11434/v1` in `.env`

The notebooks will automatically detect and use whichever provider is configured!

## Troubleshooting

### Import Errors

Make sure you've installed the package in development mode:

```bash
uv pip install -e ".[dev]"
```

### API Key Not Found / No LLM Provider

Ensure your `.env` file contains at least one provider:

```bash
# Option 1: OpenAI
OPENAI_API_KEY=sk-...

# Option 2: Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Option 3: Ollama (free, local)
# Just install Ollama and run: ollama pull llama3.2
OLLAMA_BASE_URL=http://localhost:11434/v1
```

### MCP Server Connection Issues

1. Verify the server URL is correct: `echo $MCP_SERVER_URL`
2. Ensure the MCP server is running: `curl $MCP_SERVER_URL/health` (if it has a health endpoint)
3. Test the server independently before integrating
4. Check server logs for errors
5. Ensure no firewall is blocking the connection

### Module Not Found

Activate the virtual environment:

```bash
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows
```

## Resources

- [Pydantic AI Documentation](https://ai.pydantic.dev/)
- [FastMCP](https://github.com/jlowin/fastmcp) - Simple MCP client/server framework
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [OpenAI API](https://platform.openai.com/docs)
- [Anthropic API](https://docs.anthropic.com/)

## License

MIT

## Contributing

This is an experimental project. Feel free to:
- Add new agent patterns
- Improve MCP integration
- Add examples
- Fix bugs
- Improve documentation

Just ensure code passes `ruff` checks before submitting.

---

**Happy experimenting! 🚀**

