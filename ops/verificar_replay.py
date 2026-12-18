"""Prueba de solo lectura contra el visor desplegado. No conserva archivos privados."""

import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright


def verify():
    url = os.environ.get("MATUYA_URL", "https://wps.jairoserrano.dev/").rstrip("/") + "/"
    auth = None
    if os.environ.get("MATUYA_USER"):
        auth = {
            "username": os.environ["MATUYA_USER"],
            "password": os.environ["MATUYA_PASS"],
        }
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--enable-unsafe-swiftshader"]
        )
        page = browser.new_page(
            viewport={"width": 1300, "height": 820}, http_credentials=auth
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "request",
            lambda r: (
                errors.append("Escritura inesperada")
                if r.method not in ("GET", "HEAD")
                else None
            ),
        )
        page.goto(url + "campo.html?replay=last")
        page.wait_for_function(
            "document.querySelector('#stamp')?.innerText.includes('Paso')"
        )
        page.click("#next")
        page.wait_for_function("document.querySelector('#rail').value>0")
        page.click("#prev")
        page.select_option("#rate", "2")
        page.click("#play")
        page.wait_for_function("document.querySelector('#rail').value>1")
        page.click("#play")
        with page.expect_download() as download:
            page.click("#save")
        path = Path(tmp) / "episode.json"
        download.value.save_as(path)
        raw = path.read_bytes()
        body = json.loads(raw)
        digest = hashlib.sha256(raw.partition(b',"data":')[2][:-1]).hexdigest()
        assert digest == body["sha256"]
        page.set_input_files("#open", path)
        page.wait_for_function(
            "document.querySelector('#range').innerText.includes('local')"
        )
        assert page.locator("#digest").inner_text() == digest
        print(len(body["data"]["frames"]), "muestras verificadas")
        path.write_bytes(raw.replace(b'"version":1', b'"version":2', 1))
        page.set_input_files("#open", path)
        page.wait_for_function(
            "document.querySelector('#error').innerText.includes('huella')"
        )
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    verify()
