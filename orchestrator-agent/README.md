# orchestrator-agent/

Empty on purpose. You build three things here in lab Section 6 — a brand-new
Peripheral Services Agent (`peripheral_agent.py`, hardcoded amenity data,
exposed over the `a2a-sdk`), an Orchestrator Agent (`orchestrator.py`) that
reaches it and reaches `reservation-service` over A2A (reusing Section 5's
existing interface unchanged — it never calls MCP directly), and a Gradio
chat UI (`app.py`) wrapping the orchestrator.

Short on time? `solutions/agent/orchestrator-agent/` has a complete reference
implementation (`peripheral_agent.py`, `orchestrator.py`, `app.py`) you can
compare against or copy in as a fallback.
