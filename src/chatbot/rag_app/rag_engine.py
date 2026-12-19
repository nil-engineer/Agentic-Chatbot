import json
import logging
from typing import Any

from chatbot.rag_app.vector_store import vector_store
from chatbot.services.gemini_service import gemini
from chatbot.settings import settings


# class RagChunk:
#     id: str
#     text: str
#     metadata: Any
#     score: float | None

logger = logging.getLogger(__name__)

async def build_prompt(query: str, top_k: int = 4):
    try:
        store = vector_store.get()
        logger.info("RAG: Vector store initialized")
        logger.info("RAG: Generating embeddings...")
        embeddings = await gemini.generate_embeddings(query)
        if not embeddings:
            raise RuntimeError("Failed to generate query embedding")
        query_embedding = embeddings[0]
        if not query_embedding:
            raise RuntimeError("Failed to generate query embedding")

        logger.info("RAG: Embeddings generated")
        if len(query_embedding) != settings.embedding_dims:
            raise RuntimeError(f"Embedding dimension mismatch. Gemini returned {len(query_embedding)} dims "
                            f"but EMBEDDING_DIMS env is set to {settings.embedding_dims}")

        logger.info("RAG: Searching vector DB...")
        results = await store.search(query_embedding, top_k)
        context = "\n\n".join(
            f"SOURCE {i + 1}:\n{r['text']}\nMETA: {json.dumps(r['metadata'])}"
            for i, r in enumerate(results)
        )

        if not len(results):
            return {
                "prompt": f"No matching documents found for query: {query}",
                "sources": []
            }

        prompt = ("You are an assistant that answers question only using the information in the context. "
                  "If the answer is not present, reply: 'I don't have enough information.' \n\n"
                  f"CONTEXT: {context} \n\n"
                  f"QUESTION: {query} \n\n"    
                  f"ANSWER: ")
        return {"prompt": prompt, "sources": results}
    except Exception as e:
        logger.error("RAG PIPELINE ERROR: %s", e)
        raise