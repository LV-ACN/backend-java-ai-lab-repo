# backend-java-ai-lab-repo

Starter repository for the **AI-Driven Backend Development: Hands-On Lab**
(Java track) — see `AI-Driven_Backend_Development-Hands-On_Lab.html` in the
parent folder (select the "Java" tab at the top).

## Services

| Service | Stack | Port | Role |
|---|---|---|---|
| `inventory-service/` | Node.js + Express | `4000` | Tracks each property's published room inventory and current booked-room counts. Stable — you don't modify it during the lab. |
| `reservation-service/` | Java 25 + Spring Boot | `8080` | Handles the booking flow. The 20% overbooking allowance is built in **pre-lab homework**, before the live session. The live lab turns it into the Reservation Domain Agent (MCP) in Section 2, gives it a second host via `langchain-agent/` in Section 3, hardens it in Section 4, opens it to a peer over A2A in Section 5, and places it behind an Orchestrator Agent (+ a new Peripheral Services Agent + Gradio UI, `orchestrator-agent/`) in Section 6. |
| `functional-tests/` | TypeScript + Playwright Test | — (calls `8080`) | API-level functional tests exercising both services together over HTTP. Populated during pre-lab homework. |

## Run both services

Open two terminals from the repository root.

**Terminal 1 — inventory-service**

```bash
cd inventory-service
npm ci
npm start
```

**Terminal 2 — reservation-service**

```bash
cd reservation-service
mvn spring-boot:run
```

## Health checks

```bash
curl http://localhost:4000/health
curl http://localhost:8080/actuator/health
```

## Try a booking

```bash
curl -X POST http://localhost:8080/api/reservations \
  -H "Content-Type: application/json" \
  -d '{"propertyId":"BLR-001","roomType":"DELUXE","rooms":2,"guestName":"Asha Rao","guestEmail":"asha.rao@example.com","checkIn":"2026-12-10","checkOut":"2026-12-12"}'
```

Seeded properties (see `inventory-service/src/data.js` for exact counts):

| Property | Name | Room types |
|---|---|---|
| `BLR-001` | Breezewood Residency Bengaluru | `DELUXE` (10 published), `SUITE` (4 published) |
| `HYD-001` | Breezewood Suites Hyderabad | `DELUXE` (8 published), `SUITE` (2 published) |

A booking request over the published count is currently rejected with `409
Conflict` — there's no overbooking allowance yet. That's the feature you
build in `Pre-Lab_Setup_for_Backend_Role-based_Lab.html`'s hands-on exercise, before the live
session.

## Run the functional tests

With both services running (above), in a third terminal:

```bash
cd functional-tests
npm ci
npx playwright test
```

These are API-level tests (Playwright's `request` fixture, no browser), so
there's no browser binary to install. `tests/` is populated during pre-lab
homework (pre-lab section 3.5), each spec with a companion JSON fixture
under `tests/test-data/`.

## Repository layout

```
backend-java-ai-lab-repo/
├── inventory-service/        # Node/Express -- published inventory + booked-room counts (stable)
├── reservation-service/      # Java/Spring Boot -- booking flow extended with the overbooking feature in pre-lab homework
│   ├── reference/            # Sample unit + integration test conventions (pre-lab skill input)
│   └── src/main/java/com/breezewood/reservation/
│       └── agent/            # Empty to start -- MCP tools (Section 2) + A2A interface (Section 5)
├── langchain-agent/           # Empty to start -- Python/LangChain/Grok second host, terminal only (Section 3)
├── orchestrator-agent/        # Empty to start -- Peripheral Services Agent + Orchestrator Agent + Gradio UI (Section 6)
├── functional-tests/         # Playwright API tests exercising both services together
│   ├── reference/            # Sample functional-test conventions (pre-lab skill input)
│   └── tests/                # Populated during pre-lab homework
├── docs/
│   └── business-requirement.md   # The informal ask from Revenue Management (pre-lab input)
├── solutions/                 # Reference spec/plan/tasks/SKILL/agent files -- self-check only, see solutions/README.md
└── .cursor/
    └── mcp.json               # Empty to start -- register your agent here in Section 2
```
