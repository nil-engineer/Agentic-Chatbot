# Agentic Chatbot API

A Python backend built with **FastAPI**, **Google Gemini**, **Model Context Protocol (MCP)**, and **RAG** (supporting both **ChromaDB** and **PostgreSQL + pgvector**).

## Features

- **Chat & Agent APIs** (`/api/chat/`, `/api/agent/`) powered by Google Gemini (`google-genai`).
- **MCP Tool Server** exposing tools for:
  - **RAG Search** (`ragSearch`) over company knowledge base & product docs (`src/chatbot/data/rag_docs/`).
  - **Orders & Customers** (`getOrders`, `getOrdersWithCustomerDetails`, `getOrderById`, `getCustomers`, `getCustomerById`).
  - **Live Weather** (`getWeatherData`) via WeatherAPI.
- **Swappable Vector Store** (`VECTOR_DB=pgvector` or `VECTOR_DB=chroma`) with `gemini-embedding-001`.
- **REST Endpoints** for orders, customers, and weather.

## Tech Stack

- **Python** `>=3.14` (managed with [`uv`](https://docs.astral.sh/uv/))
- **FastAPI** + **Uvicorn**
- **Google GenAI SDK** (`google-genai`)
- **MCP** (`mcp[cli]`) over `streamable-http`
- **Vector Stores:** `chromadb` and `asyncpg` + `pgvector`
- **Config:** `pydantic-settings`

## Project Structure

```text
chatbot/
├── .env.example
├── pyproject.toml
├── uv.lock
└── src/
    └── chatbot/
        ├── main.py                 # FastAPI app & router registration
        ├── settings.py             # Pydantic settings (.env validation)
        ├── data/                   # Mock orders/customers & rag_docs/
        ├── mcp_app/
        │   ├── client/             # MCPClientService (session_scope)
        │   └── server/             # MCPServer & tool definitions
        ├── rag_app/
        │   ├── ingest.py           # Document chunking & ingestion script
        │   ├── rag_engine.py       # Query embedding & prompt builder
        │   └── vector_store/       # ChromaDB & pgvector implementations
        ├── routes/                 # FastAPI route handlers
        └── services/               # Gemini, Weather, Order, Customer services
```

## Setup

### 1. Install dependencies
```bash
uv sync
```

### 2. Configure environment variables
Copy `.env.example` to `.env` and fill in your API keys and database settings:
```bash
cp .env.example .env
```

Key variables:
- `GEMINI_API_KEY` — Google Gemini API key
- `WEATHER_API_KEY` — WeatherAPI key
- `GEMINI_MODEL` — Gemini model name (e.g. `gemini-2.5-flash`)
- `SERVER` / `MCP_PORT` — MCP server host and port (e.g. `http://localhost` / `8001`)
- `VECTOR_DB` — `pgvector` or `chroma`

### 3. Start your Vector Database

**Option A — pgvector (PostgreSQL):**
```bash
docker run -d --name pgvector \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=rag_vector_db \
  -p 5432:5432 \
  pgvector/pgvector:pg17
```

**Option B — ChromaDB:**
```bash
uv run chroma run --host localhost --port 8002 --path ./chroma_data
```

### 4. Ingest RAG documents
```bash
uv run python -m chatbot.rag_app.ingest
```

## Running the Application

Start the **MCP server** and **FastAPI server** in two terminals:

1. **MCP Server** (listens on `MCP_PORT`, e.g. `8001`):
   ```bash
   uv run python -m src.chatbot.mcp_app.server.mcp_server
   ```

2. **FastAPI Backend** (listens on `8000`):
   ```bash
   uv run uvicorn src.chatbot.main:app --reload --port 8000
   ```

Open Swagger UI at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/api/chat/` | Direct Gemini chat response |
| `POST` | `/api/agent/` | Gemini agent with MCP tools & RAG |
| `GET` | `/api/orders/` | List latest orders |
| `GET` | `/api/orders/{order_id}` | Get order by ID |
| `GET` | `/api/customers/` | List latest customers |
| `GET` | `/api/customers/{customer_id}` | Get customer by ID |
| `GET` | `/api/weather/?location=London` | Fetch current weather |
