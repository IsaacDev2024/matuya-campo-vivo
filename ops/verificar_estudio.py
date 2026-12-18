"""Comprobar el observatorio de solo lectura con Chrome y datos sintéticos."""

import os
from playwright.sync_api import sync_playwright

url = os.getenv("STAGE", "https://wps.jairoserrano.dev/")
with sync_playwright() as web:
    browser = web.chromium.launch(channel="chrome")
    page = browser.new_page(
        http_credentials={
            "username": os.getenv("MATUYA_USER", ""),
            "password": os.getenv("MATUYA_PASS", ""),
        },
        viewport={"width": 1280, "height": 850},
    )
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: print(r.url, r.status) if r.status >= 400 else None)
    page.goto(url + "estudio.html")
    page.wait_for_selector(".stats", timeout=15000)
    print(page.inner_text("#notice"))
    assert page.locator("#person option").count() > 400
    page.click("[data-view=work]")
    print(page.inner_text(".stats"))
    assert len(page.locator("table").all()) >= 4
    page.click("[data-view=town]")
    page.select_option("#metric", "gini")
    page.wait_for_selector("svg circle", state="attached", timeout=5000)
    page.click("[data-view=review]")
    page.set_input_files(
        "#csv",
        {
            "name": "prueba.csv",
            "mimeType": "text/csv",
            "buffer": b"indicador,observado,n\ngini,0.3,25",
        },
    )
    page.wait_for_selector("#comparison td")
    print(page.inner_text("#comparison"))
    if page.is_enabled("#audit button"):
        with page.expect_download() as download:
            page.click("#audit button")
        assert download.value.suggested_filename.endswith(".json")
    page.click("[data-view=life]")
    with page.expect_download() as download:
        page.click("#download")
    assert download.value.suggested_filename.endswith(".json")
    page.select_option("#cut", index=1)
    page.wait_for_function(
        'document.querySelector("#notice").textContent.startsWith("Archivo")'
    )
    print(page.inner_text("#notice"))
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    browser.close()
