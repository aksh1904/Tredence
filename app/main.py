
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .engine import engine
from .models import (
    GraphCreateRequest,
    GraphCreateResponse,
    GraphRunRequest,
    GraphRunResponse,
    RunStateResponse,
)
from . import workflows  # noqa: F401  # ensures tools are registered on import


app = FastAPI(title="Minimal Agent Workflow Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/graph/create", response_model=GraphCreateResponse)
async def create_graph(spec: GraphCreateRequest) -> GraphCreateResponse:
    graph_id = engine.create_graph(spec)
    return GraphCreateResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(payload: GraphRunRequest) -> GraphRunResponse:
    if payload.graph_id not in engine.graphs:
        raise HTTPException(status_code=404, detail="Graph not found")

    result = await engine.run_graph(payload.graph_id, payload.initial_state)
    return GraphRunResponse(
        run_id=result.run_id,
        final_state=result.state,
        log=result.log,
    )


@app.get("/graph/state/{run_id}", response_model=RunStateResponse)
async def get_run_state(run_id: str) -> RunStateResponse:
    try:
        run = engine.get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Run not found")  # noqa: B904

    return RunStateResponse(
        run_id=run.run_id,
        graph_id=run.graph_id,
        status=run.status,  # type: ignore[arg-type]
        state=run.state,
        error=run.error,
    )
