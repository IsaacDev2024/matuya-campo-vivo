"""Pedidos de mantenimiento, decisión BESA y aprendizaje tras la entrega."""

import json
from pathlib import Path
from collections import Counter
from . import inmuebles, gobierno, ferreteria
from .evidence import profile, event
from .incertidumbre import knob

ECV = json.loads(Path(__file__).with_name("ecv.json").read_text())
PRICE = 6
ACTION = "Reparando vivienda"


def active(w):
    f = w["lab"]["flags"]
    return all(f.get(k) for k in ("maintenance", "workshops", "infrastructure"))


def book(w):
    return w["lab"]["socialBook"].setdefault(
        "maintenance", dict(log=[], plans={}, days=[])
    )


def note(w, a, kind, **extra):
    b = book(w)
    row = dict(day=w["day"], minute=w["minute"], uid=a["uid"], kind=kind, **extra)
    b["log"] = [row, *b["log"][:119]]
    event(
        w,
        "mantenimiento",
        kind,
        a["id"],
        extra.get("home", a["home"]),
        amount=extra.get("paid", 0),
    )


def ballot(w, people, b):
    d = w["day"]
    if not w["lab"]["flags"]["council"]:
        b.pop("vote", None)
        return
    if b.get("vote", {}).get("until", 0) > d:
        return
    votes = []
    for a in people.values():
        if a["age"] >= 18 and not a["absent"]:
            p = profile(w, a)
            h = w["homes"][a["home"] - 1]
            votes.append(
                p["solidarity"] + 0.25 * (h["condition"] < 85) + 0.1 * (a["cash"] < 15)
                > 0.65
            )
    b["vote"] = dict(
        yes=sum(votes),
        total=len(votes),
        until=d + 14,
        passed=sum(votes) * 2 > len(votes),
    )


def prepare(w, people):
    if not active(w):
        return
    d = w["day"]
    b = book(w)
    if b.get("prepared") == d:
        return
    b["prepared"] = d
    alive = {a["uid"] for a in people.values()}
    b["plans"] = {uid: p for uid, p in b["plans"].items() if uid in alive}
    ballot(w, people, b)
    b["days"] = [
        dict(
            day=d,
            requests=0,
            assigned=0,
            partial=0,
            done=0,
            payroll=0,
            aid=0,
            sales=0,
            unmet=0,
        ),
        *b["days"][:29],
    ]
    b["queue"] = []
    for h in w["homes"]:
        if h.get("unfinished") or h.get("buildPlan") or h.get("condition", 100) > 94:
            continue
        owner = h.get("deed", {}).get("owner")
        a = next(
            (
                people[i]
                for i in h["members"]
                if i in people and people[i]["uid"] == owner
            ),
            None,
        )
        if not a or a["age"] < 18 or a["absent"]:
            continue
        p = profile(w, a)
        memory = b["plans"].get(owner, {})
        aid = (
            2
            if b.get("vote", {}).get("passed")
            and h["condition"] < 85
            and w["society"]["state"]["enabled"]
            else 0
        )
        a["repairBid"] = dict(
            damage=round(100 - h["condition"], 2),
            aid=aid,
            trust=p["trust"],
            wait=memory.get("wait", 0),
            example=w["lab"]["flags"]["socialLife"] and p.get("repairExample", -1) >= d,
        )


def decide(w):
    b = book(w)
    if b.get("prepared") != w["day"]:
        return
    for a in w["farmers"]:
        bid = a.pop("repairBid", None)
        if not bid:
            continue
        uid = a["uid"]
        plan = dict(
            **bid, day=w["day"], cash=round(a["cash"], 2), home=a["home"], uid=uid
        )
        b["plans"][uid] = plan
        if bid.get("choice") == "Contratar":
            b["queue"].append(a["id"])
            b["days"][0]["requests"] += 1
        else:
            plan["wait"] = min(30, plan["wait"] + 1)


def match(w, people):
    if not active(w):
        return
    b = book(w)
    if b.get("prepared") != w["day"]:
        return
    plans = b["plans"]
    queue = sorted(
        (people[i] for i in b.pop("queue", []) if i in people),
        key=lambda a: (-plans[a["uid"]]["score"], a["id"]),
    )
    row = b["days"][0]
    l = w["lab"]
    for s in l["shifts"]:
        shop = l["shops"][str(s["owner"])]
        owner = people[s["owner"]]
        if shop.get("tool", 100) < 20:
            if owner["cash"] < 10:
                continue
            if ferreteria.enabled(w):
                # Sin magia: la herramienta nueva se compra en la ferretería.
                if not ferreteria.buy(w, "herramientas", 1, [owner], "Taller", owner["home"]):
                    continue
            else:
                owner["cash"] -= 4
                w["society"]["groups"][w["homes"][owner["home"] - 1]["side"]]["cash"] += 4
            shop["tool"] = 100
            note(w, owner, "Reposición de herramienta", paid=4)
        if not queue:
            break
        worker = people[s["worker"]]
        a = next(
            (x for x in queue if x["home"] not in (worker["home"], owner["home"])), None
        )
        if not a:
            continue
        queue.remove(a)
        p = plans[a["uid"]]
        p.update(result="En curso", worker=worker["uid"], firm=owner["uid"])
        s.update(client=a["id"], site=a["home"], aid=p["aid"])
        row["assigned"] += 1
    for a in queue:
        p = plans[a["uid"]]
        p.update(result="Sin cupo", wait=min(30, p["wait"] + 1))
        row["unmet"] += 1


