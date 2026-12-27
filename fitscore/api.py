"""HTTP interface, and the built web app when present."""

import json
import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic_ai.exceptions import AgentRunError

from .judge import judge, replay_model
from .models import Decision, Request
from .scoring import decide

ROOT = Path(__file__).resolve().parent.parent
logger = logging.getLogger("fitscore")

app = FastAPI(title="fitscore")


@app.get("/api/sample")
def sample() -> dict:
    return json.loads((ROOT / "samples" / "request.json").read_text(encoding="utf-8"))


@app.post("/api/decisions")
def create_decision(request: Request) -> Decision:
    model = None
    if not os.getenv("ANTHROPIC_API_KEY"):
        model = replay_model(request)
        if model is None:
            raise HTTPException(503, "Demo mode only answers the unchanged sample. Set ANTHROPIC_API_KEY.")
    try:
        judgements = judge(request, model)
    except AgentRunError as exc:
        logger.exception("assessment failed")
        raise HTTPException(502, "The model did not return a usable assessment.") from exc
    return decide(request.profile, judgements.items)


if (ROOT / "web" / "dist").is_dir():
    app.mount("/", StaticFiles(directory=ROOT / "web" / "dist", html=True))
