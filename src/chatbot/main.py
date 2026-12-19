from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.chatbot.mcp_app.client.mcp_client_service import mcp_client
from src.chatbot.routes import (
    chat_route,
    agent_route,
    order_route,
    customer_route,
    weather_route,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # yield
    # if mcp_client and mcp_client.initialized:
    #     if mcp_client._session_context:
    #         await mcp_client._session_context.__aexit__(None, None, None)
    #     if mcp_client._streams_context:
    #         await mcp_client._streams_context.__aexit__(None, None, None)


# api_key = settings.gemini_api_key
# gemini = GeminiService(model_name=settings.gemini_model)

app = FastAPI(title="Agentic Chatbot API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_route.router, prefix="/api/chat", tags=["Chat"])
app.include_router(agent_route.router, prefix="/api/agent", tags=["Agent"])
app.include_router(order_route.router, prefix="/api/orders", tags=["Orders"])
app.include_router(customer_route.router, prefix="/api/customers", tags=["Customers"])
app.include_router(weather_route.router, prefix="/api/weather", tags=["Weather"])


@app.get("/health")
async def health():
    return {"status": "ok"}
