import os
import socket
import subprocess
import sys
import time

import pytest
from playwright.sync_api import Page, expect


@pytest.fixture
def server(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "PARCELFLOW_DB": str(tmp_path / "d.json")}
    proc = subprocess.Popen([sys.executable, "app.py"], env=env)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    proc.terminate()
    proc.wait()


def create(page: Page, url: str, weight: str = "2") -> None:
    page.goto(url)
    fields = {
        "sender": "Алия",
        "receiver": "Данияр",
        "weight": weight,
        "length": "10",
        "width": "10",
        "height": "10",
        "declared": "1000",
    }
    for name, value in fields.items():
        page.fill(f"input[name={name}]", value)
    page.select_option("select[name=zone]", "country")
    page.select_option("select[name=tariff]", "express")
    page.check("input[name=fragile]")
    page.get_by_role("button", name="Создать посылку").click()


def test_create_and_update_status(page: Page, server: str):
    create(page, server)
    expect(page.locator("#result")).to_contain_text("2550.00")
    page.get_by_role("button", name="accepted").click()
    expect(page.locator("td.status")).to_have_text("accepted")
    page.get_by_role("button", name="in_transit").click()
    expect(page.locator("td.status")).to_have_text("in_transit")


def test_overweight_is_rejected(page: Page, server: str):
    create(page, server, weight="31")
    expect(page.locator(".error")).to_contain_text("Вес")
    page.goto(server)
    expect(page.locator("tr[data-id]")).to_have_count(0)
