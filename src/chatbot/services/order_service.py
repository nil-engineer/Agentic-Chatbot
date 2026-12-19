from dataclasses import asdict
from typing import Optional

from src.chatbot.data.customers import MOCK_CUSTOMERS
from src.chatbot.data.orders import MOCK_ORDERS, Order


def _serialize_order(order: Order) -> dict:
    data = asdict(order)
    data["date"] = order.date.isoformat()
    return data

async def get_latest_orders(limit: Optional[int] = None):
    sorted_orders = sorted(MOCK_ORDERS, key=lambda order: order.date, reverse=True)
    if limit and limit > 0:
        sorted_orders = sorted_orders[:limit]

    return [_serialize_order(order) for order in sorted_orders]


async def get_latest_orders_with_customer_details(limit: Optional[int] = None):
    sorted_orders = sorted(MOCK_ORDERS, key=lambda order: order.date, reverse=True)
    if limit is not None and limit > 0:
        sorted_orders = sorted_orders[:limit]

    orders = []
    for order in sorted_orders:
        customer = next((c for c in MOCK_CUSTOMERS if c._id == order.customer), None)
        new_order = _serialize_order(order)
        new_order["customer"] = customer.name if customer else None
        orders.append(new_order)

    return orders


async def get_order_by_id(order_id: str):
    order = next((o for o in MOCK_ORDERS if o._id == order_id), None)
    return _serialize_order(order) if order else None
