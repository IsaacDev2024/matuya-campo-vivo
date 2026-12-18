"""Mercado residencial. Una escritura por inmueble, montos internos en centavos."""

from collections import Counter
from math import hypot, floor, ceil
from . import inmuebles, gobierno
from .evidence import event

PUBLIC = "Municipio"
ACTION = "Autoconstrucción"
TERM = 90
RESERVE = 500


def enabled(w):
    flags = w["lab"]["flags"]
    return flags.get("housingMarket", False) and flags.get("infrastructure")


def inventory(w):
    return [*w["homes"], *w.get("village", {}).get("vacant", [])]


def price(h):
    # Prima por cercanía a plaza, escuela y centro de salud, y servicios efectivos.
    x, y = h["x"], h["y"]
    near = (
        sum(
            max(0, 1 - hypot(x - a, y - b) / 40) for a, b in ((0, 0), (17, 8), (-16, 8))
        )
        / 3
    )
    services = sum(bool(h.get(k)) for k in ("waterOK", "powerOK"))
    level = h.get("level", 2)
    return max(
        100,
        round(
            100
            * (12 + 25 * (level - 1))
            * (0.85 + 0.25 * near + 0.05 * services)
            * h.get("condition", 100)
            / 100
        ),
    )


def register(w):
    people = {a["id"]: a for a in w["farmers"]}
    for h in inventory(w):
        if "deed" in h:
            continue
        owner = PUBLIC
        if "id" in h and not h.get("newUnit"):
            local = [people[i] for i in h["members"] if i in people]
            if local:
                owner = min(local, key=lambda a: a["id"])["uid"]
        h["deed"] = dict(owner=owner, since=w["day"], basis=price(h))


def entry(w, h, kind, uid, amount=0, other=None):
    s = w["lab"]["socialBook"].setdefault("realty", dict(counts={}, events=[]))
    s["counts"][kind] = s["counts"].get(kind, 0) + 1
    row = dict(
        day=w["day"],
        tick=w["tick"],
        kind=kind,
        uid=uid,
        other=other,
        amount=amount,
        home=h.get("id"),
        lot=h.get("lot"),
    )
    s["events"] = [row, *s["events"][:199]]
    event(
        w,
        "inmueble",
        f"{kind} · {uid} · {amount / 100:.2f} UM",
        home=h.get("id", 0),
        amount=amount / 100,
    )


def inherit(w, old, new):
    for h in inventory(w):
        d = h.get("deed", {})
        if d.get("owner") == old:
            d.update(owner=new, since=w["day"])
            entry(w, h, "Herencia", new, other=old)


def free(a):
    return max(0, floor(a["cash"] * 100 + 1e-7) - RESERVE)


def credit(w, people, uid, cents):
    if uid == PUBLIC:
        w["society"]["state"]["budget"] += cents / 100
    else:
        people[uid]["cash"] += cents / 100


def sell(w, h, a, people, finance=False):
    d = h["deed"]
    old = d["owner"]
    if (
        old == a["uid"]
        or d.get("loan")
        or d.get("rentDue")
        or (old != PUBLIC and old not in people)
    ):
        return False
    cost = price(h)
    down = ceil(cost * 0.25) if finance else cost
    principal = cost - down
    gov = w["society"]["state"]
    if free(a) < down:
        return False
    if principal and (
        not w["lab"]["flags"].get("mortgages")
        or not gov["enabled"]
        or gov["budget"] < principal / 100
        or not gobierno.can(w, "obras", principal / 100)
        or any(
            x.get("deed", {}).get("loan") and x["deed"]["owner"] == a["uid"]
            for x in inventory(w)
        )
    ):
        return False
    a["cash"] -= down / 100
    gov["budget"] -= principal / 100
    gobierno.charge(w, "obras", principal / 100)
    credit(w, people, old, cost)
    h["deed"] = dict(owner=a["uid"], since=w["day"], basis=cost)
    if principal:
        h["deed"]["loan"] = dict(
            principal=principal,
            installment=ceil(principal / TERM),
            due=0,
            interest=0,
            next=w["day"] + 1,
        )
    entry(w, h, "Hipoteca" if principal else "Compraventa", a["uid"], cost, old)
    return True


