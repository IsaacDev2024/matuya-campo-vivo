"""Compara los paneles del campo con y sin el resumen de /live."""

import argparse
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from medir import chromium, prepare, snapshots
from deploy import live_lab


READ = """element=>[
  element.textContent,
  Array.from(element.querySelectorAll('input,select,textarea,a'),e=>
    [e.id,e.value,e.checked,e.disabled,e.getAttribute('href')])
]"""


def panels(browser, snapshot):
    blob = gzip.compress(json.dumps(snapshot).encode(), compresslevel=1)
    probe = """
    clearTimeout(timer)
    window.testClock = values => {
      state = {...state, ...values}
      show()
      return $('status').textContent
    }
    """
    page, errors = prepare(browser, {snapshot["tick"]: blob}, probe)
    values = {}
    try:
        page.wait_for_selector("#labOpen")
        for name in ("farm", "social", "rural", "life"):
            page.click("#" + name + "Tab")
            panel = page.locator("#" + name + "Panel")
            panel.wait_for(state="visible")
            values[name] = panel.evaluate(READ)
        page.click("#labOpen")
        lab = page.locator("#labPanel")
        lab.wait_for(state="visible")
        who = page.locator("#who")
        ids = who.locator("option").evaluate_all("options=>options.map(o=>o.value)")
        assert ids
        for layer in ("news", "contacts", "health", "land", "care", "cash", "water", "mood"):
            page.select_option("#layer", layer)
            page.wait_for_timeout(100)
            values[layer] = lab.evaluate(READ)
        page.select_option("#labLens", "one")
        page.select_option("#layer", "contacts")
        for uid in (ids[0], ids[len(ids) // 2], ids[-1]):
            who.select_option(uid)
            page.wait_for_timeout(100)
            values["persona-" + uid] = lab.evaluate(READ)
        page.click("#labExit")
        assert page.evaluate("testClock({error:'Reloj detenido',jumpTo:720})") == "⚠ Reloj detenido"
        assert page.evaluate("testClock({error:null,jumpTo:null,paused:true})") == "Ⅱ En pausa"
        assert page.evaluate("testClock({paused:false})") == "● En vivo · BESA"
        assert not errors, errors
    finally:
        page.close()
    return values


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--muestra", type=Path, help="Respuesta local completa de /live en gzip")
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    raw = args.muestra.read_bytes() if args.muestra else snapshots(678, 80, 80)[80]
    full = json.loads(gzip.decompress(raw))
    slim = dict(full, lab=live_lab(full["lab"], viewer=True))
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else chromium(pw, None)
        reference = panels(browser, full)
        current = panels(browser, slim)
        browser.close()
    assert current.keys() == reference.keys()
    for name in current:
        assert current[name] == reference[name], name
    print(len(current), "comprobaciones idénticas con", len(full["farmers"]), "campesinos")
