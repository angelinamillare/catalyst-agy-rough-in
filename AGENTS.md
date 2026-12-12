# Agent Instructions — Catalyst Summit 2027 (Google Antigravity IDE Edition · Rough-In Starter)

Follow these rules directly without asking clarifying questions:

## One-Command Startup (Mac, Windows & Linux)
- To install dependencies and start ALL three services (Express API on `8080`, Python agent on `8090`, Vite frontend on `22658`), run **one** background daemon command:
  - **On macOS / Linux:** `bash start.sh` (auto-downloads portable Node.js if missing!)
  - **On Windows:** `node start.mjs` (if Node.js is missing on Windows, install via `winget install OpenJS.NodeJS.LTS` first)
- Once started, open `http://localhost:22658` in the browser preview. Do not reconfigure ports, databases, or scaffolding.

## Local Secrets (Safe `.env` Workflow)
- **NEVER** ask the user to paste `GEMINI_API_KEY` into AI chat.
- `start.sh` creates a gitignored `.env` file in this folder. Users paste `GEMINI_API_KEY=their-key` directly into `.env` and save. Both `workspace.ts` and `agent_server.py` read `.env` automatically (no server restart needed).

## Data & Architecture
- All workshop data is in local files under `data/` (14 JSON/MD/CSV + 10 docs in `data/documents/`). **No database or `DATABASE_URL` is used.** Ignore unused `lib/db/` scaffolding.
- **Already roughed in:** 12 pre-built components, `data_helpers.py` (`<5ms` role narrowing + manifest validation), Express-to-Python bridge (`artifacts/api-server/src/routes/workspace.ts`), Smart Auto-Fill layout, and `agent_server.py` stub.
- **Workshop builds:**
  1. Build & register **People Finder** (`artifacts/catalyst-summit/src/components/genui/PeopleFinder.tsx`) from `docs/COMPONENT_SPECS_V3.md` (Section 12) and `artifacts/catalyst-summit/public/preview/12.png`, registering it in `registry.ts`, `genui-hydrator.ts`, `components-catalog.ts`, and `REGISTERED_COMPONENTS` in `data_helpers.py`.
  2. Replace the stub in `agent_server.py` with a live `google-antigravity` SDK backend (`DEFAULT_MODEL = "gemini-3.5-flash-lite"`, `ThinkingLevel.LOW`, `policies=[policy.deny_all(), policy.allow("finish")]`, custom `StandbyAgentWorker` helper class, single-turn `get_role_context()` + `validate_and_hydrate_manifest()`, `mode: "fast"`, live `.env` key loader, and grounded `/doc-chat`).