def service(w, h, people):
    d = h["deed"]
    owner = d["owner"]
    if owner != PUBLIC and owner not in people:
        return
    day = w["day"]
    if d.get("serviced") == day:
        return
    d["serviced"] = day
    loan = d.get("loan")
    if loan and day >= loan["next"]:
        a = people[owner]
        loan["interest"] += round(loan["principal"] * 0.0005)
        loan["due"] = min(loan["principal"], loan["due"] + loan["installment"])
        due = loan["due"] + loan["interest"]
        amount = min(free(a), due)
        interest = min(loan["interest"], amount)
        loan["interest"] -= interest
        loan["principal"] -= amount - interest
        loan["due"] -= amount - interest
        loan["next"] = day + 1
        a["cash"] -= amount / 100
        credit(w, people, PUBLIC, amount)
        entry(w, h, "Cuota" if amount == due else "Mora hipotecaria", owner, amount)
        if not loan["principal"]:
            del d["loan"]
    if "id" not in h:
        return
    residents = [a for a in people.values() if a["home"] == h["id"]]
    if not residents or any(a["uid"] == owner for a in residents):
        return
    d.setdefault("purchaseDay", day + 30)
    if day >= d.get("renew", 0):
        d.update(rent=max(1, round(price(h) * 0.003)), renew=day + 30)
        entry(w, h, "Arriendo", residents[0]["uid"], d["rent"], owner)
    d["rentDue"] = d.get("rentDue", 0) + d["rent"]
    for a in residents:
        amount = min(free(a), d["rentDue"])
        if amount:
            a["cash"] -= amount / 100
            credit(w, people, owner, amount)
            d["rentDue"] -= amount
            entry(w, h, "Canon", a["uid"], amount, owner)
        if not d["rentDue"]:
            break


def prepare(w, people):
    if not enabled(w):
        return
    t = w["minute"]
    if t == 330:
        register(w)
        state = w["lab"]["socialBook"].setdefault("realty", dict(counts={}, events=[]))
        if state.get("round") == w["day"]:
            return
        state["round"] = w["day"]
        by = {a["uid"]: a for a in people.values()}
        for h in inventory(w):
            service(w, h, by)
        vacant = [
            x for x in w["village"].get("vacant", []) if x["deed"]["owner"] == PUBLIC
        ]
        owned = Counter(x["deed"]["owner"] for x in inventory(w))
        for h in w["homes"]:
            local = [people[i] for i in h["members"] if i in people]
            eligible = [a for a in local if a["age"] >= 18 and not a.get("absent")]
            if not eligible:
                continue
            owner = h["deed"]["owner"]
            resident = next((a for a in local if a["uid"] == owner), None)
            a = max(eligible, key=free)
            if (
                not resident
                and not h.get("unfinished")
                and not h["deed"].get("loan")
                and w["day"] >= h["deed"].get("purchaseDay", w["day"])
            ):
                offer(w, a, h, "residence", price(h))
            elif resident in eligible and h["level"] < 2 and not h.get("buildPlan"):
                task = w["village"]["tasks"].get("Construcción", {})
                if task.get("occupant") != h["id"]:
                    offer(
                        w, resident, h, "build", 1200 if h.get("unfinished") else 2500
                    )
            elif vacant and owned[a["uid"]] == 1 and h["level"] >= 2:
                unit = vacant[(a["id"] + w["day"]) % len(vacant)]
                offer(w, a, unit, "invest", price(unit))
    elif 900 <= t < 960:
        for a in people.values():
            h = w["homes"][a["home"] - 1]
            if (
                h.get("buildPlan")
                and a["age"] >= 18
                and not any(
                    a.get(k)
                    for k in (
                        "absent",
                        "assignment",
                        "careDuty",
                        "houseTask",
                        "outing",
                        "contract",
                    )
                )
            ):
                a.update(assignment=ACTION, destX=h["x"], destY=h["y"])


