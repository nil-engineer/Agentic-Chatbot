import logging
from typing import Any

from mcp.server.mcpserver import MCPServer

from chatbot.settings import settings
from chatbot.rag_app import rag_engine
from src.chatbot.services import weather_service, customer_service, order_service

mcp = MCPServer("agentic-app")
logger = logging.getLogger(__name__)

@mcp.tool(
    name="getWeatherData",
    title="Get live weather by city or region",
    description="Retrieve the live weather data of a city from external API",
    structured_output=True,
)
async def get_weather_data(city: str, country: str | None = None) -> dict[str, Any]:
    query = f"{city}, {country}" if country else city
    data = await weather_service.fetch_weather_data(query)
    return data


@mcp.tool(
    name="getOrders",
    title="Fetch all orders",
    description="Retrieve all orders from the json data based on limit",
    structured_output=True,
)
async def get_orders(limit: int = 10) -> list[dict[str, Any]]:
    orders = await order_service.get_latest_orders(limit)
    return orders


@mcp.tool(
    name="getOrdersWithCustomerDetails",
    title="Fetch all orders with customer details",
    description="Retrieve the latest orders along with customer details (name) with optional limit",
    structured_output=True,
)
async def get_orders_with_customer_details(limit: int = 10) -> list[dict[str, Any]]:
    orders = await order_service.get_latest_orders_with_customer_details(limit)
    return orders


@mcp.tool(
    name="getOrderById",
    title="Fetch order by id",
    description="Retrieve order from the json data based on id",
    structured_output=True,
)
async def get_order_by_id(order_id: str) -> dict[str, Any]:
    order = await order_service.get_order_by_id(order_id)
    return order or {"error": f"Order '{order_id}' not found"}


@mcp.tool(
    name="getCustomers",
    title="Fetch all customers",
    description="Retrieve all customers from the data based on limit",
    structured_output=True,
)
async def get_customers(limit: int = 10) -> list[dict[str, Any]]:
    customers = await customer_service.get_latest_customers(limit)
    return customers


@mcp.tool(
    name="getCustomerById",
    title="Fetch customer by ID",
    description="Retrieve a customer from the json based on their id",
    structured_output=True,
)
async def get_customer_by_id(customer_id: str) -> dict[str, Any]:
    customer = await customer_service.get_customer_by_id(customer_id)
    return customer or {"error": f"Customer '{customer_id}' not found"}

@mcp.tool(
    name="ragSearch",
    title="Rag search",
    description="Retrieve relevant context from vector store for a user query",
    structured_output=True,
)
async def rag_search(query: str, top_k: int = 4) -> dict[str, Any]:
    logger.info("rag query: %s", query)
    result = await rag_engine.build_prompt(query, top_k)
    return result or {"error": f"Query '{query}' not found"}

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="localhost", port=settings.mcp_port)
