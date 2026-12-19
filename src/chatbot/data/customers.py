from dataclasses import dataclass
from datetime import datetime


@dataclass
class Customer:
    _id: str
    name: str
    email: str
    joinedAt: datetime


MOCK_CUSTOMERS = [
    Customer(
        _id="60d0fe4f5311236168a109ca",
        name="John Doe",
        email="john.doe@example.com",
        joinedAt=datetime.fromisoformat("2023-01-15T10:00:00+00:00"),
    ),
    Customer(
        _id="60d0fe4f5311236168a109cb",
        name="Jane Smith",
        email="jane.smith@example.com",
        joinedAt=datetime.fromisoformat("2023-02-20T11:30:00+00:00"),
    ),
]
