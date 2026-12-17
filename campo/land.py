"""Tenencia y contratación del escenario regional. Los importes están en UM."""

from .society import record

WAGE = 4


def expand(w, agro):
    if "land" in w:
        return
    if len(w["plots"]) != 13:
        raise ValueError("La ampliación requiere el mapa base de Matuya")
    for side in (-1, 1):
        for row in range(4):
            for col in range(4):
                k = len(w["plots"])
                z = dict(
                    x=side * (25 + col * 5),
                    y=-4 + row * 5,
                    crop=("rice", "corn", "beans", "yam", "banana")[k % 5],
                    version=1,
                    alert=False,
                    water=82,
                    checks=0,
                    community=int(side > 0),
                )
                agro.plant(z, 30 + k * 17 % 70)
                w["plots"].append(z)
    for f in w["farmers"]:
        for key in ("seen", "last"):
            if key in f:
                f[key].extend([0] * 32)
    for side in range(2):
        plots = [z for z in w["plots"] if z["community"] == side]
        ids = w["society"]["groups"][side]["members"][:9]
        for i, z in enumerate(plots):
            z["owner"] = ids[i % len(ids)] if ids and i < len(plots) - 9 else 0
    w["schema"] = 4
    w["land"] = dict(day=0, wages=0, jobs=0, dividends=0)
    refresh(w)
    record(w, "Se abre el registro de tierras de las dos veredas")


def refresh(w):
    people = {a["id"]: a for a in w["farmers"]}
    for z in w["plots"]:
        if z["owner"] not in people:
            z["owner"] = 0
    for a in people.values():
        a["titles"] = sum(z["owner"] == a["id"] for z in w["plots"])
        a.setdefault("cash", 80 if a["titles"] else 8)
        a.setdefault("paidDay", 0)
        a.setdefault("employer", 0)
        a.setdefault("labor", [0, 0])
        if a["titles"] or not people.get(a["employer"], {}).get("titles"):
            a["employer"] = 0


def transfer(w, c):
    i, owner = c["plot"], c["value"]
    if (
        type(i) != int
        or not 0 <= i < len(w["plots"])
        or type(owner) != int
        or owner not in [0, *[a["id"] for a in w["farmers"]]]
    ):
        raise ValueError("Titular o parcela inválidos")
    z = w["plots"][i]
    z["owner"] = owner
    refresh(w)
    for f in w["farmers"]:
        if f["employer"] and not any(
            p["owner"] == f["employer"] and p["crop"] != "empty" for p in w["plots"]
        ):
            f["employer"] = 0
    record(w, f"P{i + 1} · " + (f"titular C{owner}" if owner else "uso comunal"))


def hire(w):
    land = w["land"]
    if w["minute"] == 1080:
        for f in w["farmers"]:
            f["employer"] = 0
        land["jobs"] = 0
    if land["day"] == w["day"] or w["minute"] < 360 or w["minute"] >= 1080:
        return
    land.update(day=w["day"], jobs=0)
    workers = []
    for f in w["farmers"]:
        f["employer"] = 0
        if (
            not f["titles"]
            and not f.get("contract")
            and not f.get("absent")
            and w.get("lab", {}).get("people", {}).get(str(f["id"]), {}).get("ill", 0)
            <= w["day"]
        ):
            if not f.get("rents"):
                workers.append(f)
    savings = {
        h["id"]: sum(a["cash"] for a in w["farmers"] if a["home"] == h["id"])
        / max(1, len(h["members"]))
        for h in w["homes"]
    }
    trust = {(e["a"], e["b"]): e["trust"] for e in w["society"]["links"]}
    for boss in w["farmers"]:
        if (
            boss.get("absent")
            or not workers
            or not boss["titles"]
            or boss["cash"] < WAGE
        ):
            continue
        if not any(
            p["owner"] == boss["id"] and not p.get("tenant") and p["crop"] != "empty"
            for p in w["plots"]
        ):
            continue

        def priority(a):
            bond = trust[tuple(sorted((a["id"], boss["id"])))]
            if w.get("lab", {}).get("flags", {}).get("relations") and w["lab"][
                "flags"
            ].get("lifePlans"):
                bond += w["lab"]["people"][str(a["id"])].get("reputation", 0.5) - 0.5
            return (
                a["paidDay"],
                a["community"] != boss["community"],
                savings[a["home"]],
                -bond,
                a["cash"],
                a["id"],
            )

        local = [a for a in workers if a.get("district") == boss.get("district")]
        if not local:
            continue
        worker = min(local, key=priority)
        worker["employer"] = boss["id"]
        if "lab" in w:
            from .evidence import event

            event(
                w,
                "contrato",
                f"C{worker['id']} trabaja para C{boss['id']} · {WAGE} UM al realizar la labor · selección por distrito, último pago, comunidad, ahorro, confianza y reputación",
                worker["id"],
                worker["home"],
                amount=WAGE,
                peer=boss["id"],
            )
        workers.remove(worker)
        land["jobs"] += 1
    record(w, f"Contratación · {land['jobs']} jornales acordados a {WAGE} UM")


def work(w, a, z):
    people = {f["id"]: f for f in w["farmers"]}
    owner = people.get(z["owner"])
    if (
        owner
        and not z.get("tenant")
        and a["employer"] == owner["id"]
        and a["paidDay"] != w["day"]
        and owner["cash"] >= WAGE
    ):
        owner["cash"] -= WAGE
        a["cash"] += WAGE
        a["earnings"] += WAGE
        a["paidDay"] = w["day"]
        w["land"]["wages"] += WAGE
        if w.get("lab", {}).get("flags", {}).get("ebdi"):
            from .evidence import event
            event(w, "jornal pagado", f"Jornal de C{owner['id']} · {WAGE} UM",
                  a["id"], a["home"], amount=WAGE, peer=owner["id"])
        edge = next(
            e
            for e in w["society"]["links"]
            if {e["a"], e["b"]} == {a["id"], owner["id"]}
        )
        edge.update(last=w["day"], trust=min(1, edge["trust"] + 0.02))
    # La producción privada genera participaciones para el titular, la comunal para quien trabaja.
    (people.get(z.get("tenant")) or owner or a)["labor"][z["community"]] += 1


def distribute(w, before):
    for i, g in enumerate(w["society"]["groups"]):
        pool = max(0, g["cash"] - before[i]) * 0.5
        total = sum(f["labor"][i] for f in w["farmers"])
        if not total or not pool:
            continue
        for f in w["farmers"]:
            part = pool * f["labor"][i] / total
            f["cash"] += part
            f["earnings"] += part
            f["labor"][i] = 0
        g["cash"] -= pool
        w["land"]["dividends"] += pool
        record(w, f"{g['name']} distribuyó {pool:.1f} UM por trabajo y propiedad")
