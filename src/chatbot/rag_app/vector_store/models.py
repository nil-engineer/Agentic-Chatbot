from typing import TypedDict, Any


class UpsertChunkParams(TypedDict):
    id: str
    doc_id: str
    chunk_index: int
    text: str
    embedding: list[float]
    metadata: Any