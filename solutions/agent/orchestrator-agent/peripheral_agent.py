# Reference implementation -- Section 6 (track-independent: pure Python, no
# connection to reservation-service, MCP or a database).
#
# Dependencies: pip install -r requirements.txt (in this folder, inside a venv)
# Needs a .env file in this folder with XAI_API_KEY=<your key> -- never commit it.
#
# Run directly: python peripheral_agent.py
# Serves on http://127.0.0.1:9002

import os
from pathlib import Path
from uuid import uuid4

import uvicorn
from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from a2a.utils.errors import InvalidParamsError, UnsupportedOperationError
from dotenv import load_dotenv
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from starlette.applications import Starlette

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env")

HOST = "127.0.0.1"
PORT = 9002
RPC_PATH = "/a2a"

GROK_MODEL = "xai:grok-4.6"

# Hardcoded on purpose -- the Peripheral Services Agent is its own system of
# record for amenity info. No reservation-service, no MCP, no database.
AMENITIES = {
    "rooftop pool": {
        "hours": "7:00 a.m. to 9:00 p.m. daily, local hotel time",
        "access": "Registered hotel guests only",
    },
    "spa": {
        "hours": "10:00 a.m. to 8:00 p.m. daily, local hotel time",
        "access": "Advance appointment required",
    },
    "gym": {
        "hours": "24 hours, daily",
        "access": "Registered hotel guests only, key-card entry",
    },
}


def get_amenity_details(amenity: str) -> dict[str, str]:
    """Look up hours and access rules for the rooftop pool, spa, or gym."""
    return AMENITIES.get(
        amenity.strip().lower(),
        {"error": f"No amenity record found for {amenity}."},
    )


SYSTEM_PROMPT = (
    "You are the Amenities Agent for Breezewood Hotel. "
    "Use the conversation history to resolve follow-up questions. "
    "Always call get_amenity_details before answering a question about "
    "amenity hours or access. Use the tool's result. If the amenity is "
    "unclear, ask for clarification. If the records do not contain "
    "the requested information, say so."
)


class AmenitiesExecutor(AgentExecutor):
    def __init__(self, agent):
        self.agent = agent

    async def execute(self, context, event_queue):
        question = context.get_user_input().strip()
        if not question:
            raise InvalidParamsError("Send a non-empty text question.")

        context_id = context.context_id or str(uuid4())
        result = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]},
            config={"configurable": {"thread_id": context_id}},
        )

        answer = result["messages"][-1].content
        await event_queue.enqueue_event(new_text_message(answer, context_id=context_id))

    async def cancel(self, context, event_queue):
        raise UnsupportedOperationError("This agent returns direct replies.")


def build_app() -> Starlette:
    amenities_agent = create_agent(
        model=GROK_MODEL,
        tools=[get_amenity_details],
        checkpointer=InMemorySaver(),
        system_prompt=SYSTEM_PROMPT,
    )
    agent_card = AgentCard(
        name="Breezewood Amenities Agent",
        description="Answers rooftop pool, spa and gym questions for Breezewood Hotel.",
        version="1.0.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(streaming=False),
        supported_interfaces=[
            AgentInterface(
                url=f"http://{HOST}:{PORT}{RPC_PATH}",
                protocol_binding="JSONRPC",
                protocol_version="1.0",
            )
        ],
        skills=[
            AgentSkill(
                id="amenities-info",
                name="Hotel amenities information",
                description="Looks up rooftop pool, spa and gym hours and access rules.",
                tags=["hotel", "amenities", "pool", "spa", "gym"],
                examples=["Is the rooftop pool open after 7 p.m. on Saturday?"],
            )
        ],
    )
    handler = DefaultRequestHandler(
        agent_executor=AmenitiesExecutor(amenities_agent),
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )
    return Starlette(
        routes=[
            *create_agent_card_routes(agent_card),
            *create_jsonrpc_routes(handler, rpc_url=RPC_PATH),
        ]
    )


if __name__ == "__main__":
    if not os.getenv("XAI_API_KEY"):
        raise SystemExit("Set XAI_API_KEY in the .env file before starting the server.")
    uvicorn.run(build_app(), host=HOST, port=PORT)
