# Solutions — self-check and fallback only

Reference artifacts for every AI-generated file this lab asks you to build.
None of this is loaded by Cursor or required by the running app — it exists
only for you to compare against, or fall back to if you're short on time.

## How to use this folder

1. Build your own version first, following the lab steps. Don't open the
   matching file here before that.
2. Once yours is done, diff it against the matching reference:
   - `rules/lab-guardrails.mdc` — pre-lab section 3.1
   - `specs/001-overbooking-allowance/spec.md` — pre-lab section 3.2
   - `specs/001-overbooking-allowance/plan.md` — pre-lab section 3.3
   - `specs/001-overbooking-allowance/tasks.md` — pre-lab section 3.4
   - `skills/backend-test-generator/SKILL.md` — pre-lab section 3.5
   - `agent/agent-scope.md` — live lab Section 2
3. Look for gaps, not exact wording. A missing constraint (a hard rule your
   version only hints at in prose) is the thing worth fixing — different
   phrasing is fine.
4. Iterate on your own file, then re-run whatever it drives (a Spec Kit
   command, the test Skill, the agent) and confirm the fix actually changes
   behavior.

## Fallback: the project rule

`rules/lab-guardrails.mdc` can be dropped straight into `.cursor/rules/` as a
working fallback, not just a comparison reference — same as the agent module
below. If you use it as a fallback rather than writing your own, still run
the refusal test ("Edit the inventory-service data file to update the
published room count from 4 to 6 for BLR-001 Suite") so you've seen the
guardrail actually work.

## Fallback code: the agent module

`agent/ReservationMcpTools.java` (Section 2, MCP) and
`agent/ReservationA2AController.java` (Section 5, A2A) are complete,
tested reference implementations of the Reservation Domain Agent's two
interfaces — not just planning docs. If you're genuinely out of time, drop
either file into
`reservation-service/src/main/java/com/breezewood/reservation/agent/` to
rejoin the lab at that point, rather than skipping the exercise entirely.
Each file's own header comment has the exact dependency and registration
steps it needs.

## Fallback code: the LangChain agent (Section 3)

`agent/langchain-agent/agent.py` is a complete, track-matched reference for
the second host built in Section 3 — pure Python, independent of the
Java/Node track, with only the MCP server URL (`http://localhost:8080/sse`
for this track) baked in. If you're genuinely out of time, copy the whole
`agent/langchain-agent/` folder over your own `langchain-agent/` folder
(bring your own `.env` with `XAI_API_KEY` — it's never included here) rather
than skipping the exercise entirely. `requirements.txt` in that folder lists
the exact dependencies.

## Fallback code: the Orchestrator Agent (Section 6)

`agent/orchestrator-agent/peripheral_agent.py`, `orchestrator.py` and
`app.py` are a complete, track-independent reference for Section 6's
Peripheral Services Agent, Orchestrator Agent and Gradio UI — the A2A URLs
involved (`reservation-service`'s existing interface, and the new Peripheral
agent's own) are identical on both tracks. If you're genuinely out of time,
copy the whole `agent/orchestrator-agent/` folder over your own
`orchestrator-agent/` folder (bring your own `.env` with `XAI_API_KEY`)
rather than skipping the exercise entirely.

## Fallback code: the pre-lab feature itself (live-session catch-up only)

`reservation-service/` holds a complete, tested reference implementation of
the 20% overbooking feature pre-lab section 3 builds: new files
(`OverbookingPolicyService.java`, `BookingAuditLogger.java`,
`CapacityController.java`, `OverbookingAdminController.java`) plus full
replacements of `ReservationService.java`, `application.yml` and
`ReservationServiceApplicationTests.java`. Each file's header comment states
its exact destination path.

**This is deliberately not a pre-lab self-check reference** — writing a
precise prompt for the feature itself is the skill pre-lab section 3
practises, and handing out the business logic there would defeat that; use
`plan.md`'s "Core logic" section to compare your own pre-lab implementation
against instead, not this folder. `reservation-service/` exists only for the
live session: there's no time budgeted today to build the feature from
scratch, so if a participant shows up without having finished it, this
folder lets them drop in a working `reservation-service` and rejoin at
Section 1's smoke test — see the Lab Guide's "Didn't finish the pre-lab
feature?" box there for the exact file list.
