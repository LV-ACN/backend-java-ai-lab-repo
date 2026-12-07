# langchain-agent/

Empty on purpose. You build a second, independent host for the Reservation
Domain Agent here in lab Section 8 — a standalone Python project using
LangChain's MCP adapter and an xAI Grok model to call the exact same MCP
server you registered in Section 7 (`http://localhost:8080/sse` on this
track), plus a Gradio chat UI wrapping it. It never talks to
`reservation-service` directly; it only reaches it through the MCP tools
Section 7 already built.

Short on time? `solutions/agent/langchain-agent/` has a complete reference
implementation (`agent.py`, `app.py`) you can compare against or copy in as a
fallback.
