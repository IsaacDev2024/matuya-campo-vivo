"""Información local, transmisión con origen verificable y permisos de visita."""

from math import hypot
from .incertidumbre import knob, intensity
from .evidence import event, stream, profile


def setup(w):
    l = w["lab"]
    l.update(
        cases={},
        closed=[],
        mail=[],
        serial=0,
        trust={},
        requests=[],
        permits={},
    )
    connect(w)


def connect(w):
    l = w["lab"]
    people = {a["id"]: a for a in w["farmers"]}
    l["people"] = {str(i): l["people"][str(i)] for i in people if str(i) in l["people"]}
    for a in people.values():
        p = profile(w, a)
        h = w["homes"][a["home"] - 1]
        nearby = sorted(
            (b for b in people.values() if b != a),
            key=lambda b: hypot(h["x"] - b["homeX"], h["y"] - b["homeY"]),
        )
        former = [i for i in p["contacts"] if i in people]
        p["contacts"] = list(
            dict.fromkeys(
                former + [b["id"] for b in nearby[: 4 + int(p["social"] * 5)]]
            )
        )[:14]
    for e in sorted(w["society"]["links"], key=lambda e: -e["trust"]):
        if e["trust"] <= 0.5:
            break
        for u, v in [(e["a"], e["b"]), (e["b"], e["a"])]:
            if u in people and v in people:
                peers = l["people"][str(u)]["contacts"]
                if v not in peers and len(peers) < 14:
                    peers.append(v)


def meet(w):
    groups = {}
    for a in w["farmers"]:
        if a.get("absent") or a.get("indoors"):
            continue
        if a.get("focus", -1) >= 0 and a.get("action") != "Caminando":
            key = ("plot", a["focus"])
        elif a.get("action", "").startswith("En "):
            key = (round(a["x"] / 3), round(a["y"] / 3))
        else:
            continue
        groups.setdefault(key, []).append(a)
    for group in groups.values():
        if len(group) < 2:
            continue
        for a, b in zip(group, group[1:] + group[:1]):
            if (len(group) > 2 or a["id"] < b["id"]) and abs(a["x"] - b["x"]) + abs(
                a["y"] - b["y"]
            ) <= 4:
                from .initiatives import exchange

                exchange(w, a, b)
                w["lab"].setdefault("meetings", []).append(
                    (a["id"], b["id"], a["action"], b["action"])
                )
            if w["lab"]["flags"].get("relations"):
                from .dynamics import encounter

                encounter(w, a, b)
            peers = profile(w, a)["contacts"]
            if b["id"] not in peers:
                peers.insert(0, b["id"])
                del peers[14:]


def register(w, i, source="natural", false=False):
    l = w["lab"]
    k = str(i)
    z = w["plots"][i]
    if k in l["cases"]:
        return
    l["serial"] += 1
    l["cases"][k] = dict(
        id=l["serial"],
        plot=i,
        start=w["tick"],
        source=source,
        false=false,
        first=None,
        known={},
        version=z["version"],
        duplicates=0,
        loss=z["loss"],
        owner=z["owner"],
        visits=0,
        origin=0,
    )
    event(w, "signal", f"Señal P{i + 1} · {source}", plot=i)


def close(w, i, a=None, outcome="sin verificar"):
    l = w["lab"]
    k = str(i)
    c = l["cases"].pop(k, None)
    if c is None:
        return
    l["mail"] = [m for m in l["mail"] if m["case"] != c["id"]]
    l["requests"] = [m for m in l["requests"] if m["case"] != c["id"]]
    l["permits"].pop(k, None)
    if a:
        outcome = "falsa" if c["false"] else "verificada"
        for recipient, msg in c["known"].items():
            if msg["via"] == 0:
                continue
            from .dynamics import feedback

            feedback(w, recipient, msg["origin"], c["false"])
            key = recipient + "-" + str(msg["origin"])
            l["trust"][key] = round(
                max(
                    0.05,
                    min(
                        0.95,
                        l["trust"].get(key, msg["confidence"])
                        + (-0.14 if c["false"] else 0.06),
                    ),
                ),
                3,
            )
    row = {name: v for name, v in c.items() if name != "known"}
    row.update(
        end=w["tick"],
        damage=max(0, w["plots"][i]["loss"] - c["loss"]),
        outcome=outcome,
        recipients=len(c["known"]),
        agent=a["id"] if a else 0,
    )
    l["closed"] = [row, *l["closed"][:59]]
    event(
        w,
        outcome,
        f"P{i + 1} · {row['recipients']} informados · {c['duplicates']} avisos repetidos",
        row["agent"],
        a["home"] if a else 0,
        i,
        w["tick"] - c["start"],
    )


