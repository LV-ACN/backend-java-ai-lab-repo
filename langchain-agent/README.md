# langchain-agent/

Empty on purpose. You build a second, independent host for the Reservation
Domain Agent here in lab Section 3 — a standalone Python project using
LangChain's MCP adapter and an xAI Grok model to call the exact same MCP
server you registered in Section 2 (`http://localhost:8080/sse` on this
track). It never talks to `reservation-service` directly; it only reaches it
through the MCP tools Section 2 already built. Terminal only — Section 6
later puts a Gradio UI and an orchestrator in front of this same pattern, in
`orchestrator-agent/`.

Short on time? `solutions/agent/langchain-agent/` has a complete reference
implementation (`agent.py`) you can compare against or copy in as a
fallback.
