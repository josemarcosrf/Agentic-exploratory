"""Agent with MCP tool integration."""

from pydantic_ai import Agent

from agentic_exploratory.mcp_client import MCPClient

SYSTEM_PROMPT = """You are a helpful AI assistant with access to external tools via MCP.
You can use these tools to help answer questions and complete tasks.
Always consider which tools are available and use them when appropriate.
Explain what you're doing when you use tools."""


async def create_tool_using_agent(
    mcp_server_url: str | None = None,
    model: str = "openai:gpt-4o",
    system_prompt: str = SYSTEM_PROMPT,
) -> tuple[Agent[None], MCPClient]:
    """Create an agent with tools from an external MCP server.

    Args:
        mcp_server_url: URL of the external MCP server (e.g., http://localhost:8000)
        model: Model to use (default: openai:gpt-4o)

    Returns:
        Tuple of (configured agent, MCP client instance)
    """
    # Initialize MCP client
    mcp_client = MCPClient(server_url=mcp_server_url)

    # Get available tools
    tools_list = await mcp_client.list_tools()

    print(f"Connected to MCP server. Found {len(tools_list)} tools:")
    for tool in tools_list:
        print(f"  - {tool['name']}: {tool['description'].split('\n')[0][:100]}...")

    # Create Pydantic AI tool functions
    tool_functions = [mcp_client.create_pydantic_tool(tool["name"]) for tool in tools_list]

    # Create agent with tools
    agent = Agent(
        model=model,
        system_prompt=system_prompt,
        tools=tool_functions,
    )

    return agent, mcp_client


async def run_agent_with_tools(
    agent: Agent[None],
    user_message: str,
) -> str:
    """Run the agent with a user message.

    Args:
        agent: The agent to run
        user_message: User's message

    Returns:
        Agent's response
    """
    result = await agent.run(user_message)
    return result.output
