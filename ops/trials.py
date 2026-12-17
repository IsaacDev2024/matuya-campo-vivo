"""Contraste A/B/C sobre una instantánea inmutable. Imprime una fila JSON por día."""

import os, sys, json, hashlib, time, statistics, math
from pathlib import Path
from campo.live import World
from campo.evidence import stream
from campo.perception import register


def run(mode, seed, days):
    period = int(os.environ.get("MATUYA_STEPS", "1440"))
    if period not in range(1, 1441) or (period != 1440 and days != 1):
        raise ValueError("El piloto corto requiere una sola ventana")
    raw = Path("/snapshot/world.json").read_bytes()
    p = Path("/tmp/test.json")
    p.write_bytes(raw)
    world = World(
        p, regional=True, expand=True, autosave=False, realism=True, seed=seed
    )
    l = world.state["lab"]
    l["mode"] = mode
    l["seed"] = seed
    for k in l["flags"]:
        l["flags"][k] = False
    l["policy"] = "current"
    print(
        json.dumps(
            dict(
                mode=mode,
                seed=seed,
                sha256=hashlib.sha256(raw).hexdigest(),
                minutes=period,
                initial=world.state["tick"],
                flags=l["flags"],
            )
        ),
        flush=True,
    )
    try:
        for n in range(days):
            start = time.monotonic()
            incidents = []
            skipped = []
            for step in range(period):
                w = world.state
                if step in (0, 360, 720, 1080):
                    # Mismo calendario, ubicaciones y tipo de señal en las tres ramas.
                    plots = stream(w, "calendar", n, step).sample(
                        range(len(w["plots"])), 3
                    )
                    for j, i in enumerate(plots):
                        z = w["plots"][i]
                        if z["alert"] or z["crop"] == "empty" or z["pest"]:
                            skipped.append([w["tick"], i])
                            continue
                        z["alert"] = True
                        if j != 0:
                            z["pest"] = True
                        register(w, i, "ensayo", j == 0)
                        c = l["cases"][str(i)]
                        owner = next(
                            (a for a in w["farmers"] if a["id"] == z["owner"]), None
                        )
                        home = w["homes"][owner["home"] - 1] if owner else None
                        incidents.append(
                            dict(
                                id=c["id"],
                                start=c["start"],
                                i=i,
                                group=z["community"],
                                home=home["id"] if home else 0,
                                area=("rural" if home["rural"] else "centro")
                                if home
                                else "comunal",
                                owner=z["owner"],
                                false=j == 0,
                            )
                        )
                world.advance(checkpoint=False)
                l = world.state["lab"]
            w = world.state
            done = [
                r
                for r in l["closed"]
                if r["end"] > w["tick"] - period and r["source"] == "ensayo"
            ]
            delays = sorted(
                r["end"] - r["start"] for r in done if r["outcome"] == "verificada"
            )
            print(
                json.dumps(
                    dict(
                        mode=mode,
                        seed=seed,
                        day=n + 1,
                        seconds=round(time.monotonic() - start, 2),
                        incidents=incidents,
                        skipped=skipped,
                        pending=[
                            {
                                k: r[k]
                                for k in (
                                    "id",
                                    "start",
                                    "first",
                                    "plot",
                                    "duplicates",
                                    "visits",
                                )
                            }
                            for r in l["cases"].values()
                            if r["source"] == "ensayo"
                        ],
                        closed=done,
                        open=len(l["cases"]),
                        messages=l["counts"].get("aviso", 0),
                        checks=w["inspections"],
                        yieldKg=w["yieldKg"],
                        median=statistics.median(delays) if delays else None,
                        p90=delays[math.ceil(0.9 * len(delays)) - 1]
                        if delays
                        else None,
                    )
                ),
                flush=True,
            )
    finally:
        world.close()


if __name__ == "__main__":
    for seed in sys.argv[3:]:
        for mode in sys.argv[1]:
            run(mode, int(seed), int(sys.argv[2]))
