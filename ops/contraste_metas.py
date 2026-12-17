"""Repetir una tarde desde una copia anterior al aprendizaje, sin modificarla."""

import argparse
import gzip
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from campo import aprendizaje as learn
from campo.live import World


def replay(folder, treatment, truck=None):
    raw = (folder / "world.json").read_bytes()
    base = json.loads(raw)
    assert base["minute"] < 960 and not learn.state(base).get("persons")
    last = {}
    days = []
    with gzip.open(folder / "cierres.gz", "rt") as f:
        for line in f:
            old = json.loads(line)
            assert (
                old["minute"] == 1080
                and old["day"] < base["day"]
                and old["tick"] < base["tick"]
            )
            if days:
                assert old["day"] == days[-1] + 1
            days.append(old["day"])
            lab = old["lab"]
            lab["flags"]["ebdi"] = True
            lab["learningMode"] = treatment
            lab["socialBook"]["learning"] = last
            if treatment != "A":
                if not last:
                    del lab["socialBook"]["learning"]
                learn.close(old)
                last = learn.state(old)
    assert days[-1] == base["day"] - 1
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "world.json"
        path.write_bytes(raw)
        obj = World(path, regional=True, expand=True, realism=True)
        try:
            w = obj.state
            if truck is not None:
                w["shop"]["truck"] = truck
            w["lab"]["learningMode"] = treatment
            w["lab"]["flags"]["ebdi"] = True
            if last:
                w["lab"]["socialBook"]["learning"] = last
            initial = Counter(
                g["metric"]
                for p in last.get("persons", {}).values()
                for g in p["goals"].values()
            )
            print(
                json.dumps(
                    dict(
                        mode=treatment,
                        truck=w["shop"]["truck"],
                        seed=w["lab"]["seed"],
                        tick=w["tick"],
                        day=w["day"],
                        source=sha256(raw).hexdigest(),
                        days=days,
                        initial=initial,
                    )
                ),
                flush=True,
            )
            while obj.state["minute"] < 1170:
                obj.advance(False)
                w = obj.state
                if w["minute"] not in (1080, 1170):
                    continue
                book = w["lab"]["socialBook"]
                r = learn.state(w)
                plans = [
                    p["intention"]
                    for p in book["people"].values()
                    if p.get("intention", {}).get("day") == w["day"]
                ]
                outcome = Counter()
                for p in r.get("persons", {}).values():
                    for e in p["episodes"]:
                        if e["day"] == w["day"]:
                            outcome[e["event"]] += 1
                            if e.get("success") and e["event"] == "evaluada":
                                outcome["logros_" + e["metric"]] += 1
                projects = list(book.get("housing", {}).get("plans", {}).values())
                result = dict(
                    housing=dict(
                        households=len(projects),
                        accepted=sum(p["accepted"] for p in projects),
                        offered=sum(bool(p["invite"]) for p in projects),
                        paid=sum(p["paid"] for p in projects),
                        shared=sum(len(p["contributors"]) > 1 for p in projects),
                        complete=sum(p["stage"] == "Cumplida" for p in projects),
                        **{
                            k: sum(p[k] for p in projects)
                            for k in ("blocks", "units", "wages", "materials", "fund")
                        },
                    ),
                    mode=treatment,
                    tick=w["tick"],
                    minute=w["minute"],
                    choices=len(plans),
                    repairBlocks=sum(i.get("repairs", 0) for i in plans),
                    partialRepairs=sum(
                        bool(i.get("repairs")) and not i.get("done") for i in plans
                    ),
                    aligned=sum(
                        bool(learn.selected(i).get("alignment")) for i in plans
                    ),
                    done=sum(bool(i.get("done")) for i in plans),
                    selected=Counter(
                        learn.selected(i).get("metric", "base") for i in plans
                    ),
                    outcomes=outcome,
                    homesShort=sum(h["food"]["missing"] > 1e-6 for h in w["homes"]),
                    deficitKg=sum(h["food"]["missing"] for h in w["homes"]),
                    cashUM=sum(a["cash"] for a in w["farmers"]),
                    condition=sum(h["condition"] for h in w["homes"]) / len(w["homes"]),
                    energy=sum(a["energy"] for a in w["farmers"]) / len(w["farmers"]),
                    stress=sum(a["stress"] for a in w["farmers"]) / len(w["farmers"]),
                    choicesHash=sha256(
                        json.dumps(
                            sorted(
                                (i["uid"], i["selected"], i["minutes"]) for i in plans
                            )
                        ).encode()
                    ).hexdigest(),
                )
                print(json.dumps(result, ensure_ascii=False), flush=True)
        finally:
            obj.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("A", "B", "C"))
    ap.add_argument("--truck", type=int, choices=[0, 25, 100, 250])
    args = ap.parse_args()
    replay(Path("/snapshot"), args.mode, args.truck)
