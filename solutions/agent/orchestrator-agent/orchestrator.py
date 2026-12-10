# Reference implementation -- Section 6 (track-independent).
#
# Dependencies: pip install -r requirements.txt (in this folder, inside a venv)
# Needs a .env file in this folder with XAI_API_KEY=<your key> -- never commit it.
# Needs reservation-service already running on :8080 with its A2A interface
# registered (Section 5), and peripheral_agent.py already running on :9002.
#
# Run directly: python orchestrator.py

import os
from uuid import uuid4

import httpx
from dotenv import load_dotenv

load_dotenv()

import asyncio
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

# ---------- Configuration ----------

RESERVATION_BASE_URL = "http://localhost:8080"
PERIPHERAL_BASE_URL = "http://127.0.0.1:9002"
GROK_MODEL = "xai:grok-4.6"
DEFAULT_THREAD_ID = "orchestrator-chat-1"

SYSTEM_PROMPT = (
    "You are the Orchestrator Agent for Breezewood Hotel, coordinating two "
    "independent agents over A2A. "
    "Use the reservation tool for capacity, availability or booking "
    "questions -- its skill names are get_capacity, check_availability and "
    "create_reservation. create_reservation needs confirmed=true in its "
    "input, and only set that after the user has explicitly confirmed the "
    "booking. "
    "Use the amenity tool for rooftop pool, spa or gym questions. "
    "Call both tools when a single request spans both kinds of question. "
    "Never answer from memory what a tool call could confirm instead, and "
    "never invent a number or a fact either tool didn't return."
)

# ---------- Reservation-service A2A client (Section 5's existing interface) ----------


async def ask_reservation_agent(skill: str, input: dict) -> dict:
    """Call reservation-service's existing A2A interface: agent-card + /a2a/tasks.

    Returns the task's output on success. Raises with the task's own error
    text, unchanged, if the task's status is "failed".
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        card_response = await client.get(
            f"{RESERVATION_BASE_URL}/.well-known/agent-card.json"
        )
        card_response.raise_for_status()

        task_response = await client.post(
            f"{RESERVATION_BASE_URL}/a2a/tasks",
            json={"skill": skill, "input": input},
        )
        task_response.raise_for_status()

    task = task_response.json()
    if task.get("status") == "failed":
        raise RuntimeError(f"Reservation agent task failed: {task.get('error')}")
    return task.get("output")


# ---------- Peripheral Services Agent A2A client (this section's own, a2a-sdk) ----------


async def ask_peripheral_agent(question: str) -> str:
    """Call the Peripheral Services Agent over its a2a-sdk JSONRPC interface."""
    async with httpx.AsyncClient(timeout=90.0) as client:
        card_response = await client.get(
            f"{PERIPHERAL_BASE_URL}/.well-known/agent-card.json"
        )
        card_response.raise_for_status()
        card = card_response.json()

        interface = next(
            item
            for item in card["supportedInterfaces"]
            if item["protocolBinding"] == "JSONRPC"
            and item["protocolVersion"] == "1.0"
        )

        response = await client.post(
            interface["url"],
            headers={"A2A-Version": "1.0"},
            json={
                "jsonrpc": "2.0",
                "id": str(uuid4()),
                "method": "SendMessage",
                "params": {
                    "message": {
                        "messageId": str(uuid4()),
                        "role": "ROLE_USER",
                        "parts": [{"text": question}],
                    }
                },
            },
        )
        response.raise_for_status()

    payload = response.json()
    if "error" in payload:
        raise RuntimeError(f"Peripheral agent request failed: {payload['error']}")

    parts = payload["result"]["message"]["parts"]
    return "\n".join(part["text"] for part in parts if "text" in part)


# ---------- LangChain tools wrapping the two A2A clients ----------


@tool
async def reservation_tool(skill: str, input: dict) -> str:
    """Ask the Reservation Domain Agent about capacity, availability, or create a booking.

    skill is one of: get_capacity, check_availability, create_reservation.
    input carries the arguments for that skill (propertyId, roomType, rooms,
    and for create_reservation also guestName, guestEmail, checkIn, checkOut,
    confirmed).
    """
    result = await ask_reservation_agent(skill, input)
    return str(result)


@tool
async def amenity_tool(question: str) -> str:
    """Ask the Peripheral Services Agent about rooftop pool, spa or gym hours and access."""
    return await ask_peripheral_agent(question)


# ---------- Orchestrator agent (built once, reused across calls) ----------

_agent = None
_memory = InMemorySaver()


def _get_agent():
    global _agent
    if _agent is None:
        if not os.environ.get("XAI_API_KEY"):
            raise RuntimeError(
                "XAI_API_KEY is missing. Add it to the .env file beside "
                "orchestrator.py."
            )
        _agent = create_agent(
            model=GROK_MODEL,
            tools=[reservation_tool, amenity_tool],
            system_prompt=SYSTEM_PROMPT,
            checkpointer=_memory,
        )
    return _agent


async def ask(question: str, thread_id: str = DEFAULT_THREAD_ID) -> str:
    """Ask a question using the history associated with thread_id.

    Reused by app.py: await ask("Book 2 DELUXE rooms...", thread_id="session-123")
    Reuse the same thread_id to continue a conversation.
    """
    agent = _get_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result["messages"][-1].content


async def _main():
    print("\nBreezewood Hotels Orchestrator")
    print("Ask about bookings, amenities, or both. Type 'exit' to finish.\n")

    while True:
        question = input("\nEnter your question: ")
        if question.lower() == "exit":
            break
        answer = await ask(question, thread_id=DEFAULT_THREAD_ID)
        print("\nOrchestrator response:")
        print(answer)


if __name__ == "__main__":
    asyncio.run(_main())
