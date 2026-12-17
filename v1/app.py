# ParcelFlow v1: намеренно "грязная" версия. Всё в одном файле.
import json
import os
import sys  # [лишний импорт]
import random  # [лишний импорт]
from datetime import datetime
from flask import Flask, request, redirect

app = Flask(__name__)
DB = os.environ.get("PARCELFLOW_DB", "data.json")
unused_counter = 0


# [опасно] изменяемый аргумент по умолчанию
def add_history(status, history=[]):
    history = history + [{"status": status, "at": datetime.now().isoformat()}]
    return history


# [опасно] open без with, голый except
def load():
    try:
        f = open(DB, encoding="utf-8")
        data = json.loads(f.read())
        f.close()
        return data
    except:
        return []


def save(data):
    f = open(DB, "w", encoding="utf-8")
    f.write(json.dumps(data, ensure_ascii=False, indent=2))
    f.close()


def page(body):
    return """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ParcelFlow</title>
<style>
body{font-family:system-ui,sans-serif;max-width:720px;margin:24px auto;padding:0 16px}
label{display:block;margin:8px 0}
table{border-collapse:collapse;width:100%%}
td,th{border:1px solid #999;padding:6px;text-align:left}
.error{color:#b00020}
</style></head><body><h1>ParcelFlow</h1>%s</body></html>""" % body


