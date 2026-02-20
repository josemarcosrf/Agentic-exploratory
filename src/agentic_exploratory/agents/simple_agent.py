"""Simple conversational agent using Pydantic AI."""

from pydantic_ai import Agent


def create_simple_agent(model: str = "openai:gpt-4o") -> Agent[None]:
    """Create a basic conversational agent without external tools.

    Args:
        model: Model to use (default: openai:gpt-4o)
                Options: openai:gpt-4o, openai:gpt-4o-mini, anthropic:claude-3-5-sonnet-20241022

    Returns:
        Configured Pydantic AI agent
    """
    # Set up system prompt
    system_prompt = """You are a helpful AI assistant designed to have natural conversations.
You can answer questions, provide explanations, and engage in discussions on a wide range of topics.
Be concise, clear, and friendly in your responses."""

    # Create the agent
    return Agent(
        model=model,
        system=system_prompt,
    )


async def chat_with_agent(
    agent: Agent[None],
    user_message: str,
    conversation_history: list[dict[str, str]] | None = None,
) -> str:
    """Have a conversation with the agent.

    Args:
        agent: The agent to chat with
        user_message: User's message
        conversation_history: Optional conversation history for context

    Returns:
        Agent's response
    """
    result = await agent.run(user_message)
    return result.output
