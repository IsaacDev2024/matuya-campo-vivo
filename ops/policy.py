"""Impacto emparejado del subsidio de cuidado, desde una instantánea clásica."""

import json, hashlib, sys, statistics, math
from pathlib import Path
from campo.live import World
from campo import dynamics


def snapshot(w):
    out = {}
    for h in w["homes"]:
        members = [a for a in w["farmers"] if a["home"] == h["id"]]
        out[h["id"]] = dict(
            balance=sum(a["cash"] for a in members),
            missing=(h["food"] or {}).get("missing", 0),
            care=h["provided"],
            stress=statistics.mean(a.get("stress", 0) for a in members),
            debt=h["debt"],
            rural=h["rural"],
            titles=sum(a["titles"] for a in members),
        )
    return out


def run(raw, seed, enabled, steps):
    path = Path("/tmp/policy.json")
    path.write_bytes(raw)
    obj = World(
        path, regional=True, expand=True, realism=True, seed=seed, autosave=False
    )
    try:
        w = obj.state
        dynamics.balance(w)
        dynamics.ages(w)
        w["lab"]["flags"].update(relations=True, demography=True)
        start = hashlib.sha256(json.dumps(w, sort_keys=True).encode()).hexdigest()
        w["care"]["allowance"] = enabled
        before = w["care"]["paid"]
        for _ in range(steps):
            obj.advance(checkpoint=False)
        return dict(
            start=start,
            spent=obj.state["care"]["paid"] - before,
            homes=snapshot(obj.state),
            tick=obj.state["tick"],
        )
    finally:
        obj.close()


def compare(a, b):
    if (
        a["start"] != b["start"]
        or a["tick"] != b["tick"]
        or a["homes"].keys() != b["homes"].keys()
    ):
        raise ValueError("Ramas incompatibles")
    stats = {}
    for scope in ("total", "centro", "rural", "sin títulos", "con títulos"):
        ids = [
            i
            for i, h in a["homes"].items()
            if scope
            in (
                "total",
                "rural" if h["rural"] else "centro",
                "con títulos" if h["titles"] else "sin títulos",
            )
        ]
        if not ids:
            continue
        group = stats[scope] = dict(n=len(ids))
        for k in ("balance", "missing", "care", "stress", "debt"):
            dif = sorted(b["homes"][i][k] - a["homes"][i][k] for i in ids)
            group[k] = dict(
                mean=statistics.mean(dif),
                median=statistics.median(dif),
                p90=dif[math.ceil(0.9 * len(ids)) - 1],
                negative=sum(x < -1e-7 for x in dif),
                positive=sum(x > 1e-7 for x in dif),
            )
    return stats


if __name__ == "__main__":
    raw = Path("/snapshot/world.json").read_bytes()
    if "lab" in json.loads(raw):
        raise ValueError("Necesita una partida clásica")
    steps = int(sys.argv[1])
    for seed in map(int, sys.argv[2:]):
        control = run(raw, seed, False, steps)
        treatment = run(raw, seed, True, steps)
        print(
            json.dumps(
                dict(
                    seed=seed,
                    steps=steps,
                    source=hashlib.sha256(raw).hexdigest(),
                    control=control,
                    treatment=treatment,
                    effects=compare(control, treatment),
                )
            ),
            flush=True,
        )
