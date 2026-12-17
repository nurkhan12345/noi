import pytest

from parcelflow.models import ParcelError, ParcelRequest
from parcelflow.pricing import calculate_price


def make(**changes) -> ParcelRequest:
    data = dict(
        sender="A",
        receiver="B",
        weight=2,
        length=10,
        width=10,
        height=10,
        declared=0,
        zone="city",
        tariff="standard",
    )
    return ParcelRequest(**{**data, **changes})


@pytest.mark.parametrize(
    ("tariff", "expected"),
    [("standard", 1000), ("express", 1860), ("overnight", 3000), ("economy", 640)],
)
def test_city_tariffs(tariff, expected):
    assert calculate_price(make(tariff=tariff)) == expected


def test_volume_weight_wins():
    assert calculate_price(make(length=100, width=50, height=10)) == 1800


def test_fragile_and_insurance():
    assert calculate_price(make(fragile=True, declared=1000)) == 1510


@pytest.mark.parametrize(
    "changes",
    [{"tariff": "x"}, {"zone": "x"}, {"tariff": "overnight", "zone": "international"}],
)
def test_invalid_combination(changes):
    with pytest.raises(ParcelError):
        calculate_price(make(**changes))
