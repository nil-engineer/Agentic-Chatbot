from dataclasses import asdict
from typing import Optional

from src.chatbot.data.customers import MOCK_CUSTOMERS, Customer


def _serialize_customer(customer: Customer) -> dict:
    data = asdict(customer)
    data["joinedAt"] = customer.joinedAt.isoformat()
    return data

async def get_latest_customers(limit: Optional[int] = None):
    sorted_customers = sorted(
        MOCK_CUSTOMERS, key=lambda customer: customer.joinedAt, reverse=True
    )
    if limit is not None and limit > 0:
        sorted_customers = sorted_customers[:limit]
    return [_serialize_customer(c) for c in sorted_customers]


async def get_customer_by_id(customer_id: str):
    customer = next((c for c in MOCK_CUSTOMERS if c._id == customer_id), None)
    return _serialize_customer(customer) if customer else None
