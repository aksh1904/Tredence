
# Minimal Agent Workflow Engine (FastAPI)

This is a small backend-only project implementing a minimal agent workflow / graph
engine as described in the assignment.

It uses **FastAPI** and **Python 3.10+**.

## Features

- Nodes as Python functions that read/modify a shared state dict
- Simple tool registry for reusable functions
- Graph definition with nodes and conditional edges (branching)
- Simple looping support using conditional edges
- In-memory storage of graphs and runs
- Example workflow: **Summarization + Refinement** (Option B)

## Project Structure

```text
.
├── app
│   ├── __init__.py
│   ├── main.py          # FastAPI app + endpoints
│   ├── engine.py        # Graph engine & run loop
│   ├── models.py        # Pydantic models
│   ├── registry.py      # Tool registry
│   └── workflows.py     # Example workflow tools
├── README.md
└── requirements.txt
```

## How to Run Locally

1. Create and activate a virtual environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate          # On Windows: .venv\Scripts\activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the FastAPI server

```bash
uvicorn app.main:app --reload
```

The server will start on http://127.0.0.1:8000.

4. Open the interactive docs

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Overview

### 1. Create a graph

POST /graph/create

Sample body for the built-in Summarization + Refinement workflow:

```json
{
  "nodes": [
    {"id": "split", "tool": "split_text"},
    {"id": "summarize", "tool": "summarize_chunks"},
    {"id": "merge", "tool": "merge_summaries"},
    {"id": "refine", "tool": "refine_summary"}
  ],
  "edges": [
    {"from_node": "split", "to_node": "summarize"},
    {"from_node": "summarize", "to_node": "merge"},
    {"from_node": "merge", "to_node": "refine"},
    {
      "from_node": "refine",
      "to_node": "refine",
      "condition": {"key": "summary_length", "op": ">", "value": 200}
    },
    {
      "from_node": "refine",
      "to_node": "__end__",
      "condition": {"key": "summary_length", "op": "<=", "value": 200}
    }
  ],
  "start_node": "split",
  "max_steps": 50
}
```

Response:

```json
{ "graph_id": "some-uuid" }
```

### 2. Run a graph

POST /graph/run

Example body:

```json
{
  "graph_id": "GRAPH_ID_FROM_CREATE",
  "initial_state": {
    "text": "Your long text goes here ...",
    "chunk_size": 50,
    "target_length": 200
  }
}
```

Response:

```json
{
  "run_id": "some-run-uuid",
  "final_state": { "...": "..." },
  "log": [
    {"step": 0, "node_id": "split", "state": {...}}
  ]
}
```

### 3. Get state of a run

GET /graph/state/{run_id}

Response:

```json
{
  "run_id": "some-run-uuid",
  "graph_id": "graph-uuid",
  "status": "completed",
  "state": { "...": "..." }
}
```

Currently, runs execute synchronously, so this returns the final state.
It is easy to extend this to background tasks and WebSockets if needed.

## Pushing to GitHub

From the project root (where this README lives):

```bash
git init
git add .
git commit -m "Initial commit: minimal agent workflow engine"
git branch -M main
git remote add origin YOUR_GITHUB_REMOTE_URL
git push -u origin main
```

Replace YOUR_GITHUB_REMOTE_URL with the URL of your new GitHub repository.

## Possible Improvements

If you had more time, natural next steps could be:

- Persist graphs and runs in SQLite/Postgres instead of in-memory
- WebSocket endpoint to stream node execution logs
- Background execution for long-running workflows
- Fancier branching / looping DSL
- Authentication / multi-user support
