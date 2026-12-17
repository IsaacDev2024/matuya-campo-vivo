"""Experimentos de hogar, comercio, agua y cohortes en una copia de solo lectura."""

import hashlib, json, sys, time
from pathlib import Path
from campo.live import World
from campo import lab, perception

variants = {
    "referencia": {},
    "directo": dict(roads=False),
    "sin_relevo": dict(households=False),
    "crisis": dict(crisis=True, closure=True),
    "credito": dict(crisis=True, closure=True, credit=True),
    "original": dict(drought=True, policy="current"),
    "turnos": dict(drought=True, policy="turns"),
    "urgencia": dict(drought=True, policy="emergency"),
    "cohortes": dict(migration=True),
}


def households(w):
    people = {a["id"]: a for a in w["farmers"]}
    for h in w["homes"]:
        group = [people[i] for i in h["members"]]
        profiles = [w["lab"]["people"][str(i)] for i in h["members"]]
        yield dict(
            home=h["id"],
            rural=h["rural"],
            titles=sum(a["titles"] for a in group),
            cash=sum(a["cash"] for a in group),
            income=sum(a["earnings"] for a in group),
            water=h["waterOK"],
            missing=(h["food"] or {}).get("missing"),
            pending=(h.get("yesterday") or {}).get("missing"),
            debt=h["debt"],
            late=h["overdue"],
            receivable=h["receivable"],
            travel=sum(p["travel"] for p in profiles),
            unpaid=[p["hours"] for p in profiles],
            relief=h["relief"],
        )


def run(name, seed, days):
    raw = Path("/snapshot/world.json").read_bytes()
    p = Path("/tmp/scenario.json")
    p.write_bytes(raw)
    obj = World(p, regional=True, expand=True, realism=True, seed=seed, autosave=False)
    try:
        w = obj.state
        if w["lab"]["started"] != w["tick"] or w["lab"]["seed"] != seed:
            raise ValueError("Usar una instantánea clásica")
        for k, v in variants[name].items():
            lab.configure(w, dict(key=k, value=v))
        if name in ("original", "turnos", "urgencia"):
            lab.configure(w, dict(key="proposal"))
        if name in ("referencia", "directo", "sin_relevo"):
            locations = set()
            people = {a["id"]: a for a in w["farmers"]}
            for i, z in enumerate(w["plots"]):
                a = people.get(z["owner"])
                if not a or z["alert"] or z["crop"] == "empty":
                    continue
                area = w["homes"][a["home"] - 1]["rural"]
                if area in locations:
                    continue
                locations.add(area)
                z.update(alert=True, pest=True)
                perception.register(w, i, "ensayo")
        print(
            json.dumps(
                dict(
                    scenario=name,
                    seed=seed,
                    sha256=hashlib.sha256(raw).hexdigest(),
                    initial=w["tick"],
                    flags=w["lab"]["flags"],
                    policy=w["lab"]["policy"],
                    homes=list(households(w)),
                )
            ),
            flush=True,
        )
        for n in range(days):
            start = time.monotonic()
            for _ in range(1440):
                obj.advance(checkpoint=False)
            w = obj.state
            l = w["lab"]
            print(
                json.dumps(
                    dict(
                        scenario=name,
                        seed=seed,
                        day=n + 1,
                        seconds=time.monotonic() - start,
                        homes=list(households(w)),
                        segments=l["segments"],
                        board=l["board"],
                        counts=l["counts"],
                        market=l["economics"],
                        issued=w["land"]["issued"],
                        transport=sum(c["fees"] for c in w["rural"]["channels"]),
                        generations=l["generations"],
                        remittances=l["remittances"],
                        cases=[c for c in l["closed"] if c["source"] == "ensayo"],
                    )
                ),
                flush=True,
            )
    finally:
        obj.close()


if __name__ == "__main__":
    for s in sys.argv[3:]:
        for v in sys.argv[1].split(","):
            run(v, int(s), int(sys.argv[2]))
