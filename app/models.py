
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


JsonState = Dict[str, Any]


class Condition(BaseModel):
    key: str
    op: Literal["==", "!=", ">", "<", ">=", "<="]
    value: Any

    def evaluate(self, state: JsonState) -> bool:
        left = state.get(self.key)
        right = self.value

        if self.op == "==":
            return left == right
        if self.op == "!=":
            return left != right
        if self.op == ">":
            return left > right
        if self.op == "<":
            return left < right
        if self.op == ">=":
            return left >= right
        if self.op == "<=":
            return left <= right
        raise ValueError(f"Unsupported operator: {self.op}")


class Edge(BaseModel):
    from_node: str = Field(..., alias="from_node")
    to_node: str
    condition: Optional[Condition] = None


class NodeSpec(BaseModel):
    id: str
    tool: str


class GraphCreateRequest(BaseModel):
    nodes: List[NodeSpec]
    edges: List[Edge]
    start_node: str
    max_steps: int = 100


class GraphCreateResponse(BaseModel):
    graph_id: str


class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: JsonState = Field(default_factory=dict)


class StepLog(BaseModel):
    step: int
    node_id: str
    state: JsonState


class GraphRunResponse(BaseModel):
    run_id: str
    final_state: JsonState
    log: List[StepLog]


class RunStateResponse(BaseModel):
    run_id: str
    graph_id: str
    status: Literal["pending", "running", "completed", "failed"]
    state: JsonState
    error: Optional[str] = None
