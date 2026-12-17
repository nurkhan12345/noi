from parcelflow.models import ParcelError, ParcelRequest

MAX_WEIGHT_KG = 30
MAX_SIDE_CM = 150


def validate(request: ParcelRequest) -> None:
    if not request.sender:
        raise ParcelError("Укажите отправителя")
    if not request.receiver:
        raise ParcelError("Укажите получателя")
    if request.weight <= 0 or request.weight > MAX_WEIGHT_KG:
        raise ParcelError(f"Вес: от 0 до {MAX_WEIGHT_KG} кг")
    for side in (request.length, request.width, request.height):
        if side <= 0 or side > MAX_SIDE_CM:
            raise ParcelError(f"Габариты: от 0 до {MAX_SIDE_CM} см")
    if request.declared < 0:
        raise ParcelError("Ценность не может быть меньше 0")
