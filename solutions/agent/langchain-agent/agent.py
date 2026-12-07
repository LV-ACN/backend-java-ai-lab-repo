# Reference implementation -- Section 8 (Java track).
#
# Dependencies: pip install -r requirements.txt (in this folder, inside a venv)
# Needs a .env file in this folder with XAI_API_KEY=<your key> -- never commit it.
# Needs reservation-service already running on :8080 (Section 1), with its MCP
# tools already registered (Section 7).
#
# Run directly: python agent.py

import os
from dotenv import load_dotenv

load_dotenv()

import asyncio
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langgraph.checkpoint.memory import InMemorySaver

# ---------- Configuration ----------

MCP_SERVER_URL = "http://localhost:8080/sse"  # Java track: classic SSE transport
GROK_MODEL = "xai:grok-4.7"
DEFAULT_THREAD_ID = "reservation-chat-1"

SYSTEM_PROMPT = (
    "You are the Reservation Domain Agent's assistant for Breezewood Hotels. "
    "Use conversation history to understand follow-up questions. "
    "Never invent a capacity, availability or booking number -- every such "
    "fact must come from calling one of your tools. "
    "For current capacity, availability or booking information, call the "
    "appropriate tool again rather than assuming earlier results are current. "
    "If a tool call is rejected (for example, over capacity), report its "
    "reason unchanged; never retry with a different quantity on your own."
)

# ---------- Agent (built once, reused across calls) ----------

_adapter = None
_agent = None

# Created once and reused across interactions.
_memory = InMemorySaver()


async def _get_agent():
    global _adapter, _agent
    if _agent is None:
        if not os.environ.get("XAI_API_KEY"):
            raise RuntimeError(
                "XAI_API_KEY is missing. Add it to the .env file "
                "beside agent.py."
            )
        _adapter = MCPAdapter(MCP_SERVER_URL)
        await _adapter.__aenter__()
        mcp_tools = await _adapter.list_tools()
        print("MCP tools:", [tool.name for tool in mcp_tools])
        _agent = create_agent(
            model=GROK_MODEL,
            tools=mcp_tools,
            system_prompt=SYSTEM_PROMPT,
            checkpointer=_memory,
        )
    return _agent


async def ask(question: str, thread_id: str = DEFAULT_THREAD_ID) -> str:
    """Ask a question using the history associated with thread_id.

    Reused by app.py:
        await ask("Show available rooms", thread_id="session-123")

    Reuse the same thread_id to continue a conversation.
    Use a different thread_id for a separate conversation.
    """
    agent = await _get_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": thread_id}}
        )
    return result["messages"][-1].content


async def _main():
    global DEFAULT_THREAD_ID
    print("\nBreezewood Hotels Reservation Assistant")
    print("Ask follow-up questions in the same conversation.")
    print("Type 'exit' to finish.\n")

    while True:
        question = input("\nEnter your question: ")
        if question.lower() == "exit":
            break
        answer = await ask(question, thread_id=DEFAULT_THREAD_ID)
        print("\nAgent response:")
        print(answer)
        


if __name__ == "__main__":
    asyncio.run(_main())
