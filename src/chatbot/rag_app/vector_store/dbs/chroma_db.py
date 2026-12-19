from typing import Any, Optional

import chromadb
from chromadb import AsyncClientAPI
from chromadb.api.models.AsyncCollection import AsyncCollection

from chatbot.rag_app.vector_store.models import UpsertChunkParams
from chatbot.settings import settings

COLLECTION = settings.chroma_collection or "rag_docs"

class VectorStoreChroma:
    def __init__(self):
        self.chroma_client: Optional[AsyncClientAPI] = None
        self.collection: Optional[AsyncCollection] = None


    async def _get_collection(self) -> AsyncCollection:
        if self.collection is not None:
            return self.collection
        client = await chromadb.AsyncHttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
            ssl=settings.chroma_ssl,
        )
        collection = await client.get_or_create_collection(
            name=COLLECTION,
            embedding_function=None,
            metadata={"hnsw:space": "cosine"},
        )

        self.chroma_client = client
        self.collection = collection
        return collection

    async def upsert(self, params: UpsertChunkParams) -> None:
        collection = await self._get_collection()
        await collection.upsert(
            ids=[params["id"]],
            embeddings=[params["embedding"]],
            documents=[params["text"]],
            metadatas=[
                {
                    "doc_id": params["doc_id"],
                    "chunk_index": params["chunk_index"],
                    **(params.get("metadata") or {})
                }
            ],
        )

    async def search(self, embedding: list[float], top_k: int = 4) -> list[dict[str, Any]]:
        collection = await self._get_collection()
        response = await collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
        )
        ids = (response.get("ids") or [[]])[0]
        docs = (response.get("documents") or [[]])[0]
        metadatas = (response.get("metadatas") or [[]])[0]
        distances = (response.get("distances") or [[]])[0]
        results = [
            {
                "id": chunk_id,
                "text": doc,
                "metadata": meta,
                "distance": distance,
            }
            for chunk_id, doc, meta, distance in zip(ids, docs, metadatas, distances)
        ]
        return results