def inform(w, c, a, people, via=0, origin=0, hops=0):
    l = w["lab"]
    i = c["plot"]
    t = w["tick"]
    u = a["id"]
    key = str(u)
    prev = c["known"].get(key)
    if prev:
        if via:
            c["duplicates"] += 1
            return
        if prev["via"] == 0:
            prev["until"] = t + 360
            return
    p = profile(w, a)
    confidence = 1 if not via else l["trust"].get(f"{u}-{origin}", p["trust"])
    if via:
        confidence *= (.6+knob(w,"influence"))*(1-.7*intensity(w,"comunitario"))
        confidence = min(1,confidence)
    if (
        via
        and l["flags"].get("relations")
        and f"{u}-{origin}" in l["dynamics"]["tensions"]
    ):
        confidence *= 0.6
    if c["first"] is None:
        c.update(first=t, origin=u)
        event(
            w, "observación", f"C{u} observa P{i + 1}", u, a["home"], i, t - c["start"]
        )
    c["known"][key] = dict(
        via=via, origin=origin or u, at=t, until=t + 360, confidence=confidence
    )
    if via:
        event(
            w,
            "aviso",
            f"C{via} → C{u} · P{i + 1} · fuente C{origin}",
            u,
            a["home"],
            i,
            confidence,
            peer=via,
        )
    if l["mode"] != "C" or hops >= 2:
        return
    z = w["plots"][i]
    owner = z["owner"]
    if (
        z["fenced"]
        and owner
        and u != owner
        and confidence >= 0.4
        and not any(q["case"] == c["id"] and q["agent"] == u for q in l["requests"])
    ):
        l["requests"].append(
            dict(case=c["id"], agent=u, owner=owner, due=t + 10, expires=t + 90, plot=i)
        )
    if confidence < 0.35:
        return
    destinations = (
        ([z["tenant"]] if z["tenant"] else [])
        + ([owner] if owner else [])
        + p["contacts"][: 1 + int(3 * p["social"])]
    )
    for dest in dict.fromkeys(destinations):
        if dest not in people or dest == u or dest == via:
            continue
        delay = stream(w, "mail", c["id"], u, dest).randint(3, 25)
        l["mail"].append(
            dict(
                due=t + delay,
                case=c["id"],
                plot=i,
                to=dest,
                via=u,
                origin=origin or u,
                hops=hops + 1,
            )
        )


def prepare(w, people):
    l = w["lab"]
    t = w["tick"]
    mode = l["mode"]
    if w["minute"] % 30 == 0 and mode == "C":
        meet(w)
    for i, z in enumerate(w["plots"]):
        k = str(i)
        if k in l["cases"] and (
            not z["alert"] or z["version"] != l["cases"][k]["version"]
        ):
            close(w, i)
        if z["alert"] and k not in l["cases"]:
            register(w, i, "operador" if z["urgent"] or not z["pest"] else "natural")
    mail, l["mail"] = l["mail"], []
    for m in mail:
        if mode != "C":
            continue
        if t < m["due"]:
            l["mail"].append(m)
            continue
        c = l["cases"].get(str(m["plot"]))
        if c and c["id"] == m["case"] and m["to"] in people:
            inform(w, c, people[m["to"]], people, m["via"], m["origin"], m["hops"])
    for q in l["requests"][:]:
        if t < q["due"]:
            continue
        owner = people.get(q["owner"])
        u = q["agent"]
        i = q["plot"]
        if owner and owner.get("indoors") and t < q["expires"]:
            continue
        l["requests"].remove(q)
        approved = (
            owner
            and w["plots"][i]["owner"] == owner["id"]
            and t < q["expires"]
            and profile(w, owner)["solidarity"] >= 0.45
        )
        if approved:
            l["permits"].setdefault(str(i), {})[str(u)] = t + 90
        event(
            w,
            "permiso",
            f"C{u} · P{i + 1} · "
            + ("autorización por 90 min" if approved else "sin autorización"),
            u,
            plot=i,
            peer=owner["id"] if owner else 0,
        )
    for a in people.values():
        a["sources"] = {}
        a["reports"] = []
        a["passes"] = []
    for k, c in list(l["cases"].items()):
        i = c["plot"]
        z = w["plots"][i]
        if c["owner"] != z["owner"]:
            l["permits"].pop(k, None)
            c["owner"] = z["owner"]
        if c["false"] and z["pest"]:
            c["false"] = False
        if c["false"] and t - c["start"] >= 1440:
            z["alert"] = False
            close(w, i, outcome="caducada")
            continue
        for a in people.values():
            key = str(a["id"])
            if a.get("absent"):
                continue
            msg = c["known"].get(key)
            if (
                not a.get("indoors")
                and abs(a["x"] - z["x"]) < 4
                and hypot(a["x"] - z["x"], a["y"] - z["y"]) <= 3.8
            ):
                inform(w, c, a, people)
                msg = c["known"][key]
            if (
                mode == "A"
                or c["source"] == "operador"
                or (
                    msg
                    and msg["until"] >= t
                    and (not msg["via"] or (mode == "C" and msg["confidence"] >= 0.35))
                )
            ):
                a["reports"].append(i)
                a["sources"][str(i)] = (
                    dict(msg)
                    if msg and mode != "A" and c["source"] != "operador"
                    else {"source": "global" if mode == "A" else "operador"}
                )
            if mode == "C" and l["permits"].get(k, {}).get(key, 0) > t:
                a["passes"].append(i)
