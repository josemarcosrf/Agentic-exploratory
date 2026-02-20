# Jupyter Notebooks

This directory contains interactive notebooks for experimenting with AI agents.

## Notebooks

1. **01_simple_agent.ipynb** - Simple conversational agent
   - Basic chat interface
   - No external tools
   - Good starting point

2. **02_agent_with_tools.ipynb** - Agent with MCP tools
   - Requires MCP server running
   - Dynamic tool discovery
   - Real-world tool usage

3. **03_structured_outputs.ipynb** - Structured data extraction
   - Contact information extraction
   - Task list parsing
   - Meeting notes summarization

4. **04_planner_executor_agent.ipynb** - Multi-Agent & retrieval
   - TBD


## Running Notebooks

```bash
# From project root
just jupyter    # Launch Jupyter Lab
just notebook   # Launch Jupyter Notebook

# Or manually
cd notebooks/
jupyter lab
```

## Requirements

- Virtual environment activated: `source .venv/bin/activate`
- At least one LLM provider configured in `.env`:
  - OpenAI API key, or
  - Anthropic API key, or
  - Ollama running locally

## Tips

- Run cells in order from top to bottom
- Check the "Setup" section in each notebook first
- Notebooks show which providers are configured
- You can modify queries and experiment freely!

## Using Ollama (Free, Local)

If you don't have API keys, use Ollama:

```bash
# Install Ollama
brew install ollama  # macOS
# or visit https://ollama.ai

# Pull a model
ollama pull llama3.2

# That's it! Ollama runs automatically at localhost:11434
```

Notebooks will detect Ollama and use it automatically.
