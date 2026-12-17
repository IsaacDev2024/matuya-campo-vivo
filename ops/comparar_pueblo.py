"""Corrida pareada en copias independientes. No modifica la instantánea."""

import argparse
import json
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from campo import humans, pueblo
from campo.live import World


def run(source, arm, steps):
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world.json"
        p.write_bytes(source.read_bytes())
        sim = World(p, regional=True, expand=True, realism=True)
        try:
            w = sim.state
            w["lab"]["flags"].update(
                {k: arm == "B" or k == "observatorio" for k in pueblo.SWITCHES}
            )
            effects = 0
            for i in range(steps):
                sim.advance(False)
                w = sim.state
                effects += sum(bool(a.get("effect")) for a in w["farmers"])
                if w["minute"] % 60 and i + 1 < steps:
                    continue
                b = pueblo.book(w)
                if not b:
                    continue
                by = humans.registry(w)
                assert len(by) == len(w["farmers"]) + sum(
                    len(h["relatives"]) for h in w["homes"]
                )
                assert b["fund"] >= 0 and min(w["shop"]["stock"].values()) >= -1e-6
                s = pueblo.snapshot(w, b, by)
                s.update(
                    arm=arm,
                    seed=w["lab"]["seed"],
                    tick=w["tick"],
                    effects=effects,
                    votes=sum(b.get("votes", {}).values()),
                    visits=b["visits"],
                    sales=sum(v["sales"] for v in b["venues"].values()),
                    energy=round(fmean(a["energy"] for a in w["farmers"]), 3),
                )
                print(json.dumps(s, allow_nan=False), flush=True)
        finally:
            sim.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("arm", choices=["A", "B"])
    parser.add_argument("steps", type=int)
    args = parser.parse_args()
    run(args.source, args.arm, args.steps)
