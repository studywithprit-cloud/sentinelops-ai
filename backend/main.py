"""Single-process robotics simulator with per-browser state."""

# ─────────────────────────────────────────────
# Imports
# ─────────────────────────────────────────────

from pathlib import Path
from fastapi.responses import FileResponse
import os
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import FastAPI, Body, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .logger import clear_logs, get_decision_logs, get_event_logs, log_decision, log_event
from ai_agent.decision_engine import decide_next_action
from simulation.robot_simulator import simulate_step
from .sessions import current, acquire, TTL
from .state_manager import get_state, reset_state, update_state


# ─────────────────────────────────────────────
# Environment Config
# ─────────────────────────────────────────────

ENV = os.getenv("ENVIRONMENT", "production").lower()
IS_DEV = ENV == "development"
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# FastAPI App Definition
# ─────────────────────────────────────────────

app = FastAPI(
    title="SentinelOps AI – Robotics Simulation Platform",
    description="Assign simulated tasks, step through rule-based decisions and inspect recent events.",
    version="1.0.0",
    contact={
        "name": "Prit Bhatt",
        "url": "https://github.com/studywithprit-cloud",
    },
    docs_url="/docs",
    redoc_url="/redoc",
)


# ─────────────────────────────────────────────
# CORS Configuration
# ─────────────────────────────────────────────

default_origins = (
    [
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ]
    if IS_DEV
    else []
)
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", ",".join(default_origins)).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# Response Models
# ─────────────────────────────────────────────

@app.middleware("http")
async def isolate(request, call_next):
    if not request.url.path.startswith(("/dashboard", "/robot/", "/simulate/", "/logs/", "/debug/")):
        return await call_next(request)
    key, session = acquire(request.cookies.get("sentinel_session"))
    marker = current.set(session)
    try:
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.set_cookie("sentinel_session", key, max_age=TTL, httponly=True,
                            secure=request.url.scheme == "https", samesite="strict")
        return response
    finally:
        current.reset(marker)


@app.post("/simulate/reset")
async def reset_simulation():
    reset_state()
    clear_logs()
    return get_state()


class ApiResponse(BaseModel):
    status: str
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class TaskCreate(BaseModel):
    task_type: str = Field(min_length=1, max_length=80, pattern=r"\S")
    parameters: Optional[Dict[str, Any]] = None


# ─────────────────────────────────────────────
# System Endpoints
# ─────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service": "SentinelOps AI",
        "environment": ENV,
        "version": app.version,
    }


@app.get("/dashboard", include_in_schema=False)
async def dashboard():
    return FileResponse(Path(__file__).resolve().parents[1] / "frontend" / "index.html")


@app.get("/health")
async def health():
    return {"status": "healthy"}


# ─────────────────────────────────────────────
# Robot Endpoints
# ─────────────────────────────────────────────

@app.get("/robot/state")
async def get_robot_state():
    return get_state()


@app.post("/robot/task")
async def assign_task(payload: TaskCreate = Body(...)):
    import json
    if len(json.dumps(payload.parameters)) > 2048:
        raise HTTPException(422, "Task parameters exceed the demo limit.")
    update_state(
        {
            "status": "ACTIVE",
            "current_task": payload.task_type,
            "task_parameters": payload.parameters,
        }
    )

    log_event(
        {
            "event_type": "TASK_ASSIGNED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "details": {
                "task_type": payload.task_type,
                "parameters": payload.parameters,
            },
        }
    )

    return ApiResponse(
        status="accepted",
        message=f"Task '{payload.task_type}' assigned",
    )


# ─────────────────────────────────────────────
# Simulation Endpoint
# ─────────────────────────────────────────────

@app.post("/simulate/step")
async def simulate_step_endpoint():
    current_state = get_state()

    try:
        updated_state, event = simulate_step(current_state)
        update_state(updated_state)

        if event:
            log_event(event)

        decision = decide_next_action(updated_state, event)
        log_decision(decision)

        if decision.get("action") == "STOP":
            update_state({"status": "STOPPED", "current_task": None, "task_parameters": None})

        return {
            "state": get_state(),
            "event": event,
            "decision": decision,
            "processed_at": datetime.now(timezone.utc).isoformat(),
        }

    except Exception:
        logger.exception("Simulation step failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Simulation step failed. Check the server logs for details.",
        )


# ─────────────────────────────────────────────
# Logs
# ─────────────────────────────────────────────

@app.get("/logs/decisions")
async def get_decision_history(limit: int | None = None):
    if limit is not None and not 1 <= limit <= 1000:
        raise HTTPException(422, "Limit must be between 1 and 1000.")
    logs = get_decision_logs()
    return logs[-limit:] if limit else logs


@app.get("/logs/events")
async def get_event_history(limit: int | None = None):
    if limit is not None and not 1 <= limit <= 1000:
        raise HTTPException(422, "Limit must be between 1 and 1000.")
    logs = get_event_logs()
    return logs[-limit:] if limit else logs


# ─────────────────────────────────────────────
# Debug (Dev Only)
# ─────────────────────────────────────────────

@app.post("/debug/reset")
async def debug_reset():
    if not IS_DEV:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Disabled in production",
        )

    reset_state()
    clear_logs()
    return ApiResponse(status="success", message="Simulation reset")
