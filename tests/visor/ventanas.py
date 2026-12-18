"""Compara los mismos recorridos acelerados con distintas ventanas en Chromium."""

import argparse
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from medir import chromium, snapshots
from recorrer import run


def compare(browser, data, gaps, speed=24):
    first, last = min(data), max(data)
    ticks = [first]
    intervals = []
    while True:
        delta = gaps[len(intervals) % len(gaps)]
        intervals.append(round(1000 * delta / speed))
        if ticks[-1] + delta > last:
            break
        ticks.append(ticks[-1] + delta)
    packets = [json.loads(gzip.decompress(data[t])) for t in ticks]
    assert len(packets) > 1 and all(w["speed"] == 24 for w in packets)
    # A 48 se duplican las entregas por segundo en el visor de prueba.
    # No cambia el motor ni el orden de ninguna posición en la grabación.
    for length in ((32,) if speed == 48 else (8, 24, 32)):
        messages = {}
        skipped = 0
        for i, w in enumerate(packets):
            frames = w["steps"][-length:]
            if i and (not frames or frames[0][0] > ticks[i - 1] + 1):
                skipped += 1
            message = dict(w, steps=frames, speed=speed)
            if frames and message.get("mounts"):
                start = frames[0][0]
                events = [e for e in message["mounts"] if e[0] >= start]
                if not events or events[0][0] != start:
                    prior = [e for e in message["mounts"] if e[0] < start]
                    if prior:
                        events.insert(0, [start, prior[-1][1], []])
                message["mounts"] = events
            body = json.dumps(message, separators=(",", ":")).encode()
            messages[w["tick"]] = gzip.compress(body, compresslevel=1)
        result = run(browser, messages, 0, intervals)
        result.update(velocidad=speed, ventana=length, pasos=gaps, intervalos=len(ticks) - 1, incompletos=skipped)
        print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--muestras", type=Path, help="Respuestas del visor cada 4 minutos a velocidad 24")
    parser.add_argument("--rapido", action="store_true", help="Añade dos ensayos a 48 minutos por segundo")
    args = parser.parse_args()
    if args.muestras:
        data = {int(p.stem): p.read_bytes() for p in args.muestras.glob("*.gz")}
    else:
        data = snapshots(678, 1440, 4, speed=24, viewer=True)
    with sync_playwright() as pw:
        browser = chromium(pw, None)
        compare(browser, data, [12, 16, 20])
        compare(browser, data, [16, 20, 24, 28, 32])
        if args.rapido:
            compare(browser, data, [20, 24, 28], 48)
            compare(browser, data, [24, 28, 32], 48)
        browser.close()
