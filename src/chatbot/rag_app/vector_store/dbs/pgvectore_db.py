import json
import logging
from typing import Optional, Any

import asyncpg
from pgvector.asyncpg import register_vector

from chatbot.rag_app.vector_store.models import UpsertChunkParams
from chatbot.settings import settings

logger = logging.getLogger(__name__)


class VectorStorePgVector:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.initialized = False
        self.table_name = settings.pgvector_table or "rag_vectors"
        self.embedding_dims = settings.embedding_dims or 3072

    async def get_pool(self) -> asyncpg.Pool:
        if self.pool is not None:
            return self.pool

        # Ensure the pgvector extension exists before registering the type on the pool
        conn = await asyncpg.connect(settings.postgres_url)
        try:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")

        finally:
            await conn.close()

        pool = await asyncpg.create_pool(
            dsn=settings.postgres_url,
            init=register_vector,
        )
        self.pool = pool
        return pool

    async def initialize(self) -> None:
        if self.initialized: return
        logger.info("RAG (pgvector): Initializing vector store")
        pool = await self.get_pool()
        await pool.execute(f"CREATE TABLE IF NOT EXISTS {self.table_name} ("
                           f"id TEXT PRIMARY KEY, "
                           f"doc_id TEXT,"
                           f"chunk_index INT,"
                           f"content TEXT,"
                           f"metadata JSONB,"
                           f"embedding vector({self.embedding_dims}))")
        self.initialized = True
        logger.info("pgvector: Skipping all indexes (3072 dims exceed index limits )")

        # await pool.fetch(f"CREATE INDEX IF NOT EXISTS {self.table_name}_ivfflat"
        #                  f"ON {self.table_name}"
        #                  f"USING ivfflat (embedding vector_cosine_ops)"
        #                  f"WITH (lists = 100)  ")

    async def upsert(self, params: UpsertChunkParams):
        await self.initialize()
        pool = await self.get_pool()
        ids = params["id"]
        embeddings = params["embedding"]
        doc_id = params["doc_id"]
        chunk_index = params["chunk_index"]
        content = params["text"]
        metadata = json.dumps(
            {
                "doc_id": doc_id,
                "chunk_index": chunk_index,
                **(params.get("metadata") or {}),
            }
        )

        if len(embeddings) != self.embedding_dims:
            raise ValueError(
                f"Embedding dimension mismatch. Expected {self.embedding_dims} embeddings, got {len(embeddings)}."
                f"Check EMBEDDING_DIMS env and your Gemini embedding model.")

        await pool.execute(
            f"INSERT INTO {self.table_name} (id, doc_id, chunk_index, content, metadata, embedding) VALUES ($1, $2, $3, $4, $5, $6)"
            f" ON CONFLICT (id) DO UPDATE SET "
            f"doc_id = EXCLUDED.doc_id,"
            f"chunk_index = EXCLUDED.chunk_index,"
            f"content = EXCLUDED.content,"
            f"metadata = EXCLUDED.metadata,"
            f"embedding = EXCLUDED.embedding",
            ids, doc_id, chunk_index, content, metadata, embeddings
        )

    async def search(self, embedding: list[float], top_k: int = 4) -> list[dict[str, Any]]:
        await self.initialize()
        pool = await self.get_pool()
        rows = await pool.fetch(
            f"""
                SELECT id, doc_id, chunk_index, content, metadata,
                       (embedding <=> $1) AS distance
                FROM {self.table_name}
                ORDER BY embedding <=> $1
                LIMIT $2
                """,
            embedding,
            top_k,
        )
        # embedding <=> $1 is the pgvector distance operator(L2 distance by default)
        return [
            {
                "id": row["id"],
                "text": row["content"],
                "metadata": json.loads(row["metadata"]) if isinstance(row["metadata"], str) else row["metadata"],
                "distance": float(row["distance"]),
            }
            for row in rows
        ]
    # "cosine/distance logic" lives on the pgvector side
