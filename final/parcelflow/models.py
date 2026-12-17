from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class Status(StrEnum):
    CREATED = "created"
    ACCEPTED = "accepted"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


TRANSITIONS: dict[Status, tuple[Status, ...]] = {
    Status.CREATED: (Status.ACCEPTED, Status.CANCELLED),
    Status.ACCEPTED: (Status.IN_TRANSIT, Status.CANCELLED),
    Status.IN_TRANSIT: (Status.DELIVERED,),
    Status.DELIVERED: (),
    Status.CANCELLED: (),
}


class ParcelError(ValueError):
    """Нарушение бизнес-правила."""


class NotFoundError(ParcelError):
    """Посылка не найдена."""


@dataclass(frozen=True)
class ParcelRequest:
    sender: str
    receiver: str
    weight: float
    length: float
    width: float
    height: float
    declared: float
    zone: str
    tariff: str
    fragile: bool = False


@dataclass
class Parcel:
    id: int
    sender: str
    receiver: str
    weight: float
    zone: str
    tariff: str
    price: float
    status: Status = Status.CREATED
    history: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Parcel":
        return cls(**{**data, "status": Status(data["status"])})
