"""Rough-In Stub for Catalyst Summit 2027 Generative UI Agent (Google Antigravity IDE Edition).

WORKSHOP ROUGH-IN:
The plumbing is already wired in the walls:
  - Express API (`artifacts/api-server/src/routes/workspace.ts`) auto-bootstraps Python `.venv`
    with `google-antigravity`, starts this FastAPI server on port 8090, and proxies:
      POST /api/workspace/assemble -> POST /assemble
      POST /api/workspace/doc-chat -> POST /doc-chat
  - `data_helpers.py` provides `<5ms` role-scoped narrowing (`get_role_context`) and
    server-side manifest validation/hydration (`validate_and_hydrate_manifest`).
  - `_get_api_key()` reads `GEMINI_API_KEY` from the environment OR local `.env` file live
    (so saving `.env` works immediately without restarting the server).

ATTENDEE BUILD STEP ("Connect Antigravity"):
Replace the stub endpoints below with a live `google-antigravity` SDK agent using:
  - `DEFAULT_MODEL = "gemini-3.5-flash-lite"` (fast ~1-2s responses, optional `GEMINI_MODEL` override)
  - `ThinkingLevel.LOW` via `GeminiAPIEndpoint(options=types.GeminiModelOptions(thinking_level=...))`
  - Custom `StandbyAgentWorker` helper class inside `agent_server.py` (single-task pre-warmed
    zero-history `Agent` worker — never reuse chat history across questions)
  - `policies=[policy.deny_all(), policy.allow("finish")]` & `BudgetConfig(max_model_calls=2, max_tool_calls=1)`
  - `get_role_context()` + `validate_and_hydrate_manifest()` from `data_helpers.py`, returning `mode: "fast"`
  - Grounded `/doc-chat` endpoint for DocumentWorkspace AI Q&A
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from data_helpers import REGISTERED_COMPONENTS

ENV_PATH = Path(__file__).resolve().parent / ".env"


def _get_api_key() -> str:
    env_val = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if env_val:
        return env_val
    if ENV_PATH.exists():
        for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "GEMINI_API_KEY":
                cleaned = v.strip().strip('"').strip("'")
                if cleaned:
                    return cleaned
    return ""


app = FastAPI(title="Catalyst Summit Antigravity Agent (Rough-In Stub)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AssembleRequest(BaseModel):
    person_id: str
    question: str = Field(min_length=1, max_length=1000)


class DocChatRequest(BaseModel):
    document_title: str = Field(min_length=1, max_length=200)
    document_content: str = Field(min_length=1, max_length=12000)
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "connected": False,
        "mode": "rough-in-stub",
        "hasApiKey": bool(_get_api_key()),
        "registeredCount": len(REGISTERED_COMPONENTS),
    }


@app.post("/assemble")
async def assemble(_body: AssembleRequest) -> dict[str, Any]:
    return {
        "connected": False,
        "message": "No AI agent is connected yet. Complete the Activate the Magic step in your workshop guide to connect the Google Antigravity SDK!",
    }


@app.post("/doc-chat")
async def doc_chat(_body: DocChatRequest) -> dict[str, Any]:
    return {"connected": False}


if __name__ == "__main__":
    port = int(os.environ.get("AGENT_PORT", "8090"))
    uvicorn.run("agent_server:app", host="127.0.0.1", port=port, reload=False)
