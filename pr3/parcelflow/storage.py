import json
from pathlib import Path

from parcelflow.models import Parcel


class JsonStorage:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> list[Parcel]:
        try:
            with self.path.open(encoding="utf-8") as file:
                return [Parcel.from_dict(item) for item in json.load(file)]
        except (OSError, ValueError):
            return []

    def save(self, parcels: list[Parcel]) -> None:
        with self.path.open("w", encoding="utf-8") as file:
            data = [parcel.to_dict() for parcel in parcels]
            json.dump(data, file, ensure_ascii=False, indent=2)
