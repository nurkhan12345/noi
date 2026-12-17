from datetime import datetime

from parcelflow.models import (
    TRANSITIONS,
    NotFoundError,
    Parcel,
    ParcelError,
    ParcelRequest,
    Status,
)
from parcelflow.pricing import calculate_price
from parcelflow.storage import JsonStorage
from parcelflow.validation import validate


def history_entry(status: Status) -> dict[str, str]:
    return {"status": status, "at": datetime.now().isoformat()}


class ParcelService:
    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def list_parcels(self) -> list[Parcel]:
        return self.storage.load()

    def create(self, request: ParcelRequest) -> Parcel:
        validate(request)
        price = calculate_price(request)
        parcels = self.storage.load()
        parcel = Parcel(
            id=max((p.id for p in parcels), default=0) + 1,
            sender=request.sender,
            receiver=request.receiver,
            weight=request.weight,
            zone=request.zone,
            tariff=request.tariff,
            price=price,
            history=[history_entry(Status.CREATED)],
        )
        self.storage.save([*parcels, parcel])
        return parcel

    def change_status(self, parcel_id: int, new: str) -> None:
        parcels = self.storage.load()
        parcel = next((p for p in parcels if p.id == parcel_id), None)
        if parcel is None:
            raise NotFoundError("Посылка не найдена")
        if new not in TRANSITIONS[parcel.status]:
            raise ParcelError("Недопустимый переход")
        parcel.status = Status(new)
        parcel.history.append(history_entry(parcel.status))
        self.storage.save(parcels)
