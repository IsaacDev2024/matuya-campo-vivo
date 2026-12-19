"""Mide el coste de varias longitudes del historial de /live sin cambiar el reloj."""

import argparse
import gzip
import json
import statistics as stats
import sys
import time
from collections import defaultdict
from pathlib import Path

from flask import Flask
from playwright.sync_api import sync_playwright

import medir
from deploy import live_lab


def samples(folder, seed, minutes):
    if folder:
        for path in sorted(folder.glob("*.gz"), key=lambda f: int(f.stem)):
            yield path.read_bytes()
    else:
        yield from medir.snapshots(seed, minutes, 4).values()


def buffers(steps):
    # Aproximación de los contenedores Python exclusivos de la ventana.
    # Los identificadores y las coordenadas pueden compartirse con el mundo.
    return sys.getsizeof(steps) + sum(
        sys.getsizeof(pair) + sys.getsizeof(pair[1])
        + sum(map(sys.getsizeof, pair[1].values()))
        for pair in steps
    )


def report(source, sizes, stride, viewer, page=None):
    rows = defaultdict(list)
    history = {}
    app = Flask(__name__)
    payload = {}
    if page:
        page.route("**/*", lambda route: route.fulfill(
            content_type="text/html", body="<!doctype html>"
        ) if route.request.url == "http://127.0.0.1/" else route.fulfill(
            content_type="application/json", body=payload[route.request.url.split("/")[-1]],
            headers={"Cache-Control": "no-store"}
        ))
        page.goto("http://127.0.0.1/")
    for i, blob in enumerate(source):
        w = json.loads(gzip.decompress(blob))
        for tick, frame in w.get("steps", []):
            history[tick] = {uid: tuple(p) for uid, p in frame.items()}
        history = {t: p for t, p in history.items() if t > w["tick"] - max(sizes)}
        if i % stride or len(history) != max(sizes):
            continue
        frames = sorted(history.items())
        lab = w["lab"]
        # Rotar el orden para repartir calentamiento, recolección y caché.
        k = (i // stride) % len(sizes)
        order = sizes[k:] + sizes[:k]
        for length in order:
            w["steps"] = steps = frames[-(length or 8):]
            start = time.process_time_ns()
            w["lab"] = live_lab(lab, viewer and length != 0)
            raw = app.json.response(w).data
            gz = gzip.compress(raw, compresslevel=1)
            elapsed = (time.process_time_ns() - start) / 1e6
            payload[str(length)] = raw
            rows[length].append(dict(
                raw=len(raw), gzip=len(gz), buffers=buffers(steps), cpu_ms=elapsed
            ))
        if page:
            parsed = page.evaluate("""async order=>{
              const values={}
              for(const n of order){
                const text=await (await fetch('/'+n)).text()
                const times=[]
                for(let i=0;i<4;i++){
                  const t=performance.now()
                  const state=JSON.parse(text)
                  const dt=performance.now()-t
                  if(state.steps.length!==(n||8))throw Error('Longitud incorrecta')
                  if(i)times.push(dt)
                }
                values[n]=times.sort((a,b)=>a-b)[1]
              }
              return values
            }""", order)
            for n in sizes:
                rows[n][-1]["parse_ms"] = parsed[str(n)]
    if not rows:
        raise ValueError("Faltan muestras consecutivas para cubrir la ventana mayor")
    base = rows[min(sizes)]
    for length in sizes:
        sample = rows[length]
        print(json.dumps(dict(
            steps=length or 8, viewer=viewer and length != 0, n=len(sample),
            medians={k: round(stats.median(a[k] for a in sample), 3) for k in sample[0]},
            differences={k: round(stats.median(a[k] - b[k] for a, b in zip(sample, base)), 3)
                         for k in sample[0]},
        )), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--muestras", type=Path, help="Respuestas locales con nombre PASO.gz")
    parser.add_argument("--semilla", type=int, default=678)
    parser.add_argument("--minutos", type=int, default=480)
    parser.add_argument("--cada", type=int, default=4)
    parser.add_argument("--visor", action="store_true",
                        help="Comparar el envío habitual de 8 pasos con el del campo 3D")
    parser.add_argument("--chromium", action="store_true", help="Medir también JSON.parse")
    args = parser.parse_args()
    if args.cada < 1:
        parser.error("--cada debe ser positivo")
    data = samples(args.muestras, args.semilla, args.minutos)
    sizes = [8, 12, 16, 20, 24, 32]
    if args.visor:
        sizes.insert(0, 0)  # Ocho pasos en el formato completo de referencia.
    if args.chromium:
        with sync_playwright() as pw:
            browser = medir.chromium(pw, None)
            report(data, sizes, args.cada, args.visor, browser.new_page(service_workers="block"))
            browser.close()
    else:
        report(data, sizes, args.cada, args.visor)
