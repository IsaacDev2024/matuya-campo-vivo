"""Prueba sintética de carga sin visor, con más núcleos de población."""

import json
from pathlib import Path
from statistics import quantiles
from tempfile import TemporaryDirectory
from time import perf_counter
from campo import land, families, community, rural
from campo.live import World
from campo.history import History


def populate(w, n):
    base = w["farmers"][:]
    for i in range(50, n):
        src = base[i % 50]
        w["farmers"].append(
            dict(id=i + 1, x=src["x"], y=src["y"], goal=-1, community=src["community"])
        )
    w["serial"] = n
    for i in range(20, n * 2 // 5):
        src = w["homes"][i % 20]
        w["homes"].append(
            dict(
                id=i + 1,
                name=f"Familia {i + 1}",
                side=src["side"],
                x=src["x"],
                y=src["y"] + 25 * (i // 20),
                shared=0,
            )
        )
    for i, a in enumerate(w["farmers"][50:]):
        h = w["homes"][20 + (i // 2 * 2 // 5 * 2 + i % 2) % (len(w["homes"]) - 20)]
        a["home"] = h["id"]
        a["community"] = h["side"]
        a["x"], a["y"] = h["x"], h["y"]
    for i in range(45, round(0.9 * n)):
        z = w["plots"][i % 45].copy()
        z["y"] += 25 * (i // 45)
        if z["owner"]:
            z["owner"] += 50 * (i // 45)
        w["plots"].append(z)
    land.refresh(w)
    families.refresh(w)
    families.census(w)
    rural.setup(w)
    community.setup(w)
    if "shop" in w:
        from campo import trading

        trading.setup(w)


def run(n):
    with TemporaryDirectory() as tmp:
        world = World(Path(tmp) / "bench.json", regional=True, population=50)
        try:
            w = world.state
            populate(w, n)
            world.society.members(w)
            world.history = History(Path(tmp) / "history.sqlite")
            w["speed"] = 144
            world.advance()
            times = []
            start = perf_counter()
            for i in range(1439):
                at = perf_counter()
                world.advance()
                times.append(perf_counter() - at)
            elapsed = perf_counter() - start
            w = world.state
            peak = int(Path("/sys/fs/cgroup/memory.peak").read_text()) // 1048576
            print(
                dict(
                    agents=n,
                    homes=len(w["homes"]),
                    plots=len(w["plots"]),
                    links=len(w["society"]["links"]),
                    visitors=sum(a["visits"] > 0 for a in w["farmers"]),
                    seconds=round(elapsed, 2),
                    steps=round(1439 / elapsed, 1),
                    p95ms=round(quantiles(times, n=20)[18] * 1000, 1),
                    peakMiB=peak,
                    stateKiB=len(json.dumps(w)) // 1024,
                    historyError=world.history.error,
                ),
                flush=True,
            )
        finally:
            world.close()


if __name__ == "__main__":
    import sys

    run(int(sys.argv[1]))
