# Reference implementation -- Section 6 (track-independent).
#
# Gradio chat UI wrapping orchestrator.py's ask() function -- does not rebuild
# the orchestrator agent or either A2A connection; that happens once, lazily,
# inside orchestrator.py.
#
# Run directly: python app.py

import gradio as gr

from orchestrator import ask


async def respond(message, history, request: gr.Request):
    # request.session_hash is unique per browser session, so each visitor
    # gets their own remembered conversation instead of sharing one thread.
    return await ask(message, thread_id=request.session_hash)


demo = gr.ChatInterface(
    fn=respond,
    title="Breezewood Orchestrator (Reservation + Amenities)",
    description="Ask about bookings at BLR-001 or HYD-001, rooftop pool/spa/gym hours, or both.",
)

if __name__ == "__main__":
    demo.launch()
