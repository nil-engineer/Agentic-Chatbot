from chatbot.rag_app.vector_store.dbs.chroma_db import VectorStoreChroma
from chatbot.rag_app.vector_store.dbs.pgvectore_db import VectorStorePgVector
from chatbot.settings import settings


def get():
    backend = settings.vector_db or "chroma"
    if backend == "chroma":
        return VectorStoreChroma()
    if backend == "pgvector":
        return VectorStorePgVector()
    raise ValueError("Invalid VECTOR_DB value. Use pgvector or chroma.")