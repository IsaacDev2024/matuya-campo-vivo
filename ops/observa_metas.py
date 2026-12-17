"""Auditoría de cierres del simulador. Solo lee escenas, no arranca el motor."""

import argparse
import gzip
import json
import sqlite3
from pathlib import Path
from collections import Counter
from contextlib import closing

METRICS = ("coverage", "condition", "energy")
EPS = 1e-6


def baskets(w):
    rows = [
        h
        for h in w["homes"]
        if (h.get("food") or {}).get("day") == w["day"] and h["food"]["need"] > 0
    ]
    receipts = [h for h in rows if (h.get("receipt") or {}).get("day") == w["day"]]
    gap = sum(h["food"]["missing"] for h in rows)
    unavailable = sum(h["receipt"]["unavailable"] for h in receipts)
    money = sum(h["receipt"]["unaffordable"] for h in receipts)
    demand = sum(h["food"]["need"] for h in rows)
    extra = sum(
        max(
            0,
            h["food"]["need"] * 0.10
            - sum(h["receipt"]["items"].get(k, 0) for k in ("eggs", "milk", "oil")),
        )
        for h in receipts
    )
    return dict(
        homes=len(rows),
        receipts=len(receipts),
        affected=sum(h["food"]["missing"] > EPS for h in rows),
        demand=demand,
        missing=gap,
        unavailable=unavailable,
        unaffordable=money,
        extraGap=extra,
        enoughTwoDays=sum(
            sum(h.get("pantry", {}).values()) >= 2 * h["food"]["need"] for h in rows
        ),
        largeGap=sum(h["food"]["missing"] >= 0.1 * h["food"]["need"] for h in rows),
    )


def housing(book, day):
    """Flujos de la tarde separados del stock acumulado por vivienda."""
    b = book.get("housing") or {}
    if b.get("closed") != day:
        return None
    plans = list(b["plans"].values())
    today = [p for p in plans if p["day"] == day]
    morning = [
        c
        for c in book.get("appointments", {}).get("slots", {}).values()
        if c["day"] == day
    ]
    return dict(
        morning=dict(
            status=Counter(c["status"] for c in morning),
            counteroffers=sum(c.get("price", 0) > c["offer"] for c in morning),
            paidCents=sum(c["price"] for c in morning if c["status"] == "Pagado"),
            onTime=sum(
                c["status"] == "Pagado" and c.get("arrival", 9999) <= 555
                for c in morning
            ),
        ),
        households=len(today),
        stages=Counter(p["stage"] for p in today),
        offers=sum(bool(p["invite"]) for p in today),
        considered=sum(
            1
            for person in book["people"].values()
            if (d := person.get("intention") or {}).get("day") == day
            and any(
                o["id"] == "AlternativeWorkGoal" and o.get("workHome")
                for o in d.get("options", [])
            )
        ),
        accepted=sum(p["accepted"] for p in today),
        paid=sum(p["paid"] for p in today),
        shared=sum(len(p["contributors"]) > 1 for p in today),
        blocks=sum(sum(p["contributors"].values()) for p in today),
        inventory=dict(
            units=sum(p["units"] for p in plans),
            fundCents=sum(p["fund"] for p in plans),
        ),
        cumulative=dict(
            blocks=sum(p["blocks"] for p in plans),
            materialsCents=sum(p["materials"] for p in plans),
            wagesCents=sum(p["wages"] for p in plans),
        ),
    )


def observe(w, previous=None):
    day = w["day"]
    lab = w["lab"]
    book = lab["socialBook"]
    r = book.get("learning", {})
    valid = r.get("closed") == day
    out = dict(
        day=day,
        step=w["tick"],
        seed=lab["seed"],
        workers=len(w["farmers"]),
        mode=lab.get("learningMode") if valid else None,
        food=baskets(w),
        housing=housing(book, day),
    )
    if not valid:
        return out
    people = r["persons"]
    data = {k: Counter() for k in METRICS}
    households = {k: set() for k in data}
    targets = {k: Counter() for k in data}
    exits = Counter()
    events = []
    for uid, p in people.items():
        for metric, g in p["goals"].items():
            m = data[metric]
            m["active"] += 1
            households[metric].add(g["home"])
            targets[metric][str(g["target"])] += 1
            if g["parent"]:
                m["receivedActive"] += 1
                if g["trials"]:
                    m["adoptedActive"] += 1
            if g["since"] == day:
                m["received" if g["parent"] else "independent"] += 1
        for e in p["episodes"]:
            if e["day"] != day or e["event"] == "preferencia":
                continue
            events.append(e)
            m = data[e["metric"]]
            if e["event"] == "evaluada":
                m["evaluated"] += 1
                if e.get("success"):
                    m["successful"] += 1
            if e["event"] == "retirada":
                exits[e["reason"]] += 1
                m["retired"] += 1
            if e["event"] == "rechazo":
                m["rejected"] += 1
    for p in book["people"].values():
        d = p.get("intention") or {}
        if d.get("day") != day:
            continue
        o = next((o for o in d.get("options", []) if o["id"] == d["selected"]), {})
        if o.get("metric") in data:
            m = data[o["metric"]]
            m["chosen"] += 1
            m["completed"] += int(bool(d.get("done")))
    for k in data:
        data[k]["homes"] = len(households[k])
        data[k]["distinctTargets"] = len(targets[k])
    old_ids = (
        previous.get("ids", set()) if previous and previous["day"] == day - 1 else None
    )
    ids = {g["id"] for p in people.values() for g in p["goals"].values()}
    retired = {e["goal"] for e in events if e["event"] == "retirada"}
    out.update(
        metrics=data,
        exits=exits,
        unexplained=len(old_ids - ids - retired) if old_ids is not None else None,
        origins=len({g["root"] for p in people.values() for g in p["goals"].values()}),
        truncated=sum(
            len(p["episodes"]) == 20 and p["episodes"][-1]["day"] == day
            for p in people.values()
        ),
        ids=ids,
        summary=next((row for row in r["days"] if row["day"] == day), None),
    )
    return out


def archive(path, start):
    prev = None
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    ) as db:
        db.execute("pragma query_only=on")
        # Liberar el cursor antes de descomprimir para no retener al escritor.
        cold = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='cortes'"
        ).fetchone()
        source = (
            "(select dia,paso,minuto from escenas union all select dia,paso,minuto from cortes)"
            if cold
            else "escenas"
        )
        cuts = db.execute(
            f"select dia,max(paso) from {source} where minuto=1080 and dia>=? group by dia order by dia",
            (start,),
        ).fetchall()
        for day, step in cuts:
            item = db.execute(
                "select estado from escenas where paso=?", (step,)
            ).fetchone()
            blob = item[0] if item else None
            if blob is None and cold:
                from campo.archivo import scene

                blob = scene(db, step)
            if not blob:
                continue
            w = json.loads(gzip.decompress(blob))
            assert (w["day"], w["minute"], w["tick"]) == (day, 1080, step)
            row = observe(w, prev)
            prev = dict(day=day, ids=row.pop("ids")) if "ids" in row else None
            yield row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=Path("/data/history.sqlite"))
    ap.add_argument("--start", type=int, default=220)
    args = ap.parse_args()
    for row in archive(args.db, args.start):
        print(json.dumps(row, ensure_ascii=False))
