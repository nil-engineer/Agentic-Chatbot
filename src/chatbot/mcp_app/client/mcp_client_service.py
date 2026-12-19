from contextlib import asynccontextmanager
from typing import Optional, AsyncIterator

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from chatbot.settings import settings


class MCPClientService:
    _instance: Optional[MCPClientService] = None

    def __init__(self):
        self.server: str = settings.server
        self.port: int = settings.mcp_port

    @classmethod
    def get_instance(cls) -> MCPClientService:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @asynccontextmanager
    async def session_scope(self) -> AsyncIterator[ClientSession]:
        url = f"{self.server.rstrip('/')}:{self.port}/mcp"
        async with streamable_http_client(url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                yield session


mcp_client = MCPClientService.get_instance()
