"""Micropruebas con personas sintéticas. Ejecutar en Docker aislado."""

from campo.live import Bridge
from campo import circuito
from time import perf_counter
from statistics import median
import json


def run(n):
    people = {
        i: dict(uid=f"C{i}", id=i, age=40, home=i, absent=False, cash=20)
        for i in range(1, n + 1)
    }
    homes = [
        dict(id=i, members=[i], condition=80, deed=dict(owner=a["uid"]))
        for i, a in people.items()
    ]
    w = dict(
        day=0,
        lab=dict(
            seed=381,
            people={},
            socialBook={},
            flags=dict(
                maintenance=True, infrastructure=True, workshops=True, council=True
            ),
        ),
        society=dict(state=dict(enabled=True)),
        homes=homes,
    )
    times = []
    for day in range(11):
        w["day"] = day
        start = perf_counter()
        circuito.prepare(w, people)
        times.append(1000 * (perf_counter() - start))
    engine = Bridge()
    try:
        residents = [
            dict(uid=f"R{i}", age=65, energy=70, connection=50) for i in range(n)
        ]
        steps = []
        for tick in range(21):
            start = perf_counter()
            batch = engine.exchange(
                dict(
                    farmers=[],
                    plots=[dict(crop="empty")],
                    residents=residents,
                    tick=tick,
                    minute=700 + tick,
                )
            )
            steps.append((perf_counter() - start) * 1000)
            assert len(batch["registry"]) == n and all(
                r["action"] for r in batch["residents"]
            )
        print(
            json.dumps(
                dict(
                    agents=n,
                    prepareMs=round(median(times[1:]), 3),
                    domesticMs=round(median(steps[1:]), 3),
                    maxMs=round(max(steps[1:]), 3),
                )
            ),
            flush=True,
        )
    finally:
        engine.close()


if __name__ == "__main__":
    for size in (449, 1000, 2000):
        run(size)
