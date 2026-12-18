"""Intercambios voluntarios de alimentos entre hogares del mismo sector."""

from math import hypot

from . import bonds, tejido, emergencia


def exchange(w, book):
    flags = w["lab"]["flags"]
    if (
        not flags.get("despensas")
        or not flags.get("commerce")
        or not flags.get("socialLife")
    ):
        return
    if w["minute"] != 990 or book.get("exchangeDay") == w["day"]:
        return
    book["exchangeDay"] = w["day"]
    people = {
        a["id"]: a for a in w["farmers"] if a["age"] >= 18 and not a.get("absent")
    }
    profiles = w["lab"]["socialBook"]["people"]

    def solidarity(a):
        return (
            w["lab"]
            .get("people", {})
            .get(str(a["id"]), {})
            .get("solidarity", a.get("solidarity", 0))
        )

    donors, requests = [], []
    for h in w["homes"]:
        group = [people[i] for i in h["members"] if i in people]
        if not group or not h.get("pantry"):
            continue
        agent = max(group, key=solidarity)
        uid = agent["uid"]
        if uid not in profiles:
            continue
        total = sum(h["pantry"].values())
        need = max(1, (h.get("food") or {}).get("need", 0))
        if total < need / 2:
            requests.append((h, uid, need - total))
        elif total > need * 2 and (
            solidarity(agent) >= 0.55 or book["people"][uid].get("member")
        ):
            donors.append((h, uid, total - need * 2))
    memory = book.setdefault("reciprocity", {})
    for key in list(memory):
        if w["day"] - memory[key] > 30:
            del memory[key]
    rows = []
    for h, uid, deficit in sorted(
        requests, key=lambda r: (memory.get(str(r[0]["id"]), -1), -r[2], r[0]["id"])
    ):
        choices = []
        for home, other, surplus in donors:
            d = hypot(home["x"] - h["x"], home["y"] - h["y"])
            if home["side"] == h["side"] and d <= 24:
                strength = profiles[uid]["links"].get(other, {}).get("strength", 0)
                owed = (
                    book["people"][other]
                    .get("socialMind", {})
                    .get("gratitude", {})
                    .get(uid, 0)
                    if flags.get("mindSocial")
                    else 0
                )
                choices.append(
                    (d - 4 * strength - 3 * owed, home["id"], home, other, surplus)
                )
        if not choices:
            continue
        _, _, home, other, surplus = min(choices)
        product = max(home["pantry"], key=home["pantry"].get)
        kg = min(1.0, surplus, deficit, home["pantry"][product])
        if kg < 0.01:
            continue
        home["pantry"][product] -= kg
        h["pantry"][product] = h["pantry"].get(product, 0) + kg
        donors.remove((home, other, surplus))
        memory[str(h["id"])] = w["day"]
        bonds.touch(profiles[uid], other, w["day"])
        bonds.touch(profiles[other], uid, w["day"])
        emergencia.favor(w, book, other, uid, kg)
        rows.append(dict(source=home["id"], target=h["id"], kg=kg, product=product))
        tejido.record(
            w,
            book,
            "Despensa vecinal",
            f"H{home['id']} → H{h['id']} · {kg:.2f} kg",
            other,
            uid,
        )
    report = dict(
        day=w["day"],
        requests=len(requests),
        deliveries=len(rows),
        kg=round(sum(r["kg"] for r in rows), 3),
        rows=rows,
    )
    w["neighborhood"] = report
    book["pantryDays"] = [*book.get("pantryDays", [])[-29:], report]
