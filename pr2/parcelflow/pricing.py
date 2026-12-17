from dataclasses import dataclass

from parcelflow.models import ParcelError, ParcelRequest

VOLUME_DIVISOR = 5000
FRAGILE_FEE = 500
INSURANCE_RATE = 0.01
ZONE_FACTORS = {"city": 1.0, "country": 1.5, "international": 3.0}


@dataclass(frozen=True)
class Tariff:
    """Стратегия расчёта: тариф хранит свои ставки и ограничения."""

    base: float
    per_kg: float
    international: bool = True

    def price(self, weight: float, zone: str) -> float:
        if zone not in ZONE_FACTORS:
            raise ParcelError("Неизвестная зона")
        if zone == "international" and not self.international:
            raise ParcelError("Overnight не доступен за рубеж")
        return self.base + weight * self.per_kg * ZONE_FACTORS[zone]


TARIFFS = {
    "standard": Tariff(800, 100),
    "express": Tariff(1500, 180),
    "overnight": Tariff(2500, 250, international=False),
    "economy": Tariff(500, 70),
}


def calculate_price(request: ParcelRequest) -> float:
    tariff = TARIFFS.get(request.tariff)
    if tariff is None:
        raise ParcelError("Неизвестный тариф")
    volume = request.length * request.width * request.height / VOLUME_DIVISOR
    price = tariff.price(max(request.weight, volume), request.zone)
    if request.fragile:
        price += FRAGILE_FEE
    price += request.declared * INSURANCE_RATE
    return round(price, 2)
