from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1050, "height": 720})
    page.on("pageerror", lambda e: print(e, flush=True))
    page.goto("http://127.0.0.1:8765")
    page.wait_for_selector("#seed:not(:empty)", timeout=12000)
    page.click("#play")
    page.screenshot(path="/tmp/refugio-view.png")
    page.click("#step")
    page.click("#view")
    page.click("#next")
    page.get_by_text("Semilla 6", exact=True).wait_for(timeout=12000)
    page.set_input_files("#file", "web/demo/7.json")
    page.get_by_text("Semilla 7", exact=True).wait_for()
    print(page.locator("body").inner_text())
    browser.close()
