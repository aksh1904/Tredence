
from __future__ import annotations

from typing import Dict, List

from .registry import tool


@tool("split_text")
def split_text(state: Dict) -> Dict:
    """Split input text into chunks of roughly `chunk_size` words."""
    text: str = state.get("text", "")
    chunk_size: int = int(state.get("chunk_size", 50))

    words = text.split()
    chunks: List[str] = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)

    state["chunks"] = chunks
    return state


@tool("summarize_chunks")
def summarize_chunks(state: Dict) -> Dict:
    """Create a naive summary for each chunk by taking the first N words."""
    chunks: List[str] = state.get("chunks", [])
    per_chunk_limit: int = int(state.get("per_chunk_limit", 20))

    summaries: List[str] = []
    for chunk in chunks:
        words = chunk.split()
        summaries.append(" ".join(words[:per_chunk_limit]))

    state["summaries"] = summaries
    return state


@tool("merge_summaries")
def merge_summaries(state: Dict) -> Dict:
    """Merge all summaries into a single text block."""
    summaries: List[str] = state.get("summaries", [])
    merged = " ".join(summaries)
    state["summary"] = merged.strip()
    state["summary_length"] = len(state["summary"])
    return state


@tool("refine_summary")
def refine_summary(state: Dict) -> Dict:
    """Refine the summary by trimming it towards the target length."""
    summary: str = state.get("summary", "")
    target_length: int = int(state.get("target_length", 200))

    if len(summary) <= target_length:
        # Already under limit; just update the length
        state["summary_length"] = len(summary)
        return state

    # Naive refinement: keep the first `target_length` characters,
    # then trim back to the last complete word boundary
    truncated = summary[:target_length]
    if " " in truncated:
        truncated = truncated.rsplit(" ", 1)[0]

    state["summary"] = truncated.strip()
    state["summary_length"] = len(state["summary"])
    return state