def finish(w, s, people):
    a = people.get(s["client"])
    if not a:
        return
    b = book(w)
    row = b["days"][0]
    plan = b["plans"][a["uid"]]
    if plan.get("result") != "En curso":
        return
    worker, owner = people[s["worker"]], people[s["owner"]]
    h = w["homes"][s["site"] - 1]
    gov = w["society"]["state"]
    fraction = min(1, s["minutes"] / 90)
    price = round(PRICE * fraction, 2)
    aid = round(s["aid"] * fraction, 2)
    if not gov["enabled"] or gov["budget"] < aid or not gobierno.can(w, "obras", aid):
        aid = 0
    if (
        s["minutes"] <= 0
        or a["cash"] < 5 + price - aid
        or h.get("deed", {}).get("owner") != a["uid"]
        or h["condition"] >= 100
    ):
        plan.update(result="Reprogramar", wait=min(30, plan["wait"] + 1))
        row["unmet"] += 1
        note(w, a, "Pedido pendiente", home=h["id"])
        return
    wage = round(s["wage"] * fraction, 2)
    a["cash"] -= round(price - aid, 2)
    gov["budget"] -= aid
    gobierno.charge(w, "obras", aid)
    for person, x in ((worker, wage), (owner, round(price - wage, 2))):
        person["cash"] += x
        person["earnings"] += x
    firm = w["lab"]["shops"][str(owner["id"])]
    firm["lastSale"] = w["day"]
    firm["sales"] += price
    gobierno.gross(w, f"S{owner['id']}", price)
    firm["wages"] += wage
    firm["tool"] = max(0, firm.get("tool", 100) - 8 * fraction * knob(w, "wear") / 0.3)
    before = h["condition"]
    inmuebles.improve(h, ferreteria.repair(w, h, 8 * fraction, "Reparación del taller", [owner]))
    row.update(
        done=row["done"] + int(fraction == 1),
        partial=row["partial"] + int(fraction < 1),
        payroll=round(row["payroll"] + wage, 2),
        aid=round(row["aid"] + aid, 2),
        sales=round(row["sales"] + price, 2),
    )
    plan.update(
        result="Entregada" if fraction == 1 else "Parcial",
        minutes=s["minutes"],
        wait=0 if fraction == 1 else min(30, plan["wait"] + 1),
        paid=round(price - aid, 2),
        subsidy=aid,
        before=before,
        after=h["condition"],
    )
    p = profile(w, worker)
    p["skill"] = min(1, p["skill"] + 0.012 * fraction)
    client = profile(w, a)
    client["trust"] = min(1, client["trust"] + 0.01 * fraction)
    if w["lab"]["flags"]["socialLife"]:
        for i in client["contacts"][:4]:
            if i in people:
                profile(w, people[i]).update(
                    repairExample=w["day"] + 7, repairSource=a["uid"]
                )
        if w["lab"]["flags"]["culture"]:
            for i in w["homes"][worker["home"] - 1]["members"]:
                if i in people and worker["age"] - people[i]["age"] >= 16:
                    q = profile(w, people[i])
                    if q["skill"] < p["skill"]:
                        q["skill"] += 0.05 * (p["skill"] - q["skill"])
                        note(w, people[i], "Aprendizaje familiar", worker=worker["uid"])
    note(
        w,
        a,
        "Reparación entregada" if fraction == 1 else "Reparación parcial",
        worker=worker["uid"],
        firm=owner["uid"],
        paid=round(price - aid, 2),
        wage=wage,
        aid=aid,
        home=h["id"],
    )


def report(w, uid, roster):
    b = w["lab"]["socialBook"].get("maintenance", {})
    bands = Counter()
    poor = Counter()
    damaged = {h["id"] for h in w["homes"] if h.get("condition", 100) < 85}
    for r in roster:
        if r["age"] < 18:
            continue
        k = sum(r["age"] >= n for n in (30, 45, 60))
        bands[k] += 1
        poor[k] += r["home"] in damaged
    weighted = (
        sum(poor[k] / bands[k] * weight for k, weight in enumerate(ECV["weights"]))
        if len(bands) == 4
        else None
    )
    return dict(
        active=active(w),
        limit=b.get("limit", 8),
        vote=b.get("vote"),
        days=b.get("days", []),
        log=b.get("log", []),
        plan=b.get("plans", {}).get(uid),
        bands=[
            dict(age=label, n=bands[k], weight=weight, affected=poor[k])
            for k, (label, weight) in enumerate(zip(ECV["bands"], ECV["weights"]))
        ],
        weighted=weighted,
        tools=[
            dict(id=i, tool=s.get("tool", 100))
            for i, s in w["lab"].get("shops", {}).items()
        ],
        away=sum(a.get("absent", False) for a in w["farmers"]),
        remittances=w["lab"].get("remittances", 0),
    )
