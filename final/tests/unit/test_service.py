import pytest

from parcelflow.models import NotFoundError, ParcelError, ParcelRequest, Status
from parcelflow.service import ParcelService
from parcelflow.storage import JsonStorage


@pytest.fixture
def service(tmp_path):
    return ParcelService(JsonStorage(tmp_path / "data.json"))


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


def test_create_persists_with_new_id(service):
    service.create(make())
    service.create(make())
    assert [p.id for p in service.list_parcels()] == [1, 2]


def test_limits_are_inclusive(service):
    assert service.create(make(weight=30, length=150)).id == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"sender": ""},
        {"weight": 0},
        {"weight": 30.01},
        {"height": 151},
        {"declared": -1},
    ],
)
def test_invalid_input_is_not_saved(service, changes):
    with pytest.raises(ParcelError):
        service.create(make(**changes))
    assert service.list_parcels() == []


def test_status_flow(service):
    service.create(make())
    service.change_status(1, "accepted")
    parcel = service.list_parcels()[0]
    assert parcel.status is Status.ACCEPTED
    assert len(parcel.history) == 2


def test_forbidden_transition(service):
    service.create(make())
    with pytest.raises(ParcelError, match="переход"):
        service.change_status(1, "delivered")


def test_unknown_parcel(service):
    with pytest.raises(NotFoundError):
        service.change_status(99, "accepted")
