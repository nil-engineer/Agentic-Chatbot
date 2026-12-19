from dataclasses import dataclass
from datetime import datetime


@dataclass
class Order:
    _id: str
    product: str
    price: float
    customer: str
    date: datetime


MOCK_ORDERS = [
    Order(
        _id="60d0fe4f5311236168a109cc",
        product="Laptop",
        price=1200,
        customer="60d0fe4f5311236168a109ca",  # John Doe
        date=datetime.fromisoformat("2024-07-20T14:48:00+00:00"),
    ),
    Order(
        _id="60d0fe4f5311236168a109cd",
        product="Mouse",
        price=25,
        customer="60d0fe4f5311236168a109cb",  # Jane Smith
        date=datetime.fromisoformat("2024-07-19T11:20:00+00:00"),
    ),
    Order(
        _id="60d0fe4f5311236168a109ce",
        product="Keyboard",
        price=75,
        customer="60d0fe4f5311236168a109ca",  # John Doe
        date=datetime.fromisoformat("2024-07-18T09:05:00+00:00"),
    ),
]
