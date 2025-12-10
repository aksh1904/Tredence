
from __future__ import annotations

import uuid
from typing import Dict, List, Optional, Tuple

from .models import Edge, GraphCreateRequest, JsonState, StepLog
from .registry import registry


class Graph:
    def __init__(self, spec: GraphCreateRequest) -> None:
        self.id = str(uuid.uuid4())
        self.nodes = {node.id: node for node in spec.nodes}
        self.edges: List[Edge] = spec.edges
        self.start_node = spec.start_node
        self.max_steps = spec.max_steps

        if self.start_node not in self.nodes:
            raise ValueError("start_node must reference a valid node id")

    def next_node(self, current: str, state: JsonState) -> Optional[str]:
        """Determine the next node based on edges and conditions.

        Returns:
            - next node id
            - None if there is no valid next node (end of graph)
        """
        # Explicit end sentinel
        if current == "__end__":
            return None

        candidates = [e for e in self.edges if e.from_node == current]
        for edge in candidates:
            if edge.condition is None or edge.condition.evaluate(state):
                return edge.to_node
        return None


class RunResult:
    def __init__(self, run_id: str, graph_id: str) -> None:
        self.run_id = run_id
        self.graph_id = graph_id
        self.status: str = "pending"
        self.state: JsonState = {}
        self.log: List[StepLog] = []
        self.error: Optional[str] = None


class Engine:
    def __init__(self) -> None:
        self.graphs: Dict[str, Graph] = {}
        self.runs: Dict[str, RunResult] = {}

    def create_graph(self, spec: GraphCreateRequest) -> str:
        graph = Graph(spec)
        self.graphs[graph.id] = graph
        return graph.id

    def get_graph(self, graph_id: str) -> Graph:
        if graph_id not in self.graphs:
            raise KeyError(f"Graph '{graph_id}' not found")
        return self.graphs[graph_id]

    async def run_graph(self, graph_id: str, initial_state: JsonState) -> RunResult:
        graph = self.get_graph(graph_id)
        run_id = str(uuid.uuid4())
        result = RunResult(run_id=run_id, graph_id=graph_id)
        self.runs[run_id] = result

        state: JsonState = dict(initial_state)
        current_node = graph.start_node
        result.status = "running"

        try:
            for step in range(graph.max_steps):
                if current_node == "__end__":
                    break

                node_spec = graph.nodes.get(current_node)
                if node_spec is None:
                    raise ValueError(f"Unknown node id '{current_node}' in graph")

                tool_func = registry.get(node_spec.tool)
                # Tools are synchronous; the engine is async for future extension
                state = tool_func(state)

                result.log.append(StepLog(step=step, node_id=current_node, state=dict(state)))
                next_node = graph.next_node(current_node, state)
                if next_node is None:
                    break
                current_node = next_node

            result.status = "completed"
            result.state = state

        except Exception as exc:  # noqa: BLE001
            result.status = "failed"
            result.error = str(exc)
            result.state = state

        return result

    def get_run(self, run_id: str) -> RunResult:
        if run_id not in self.runs:
            raise KeyError(f"Run '{run_id}' not found")
        return self.runs[run_id]


engine = Engine()
