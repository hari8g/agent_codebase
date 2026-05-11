"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.routes import approvals, governance, health, invoke_agent, releases, repos

app = FastAPI(title="Agentic Codebase Governance API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(invoke_agent.router)
app.include_router(repos.router)
app.include_router(governance.router)
app.include_router(releases.router)
app.include_router(approvals.router)
