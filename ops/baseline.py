"""Resumen diario sobre copia en contenedor aislado, sin escribir en el volumen."""

import json, time, hashlib, sys
from pathlib import Path
from campo.live import World

p = Path("/tmp/world.json")
data = Path("/snapshot/world.json").read_bytes()
p.write_bytes(data)
w = World(p, regional=True, expand=True, autosave=False)


def stats(xs):
    v = sorted(xs)
    return [round(v[int((len(v) - 1) * q)], 3) for q in (0.1, 0.5, 0.9)]


print(
    json.dumps(
        dict(
            sha256=hashlib.sha256(data).hexdigest(),
            tick=w.state["tick"],
            speed=w.state["speed"],
            weather=w.state["weather"],
        )
    ),
    flush=True,
)
try:
    for day in range(int(sys.argv[1])):
        start = time.monotonic()
        visits = {f["id"]: f["visits"] for f in w.state["farmers"]}
        harvest = w.state["yieldKg"]
        wage = w.state["land"]["wages"]
        checks = w.state["inspections"]
        water = 0
        for _ in range(1440):
            w.advance(checkpoint=False)
            s = w.state
            if s["minute"] == 1439:
                care = stats(f["careToday"] for f in s["farmers"])
                water = s["rural"]["used"]
        print(
            json.dumps(
                dict(
                    day=s["day"],
                    tick=s["tick"],
                    seconds=round(time.monotonic() - start, 2),
                    care=care,
                    visits=stats(f["visits"] - visits[f["id"]] for f in s["farmers"]),
                    harvest=s["yieldKg"] - harvest,
                    wages=s["land"]["wages"] - wage,
                    alerts=s["inspections"] - checks,
                    water=water,
                    missing=stats(
                        (h["food"] or {}).get("missing", 0) for h in s["homes"]
                    ),
                    cpu=float(Path("/sys/fs/cgroup/cpu.stat").read_text().split()[1])
                    / 1e6,
                    peakMiB=int(Path("/sys/fs/cgroup/memory.peak").read_text())
                    / 1048576,
                )
            ),
            flush=True,
        )
finally:
    w.close()
