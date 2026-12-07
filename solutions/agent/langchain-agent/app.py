# Reference implementation -- Section 8 (Java track).
#
# Gradio chat UI wrapping agent.py's ask() function -- does not rebuild the
# agent or its MCP connection; that happens once, lazily, inside agent.py.
#
# Run directly: python app.py

import gradio as gr

from agent import ask


async def respond(message, history, request: gr.Request):
    # request.session_hash is unique per browser session, so each visitor
    # gets their own remembered conversation instead of sharing one thread.
    return await ask(message, thread_id=request.session_hash)


demo = gr.ChatInterface(
    fn=respond,
    title="Reservation Domain Agent (LangChain + Grok)",
    description="Ask about DELUXE/SUITE capacity or availability at BLR-001 or HYD-001, or book a reservation.",
)

if __name__ == "__main__":
    demo.launch()
