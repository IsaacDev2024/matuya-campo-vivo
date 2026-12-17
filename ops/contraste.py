"""Experimentos pareados en un contenedor de pruebas. Solo lee /snapshot."""

import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from campo.live import World
from campo.history import History


def run(raw, seed, switch, enabled, minutes):
    with TemporaryDirectory() as temp:
        path = Path(temp) / "world.json"
        path.write_bytes(raw)
        world = World(path, regional=True, expand=True, realism=True)
        try:
            world.history = History(path.with_suffix(".sqlite"))
            lab = world.state["lab"]
            lab["seed"] = seed
            lab["flags"][switch] = enabled
            start = world.state["tick"]
            for _ in range(minutes):
                world.advance(False)
            w = world.state
            v = w["village"]
            return dict(
                snapshot=hashlib.sha256(raw).hexdigest(),
                version=os.getenv("VERSION", "desarrollo"),
                seed=seed,
                intervention=switch,
                enabled=enabled,
                start=start,
                end=w["tick"],
                configuration=w["lab"]["flags"],
                indicators=v["sample"],
                repairs=v["repairs"],
                salaryDue=sum(v["due"].values()) / 100,
                municipalBudget=w["society"]["state"]["budget"],
            )
        finally:
            world.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("switch", choices=["careers", "infrastructure", "psychology"])
    parser.add_argument("--minutes", type=int, default=1440)
    parser.add_argument("--seeds", type=int, nargs="+", default=[381, 382, 383])
    args = parser.parse_args()
    if args.minutes < 15:
        parser.error("Se requieren al menos 15 minutos")
    snapshot = Path("/snapshot/world.json").read_bytes()
    for seed in args.seeds:
        for enabled in (False, True):
            print(
                json.dumps(
                    run(snapshot, seed, args.switch, enabled, args.minutes),
                    ensure_ascii=False,
                ),
                flush=True,
            )
