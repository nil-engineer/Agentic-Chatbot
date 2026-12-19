import asyncio
import logging
import uuid
from pathlib import Path

from chatbot.rag_app.vector_store import vector_store
from chatbot.services.gemini_service import gemini
from chatbot.settings import settings

chunk_size = settings.rag_chunk_size or 800
chunk_overlap = settings.rag_chunk_overlap or 100
logger = logging.getLogger(__name__)


def chunk_text(text: str) -> list[str]:
    chunks: list[str] = []

    if chunk_size <= chunk_overlap:
        raise ValueError("rag_chunk_size must be greater than rag_chunk_overlap")

    i = 0
    while i < len(text):
        end = min(len(text), i + chunk_size)
        chunks.append(text[i:end])
        i += chunk_size - chunk_overlap
    return chunks


async def ingest_folder():
    store = vector_store.get()
    docs_dir = Path("src/chatbot/data/rag_docs")

    filenames = [p.name for p in docs_dir.iterdir() if p.is_file()]
    for filename in filenames:
        if not filename.endswith(".md") and not filename.endswith(".txt"):
            continue
        file_path = docs_dir / filename
        if file_path.is_file():
            raw_data = file_path.read_text(encoding="utf-8")
            # convert text to chunks
            chunks = chunk_text(raw_data)
            # fetch embedding values for each chunk
            if not chunks: continue
            embeddings = await gemini.generate_embeddings(chunks, task_type="RETRIEVAL_DOCUMENT")
            for i in range(len(chunks)):
                await store.upsert({
                    "id": str(uuid.uuid4()),
                    "doc_id": filename,
                    "chunk_index": i,
                    "text": chunks[i],
                    "embedding": embeddings[i],
                    "metadata": {"source": str(file_path)}
                })
            logger.info("Ingested: %s", filename)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(ingest_folder())
# If CHUNK_SIZE = 800 and OVERLAP = 100:
# first chunk: 0 -> 800
# next start index: 800 -100 = 700
# second chunk: 700 -> 1500
# next start: 1500 - 100 = 1400
# ...and so on
