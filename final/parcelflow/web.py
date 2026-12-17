from collections.abc import Mapping
from html import escape

from flask import Flask, redirect, request

from parcelflow.models import (
    TRANSITIONS,
    NotFoundError,
    Parcel,
    ParcelError,
    ParcelRequest,
)
from parcelflow.pricing import TARIFFS, ZONE_FACTORS
from parcelflow.service import ParcelService

FIELDS = {
    "sender": "Отправитель",
    "receiver": "Получатель",
    "weight": "Вес, кг",
    "length": "Длина, см",
    "width": "Ширина, см",
    "height": "Высота, см",
    "declared": "Ценность, тг",
}

LAYOUT = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ParcelFlow</title><style>
body{{font-family:system-ui,sans-serif;max-width:720px;margin:24px auto;padding:0 16px}}
label{{display:block;margin:8px 0}} table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #999;padding:6px;text-align:left}} .error{{color:#b00020}}
</style></head><body><h1>ParcelFlow</h1>{body}</body></html>"""


def parse_form(form: Mapping[str, str]) -> ParcelRequest:
    try:
        numbers = {
            name: float(form.get(name, ""))
            for name in ("weight", "length", "width", "height")
        }
        declared = float(form.get("declared") or 0)
    except ValueError:
        raise ParcelError("Введите числа") from None
    return ParcelRequest(
        sender=form.get("sender", "").strip(),
        receiver=form.get("receiver", "").strip(),
        declared=declared,
        zone=form.get("zone", ""),
        tariff=form.get("tariff", ""),
        fragile=form.get("fragile") == "on",
        **numbers,
    )


def render_row(p: Parcel) -> str:
    actions = "".join(
        f'<form method="post" action="/status/{p.id}" style="display:inline">'
        f'<button name="status" value="{s}">{s}</button></form> '
        for s in TRANSITIONS[p.status]
    )
    route = f"{escape(p.sender, False)} → {escape(p.receiver, False)}"
    return (
        f'<tr data-id="{p.id}"><td>{p.id}</td><td>{route}</td>'
        f'<td>{p.price:.2f}</td><td class="status">{p.status}</td>'
        f"<td>{actions}</td></tr>"
    )


def render_select(name: str, label: str, options: Mapping[str, object]) -> str:
    items = "".join(f"<option>{o}</option>" for o in options)
    return f'<label>{label} <select name="{name}">{items}</select></label>'


def render_index(parcels: list[Parcel], message: str = "") -> str:
    inputs = "".join(
        f'<label>{label} <input name="{name}"'
        f"{' value=0' if name == 'declared' else ''}></label>"
        for name, label in FIELDS.items()
    )
    form = (
        f'<form method="post">{inputs}'
        f"{render_select('zone', 'Зона', ZONE_FACTORS)}"
        f"{render_select('tariff', 'Тариф', TARIFFS)}"
        '<label><input type="checkbox" name="fragile"> Хрупкое</label>'
        "<button>Создать посылку</button></form>"
    )
    rows = "".join(render_row(p) for p in parcels)
    table = (
        "<h2>Посылки</h2><table><tr><th>№</th><th>Маршрут</th><th>Цена</th>"
        f"<th>Статус</th><th>Действия</th></tr>{rows}</table>"
    )
    return LAYOUT.format(body=message + form + table)


def create_app(service: ParcelService) -> Flask:
    app = Flask(__name__)

    @app.errorhandler(ParcelError)
    def handle_error(error: ParcelError) -> tuple[str, int]:
        body = f'<p class="error">{error}</p><a href="/">Назад</a>'
        code = 404 if isinstance(error, NotFoundError) else 400
        return LAYOUT.format(body=body), code

    @app.route("/", methods=["GET", "POST"])
    def index() -> str:
        message = ""
        if request.method == "POST":
            parcel = service.create(parse_form(request.form))
            message = (
                f"<p id='result'>Посылка №{parcel.id} создана. "
                f"Стоимость: {parcel.price:.2f} тг</p>"
            )
        return render_index(service.list_parcels(), message)

    @app.post("/status/<int:parcel_id>")
    def change_status(parcel_id: int):
        service.change_status(parcel_id, request.form.get("status", ""))
        return redirect("/")

    return app