def offer(w, a, h, kind, cost):
    profile = w["lab"]["people"][str(a["id"])]
    a["realtyBid"] = dict(
        kind=kind,
        cost=cost,
        lot=h.get("lot", -1),
        risk=profile.get("risk", 0.5),
        ambition=profile.get("ambition", 0.5),
    )


def settle(w):
    if not enabled(w):
        return
    if w["minute"] == 330:
        people = {a["uid"]: a for a in w["farmers"]}
        units = {s["lot"]: s for s in w["village"].get("vacant", [])}
        for a in sorted(
            people.values(),
            key=lambda a: (-a.get("realtyBid", {}).get("score", 0), a["id"]),
        ):
            bid = a.pop("realtyBid", None)
            if bid:
                w["lab"]["socialBook"]["people"][a["uid"]]["realtyDecision"] = dict(
                    bid, day=w["day"], cash=round(a["cash"], 2)
                )
            if not bid or not bid.get("choice"):
                continue
            h = w["homes"][a["home"] - 1]
            action = bid["choice"]
            if action == "invest":
                unit = units.get(bid["lot"])
                if unit and unit["deed"]["owner"] == PUBLIC:
                    sell(w, unit, a, people)
            elif action in ("buy", "mortgage"):
                if not sell(w, h, a, people, action == "mortgage") and free(a) >= price(
                    h
                ):
                    sell(w, h, a, people)
            elif (
                action == "build"
                and free(a) >= bid["cost"]
                and not h.get("buildPlan")
                and h["deed"]["owner"] == a["uid"]
            ):
                a["cash"] -= bid["cost"] / 100
                w["society"]["groups"][h["side"]]["cash"] += bid["cost"] / 100
                h["buildPlan"] = dict(
                    start=w["day"],
                    minutes=0,
                    target=120 if h.get("unfinished") else 90,
                    cost=bid["cost"],
                )
                entry(w, h, "Materiales de autoconstrucción", a["uid"], bid["cost"])
    elif 900 <= w["minute"] < 960:
        for a in w["farmers"]:
            if a.get("action") != ACTION or a.get("assignment") != ACTION:
                continue
            h = w["homes"][a["home"] - 1]
            plan = h.get("buildPlan")
            if not plan:
                continue
            plan["minutes"] += 1
            if plan["minutes"] >= plan["target"]:
                h["level"] = 2
                h.pop("unfinished", None)
                del h["buildPlan"]
                inmuebles.improve(h, 100)
                w["townRevision"] = w.get("townRevision", 0) + 1
                entry(w, h, "Autoconstrucción terminada", a["uid"])


def equity(w, people):
    totals = Counter()
    for h in inventory(w):
        d = h.get("deed")
        if not d:
            if "id" in h:
                totals[h["id"]] += price(h)
            continue
        a = people.get(d["owner"])
        loan = d.get("loan", {})
        arrears = d.get("rentDue", 0)
        if a:
            totals[a["home"]] += (
                price(h) - loan.get("principal", 0) - loan.get("interest", 0) + arrears
            )
        if "id" in h:
            totals[h["id"]] -= arrears
    return totals


def report(w, h, uid):
    state = w["lab"]["socialBook"].get("realty", {})
    by = {a["uid"]: a for a in w["farmers"]}
    rows = []
    for x in inventory(w):
        if "deed" not in x:
            continue
        d = x["deed"]
        owner = d["owner"]
        resident = by.get(owner, {}).get("home") == x.get("id") and "id" in x
        loan = d.get("loan", {})
        rows.append(
            dict(
                home=x.get("id"),
                lot=x.get("lot"),
                owner=owner,
                since=d["since"],
                basis=d["basis"],
                price=price(x),
                rent=0 if resident else d.get("rent", 0),
                arrears=d.get("rentDue", 0),
                tenure="Libre"
                if "id" not in x
                else "Propia"
                if resident
                else "Arriendo",
                loan=loan,
                build=x.get("buildPlan"),
            )
        )
    return dict(
        enabled=enabled(w),
        rows=rows,
        counts=state.get("counts", {}),
        decision=w["lab"]["socialBook"]["people"].get(uid, {}).get("realtyDecision"),
        events=state.get("events", []),
    )
