"""Comparación por mundos independientes. Usar solo una copia de investigación."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from campo.live import World
from campo.aprendizaje import MODES, state


def trial(raw, mode, seed, days):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "trial.json"
        path.write_bytes(raw)
        world = World(path, regional=True, expand=True, realism=True)
        try:
            w = world.state
            l = w["lab"]
            l["seed"] = seed
            l["flags"]["ebdi"] = True
            l["learningMode"] = mode
            if state(w).get("persons"):
                raise ValueError(
                    "Utiliza una copia previa al aprendizaje para evitar contaminación entre grupos"
                )
            for _ in range(days * 1440):
                world.advance(checkpoint=False)
                w = world.state
                if w["minute"] != 1080:
                    continue
                summary = w["lab"]["socialBook"]["goalDays"][-1]
                missing = [(h.get("food") or {}).get("missing", 0) for h in w["homes"]]
                yield dict(
                    seed=seed,
                    mode=mode,
                    tick=w["tick"],
                    day=w["day"],
                    workers=len(w["farmers"]),
                    choices=summary,
                    learning=state(w).get("days", [{}])[0],
                    shortage=sum(missing),
                    homesShort=sum(v > 1e-6 for v in missing),
                    workerCash=sum(a["cash"] for a in w["farmers"]),
                    care=w["care"].get("unmet"),
                    school=w.get("municipal", {}).get("uncovered"),
                    timingLast120=world.performance(),
                )
        finally:
            world.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=Path("/snapshot/world.json"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[381])
    ap.add_argument("--modes", nargs="+", choices=list(MODES), default=["A", "B", "C"])
    ap.add_argument("--days", type=int, default=4)
    args = ap.parse_args()
    if args.days < 1:
        ap.error("Se requiere al menos un día")
    data = args.source.read_bytes()
    for seed in args.seeds:
        for mode in args.modes:
            for row in trial(data, mode, seed, args.days):
                print(json.dumps(row, ensure_ascii=False), flush=True)