# [god-функция] валидация, расчёт, запись, HTML и print вместе
@app.route("/", methods=["GET", "POST"])
def index():
    msg = ""
    if request.method == "POST":
        try:
            sender = request.form.get("sender", "").strip()
            receiver = request.form.get("receiver", "").strip()
            weight = float(request.form.get("weight", ""))
            length = float(request.form.get("length", ""))
            width = float(request.form.get("width", ""))
            height = float(request.form.get("height", ""))
            declared = float(request.form.get("declared") or 0)
        except:
            return page('<p class="error">Введите числа</p><a href="/">Назад</a>'), 400
        zone = request.form.get("zone")
        tariff = request.form.get("tariff")
        fragile = request.form.get("fragile") == "on"
        if sender == "":
            return page('<p class="error">Укажите отправителя</p><a href="/">Назад</a>'), 400
        if receiver == "":
            return page('<p class="error">Укажите получателя</p><a href="/">Назад</a>'), 400
        # [магические числа] лимиты веса и габаритов
        if weight <= 0 or weight > 30:
            return page('<p class="error">Вес: от 0 до 30 кг</p><a href="/">Назад</a>'), 400
        if length <= 0 or length > 150:
            return page('<p class="error">Габариты: от 0 до 150 см</p><a href="/">Назад</a>'), 400
        if width <= 0 or width > 150:
            return page('<p class="error">Габариты: от 0 до 150 см</p><a href="/">Назад</a>'), 400
        if height <= 0 or height > 150:
            return page('<p class="error">Габариты: от 0 до 150 см</p><a href="/">Назад</a>'), 400
        if declared < 0:
            return page('<p class="error">Ценность не может быть меньше 0</p><a href="/">Назад</a>'), 400
        # объёмный вес
        vol = length * width * height / 5000
        if vol > weight:
            w = vol
        else:
            w = weight
        # [длинный if/elif + дублирование]
        if tariff == "standard":
            if zone == "city":
                price = 800 + w * 100
            elif zone == "country":
                price = 800 + w * 100 * 1.5
            elif zone == "international":
                price = 800 + w * 100 * 3
            else:
                return page('<p class="error">Неизвестная зона</p>'), 400
        elif tariff == "express":
            if zone == "city":
                price = 1500 + w * 180
            elif zone == "country":
                price = 1500 + w * 180 * 1.5
            elif zone == "international":
                price = 1500 + w * 180 * 3
            else:
                return page('<p class="error">Неизвестная зона</p>'), 400
        elif tariff == "overnight":
            if zone == "city":
                price = 2500 + w * 250
            elif zone == "country":
                price = 2500 + w * 250 * 1.5
            elif zone == "international":
                return page('<p class="error">Overnight не доступен за рубеж</p>'), 400
            else:
                return page('<p class="error">Неизвестная зона</p>'), 400
        elif tariff == "economy":
            if zone == "city":
                price = 500 + w * 70
            elif zone == "country":
                price = 500 + w * 70 * 1.5
            elif zone == "international":
                price = 500 + w * 70 * 3
            else:
                return page('<p class="error">Неизвестная зона</p>'), 400
        else:
            return page('<p class="error">Неизвестный тариф</p>'), 400
        if fragile:
            price = price + 500
        if declared > 0:
            price = price + declared * 0.01
        price = round(price, 2)
        data = load()
        new_id = 1
        for p in data:
            if p["id"] >= new_id:
                new_id = p["id"] + 1
        data.append({"id": new_id, "sender": sender, "receiver": receiver,
                     "weight": weight, "zone": zone, "tariff": tariff,
                     "price": price, "status": "created",
                     "history": add_history("created")})
        save(data)
        print("Создана посылка %s, цена %s" % (new_id, price))
        msg = "<p id='result'>Посылка №%d создана. Стоимость: %.2f тг</p>" % (new_id, price)
    rows = ""
    for p in load():
        # [дублирование] похожая логика переходов есть в change_status
        if p["status"] == "created":
            buttons = ["accepted", "cancelled"]
        elif p["status"] == "accepted":
            buttons = ["in_transit", "cancelled"]
        elif p["status"] == "in_transit":
            buttons = ["delivered"]
        else:
            buttons = []
        actions = ""
        for b in buttons:
            actions += ('<form method="post" action="/status/%d" style="display:inline">'
                        '<button name="status" value="%s">%s</button></form> ') % (p["id"], b, b)
        rows += ('<tr data-id="%d"><td>%d</td><td>%s → %s</td><td>%.2f</td>'
                 '<td class="status">%s</td><td>%s</td></tr>') % (
            p["id"], p["id"], esc(p["sender"]), esc(p["receiver"]), p["price"],
            p["status"], actions)
    form = """<form method="post">
<label>Отправитель <input name="sender"></label>
<label>Получатель <input name="receiver"></label>
<label>Вес, кг <input name="weight"></label>
<label>Длина, см <input name="length"></label>
<label>Ширина, см <input name="width"></label>
<label>Высота, см <input name="height"></label>
<label>Ценность, тг <input name="declared" value="0"></label>
<label>Зона <select name="zone"><option>city</option><option>country</option>
<option>international</option></select></label>
<label>Тариф <select name="tariff"><option>standard</option><option>express</option>
<option>overnight</option><option>economy</option></select></label>
<label><input type="checkbox" name="fragile"> Хрупкое</label>
<button>Создать посылку</button></form>"""
    table = ("<h2>Посылки</h2><table><tr><th>№</th><th>Маршрут</th><th>Цена</th>"
             "<th>Статус</th><th>Действия</th></tr>%s</table>") % rows
    return page(msg + form + table)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@app.route("/status/<int:pid>", methods=["POST"])
def change_status(pid):
    new = request.form.get("status")
    data = load()
    for p in data:
        if p["id"] == pid:
            old = p["status"]
            if old == "created" and new in ["accepted", "cancelled"]:
                p["status"] = new
            elif old == "accepted" and new in ["in_transit", "cancelled"]:
                p["status"] = new
            elif old == "in_transit" and new == "delivered":
                p["status"] = new
            else:
                return page('<p class="error">Недопустимый переход</p>'), 400
            p["history"] = add_history(new, p["history"])
            save(data)
            print("Статус %s: %s -> %s" % (pid, old, new))
            return redirect("/")
    return page('<p class="error">Посылка не найдена</p>'), 404


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "5000")), debug=False)
