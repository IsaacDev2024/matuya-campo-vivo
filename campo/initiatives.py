"""Hipótesis experimentales con interruptores y contabilidad explícita."""

from . import commons, households, circuito
from .evidence import event, profile
from .trading import wallet

SHIFT = "En taller vecinal"


def remember(p, d, text):
    p["episodes"] = [dict(day=d, text=text), *p.get("episodes", [])[:5]]


def exchange(w, a, b):
    if a["home"] == b["home"] or not w["lab"]["flags"].get("initiatives"):
        return
    p, q = profile(w, a), profile(w, b)
    if (
        p.get("learned") == w["day"]
        or q["skill"] - p["skill"] < 0.02
        or p["curiosity"] < 0.5
    ):
        return
    gain = min(0.003, (q["skill"] - p["skill"]) * 0.05)
    p.update(skill=p["skill"] + gain, learned=w["day"])
    msg = (
        f"C{a['id']} aprendió de C{b['id']} por curiosidad y diferencia de experiencia"
    )
    remember(p, w["day"], msg)
    event(w, "aprendizaje", msg, a["id"], a["home"], amount=gain, peer=b["id"])


def morning(w, people):
    lab = w["lab"]
    d = w["day"]
    flags = lab["flags"]
    available = [
        a for a in people.values() if not a.get("absent") and profile(w, a)["ill"] <= d
    ]
    if flags["initiatives"]:
        projects = []
        for h in w["homes"]:
            group = [people[i] for i in h["members"] if i in people]
            savings = wallet(group)
            reserve = 8 * (len(group) + len(h["relatives"]))
            for a in group:
                p = profile(w, a)
                goal = (
                    "Asegurar ingresos"
                    if savings < reserve
                    else "Ampliar la vivienda"
                    if h["level"] < 2 and p["attachment"] > 0.55
                    else "Aprender un oficio"
                    if p["skill"] < 0.3 and not a["titles"]
                    else "Sostener la producción"
                )
                if goal != p.get("goal"):
                    p["goal"] = goal
                    msg = f"{goal} · H{h['id']} dispone de {savings:.1f} UM · reserva {reserve} · nivel {h['level']}"
                    remember(p, d, msg)
                    event(w, "meta", msg, a["id"], h["id"])
                if (
                    goal == "Ampliar la vivienda"
                    and savings >= reserve + 25
                    and not h.get("buildPlan")
                    and not h.get("unfinished")
                    and ("deed" not in h or h["deed"]["owner"] == a["uid"])
                    and not flags.get("housingMarket")
                    and a in available
                ):
                    projects.append((p["attachment"], savings - reserve, a["id"]))
        if projects:
            u = max(projects)[2]
            a = people[u]
            households.build(w, {"value": a["home"]})
            remember(profile(w, a), d, "Vivienda ampliada")
            event(
                w,
                "obra",
                "El hogar invirtió 25 UM tras cubrir la reserva",
                u,
                a["home"],
                amount=25,
            )
    if flags["council"] and available and d >= lab.get("nextElection", 0):
        candidates = sorted(
            available,
            key=lambda a: profile(w, a)["social"] + profile(w, a)["duty"],
            reverse=True,
        )[:4]
        votes = {c["id"]: 0 for c in candidates}
        for a in available:
            p = profile(w, a)

            def utility(c):
                q = profile(w, c)
                return (
                    q["duty"]
                    + int(c["id"] in p["contacts"]) * 0.6
                    + int(a["community"] == c["community"]) * 0.35
                    - abs(q["solidarity"] - p["solidarity"])
                )

            v = max(candidates, key=utility)["id"]
            votes[v] += 1
            event(
                w,
                "elección",
                f"Apoyo a C{v} según deber, cercanía y solidaridad",
                a["id"],
                a["home"],
                amount=utility(people[v]),
            )
        leader = max(votes, key=votes.get)
        lab.update(leader=leader, nextElection=d + 14)
        event(
            w,
            "liderazgo",
            f"C{leader} elegido por 14 días con {votes[leader]} apoyos",
            leader,
            people[leader]["home"],
        )
    if flags["council"] and flags["water"] and lab.get("leader") in people:
        if (
            min(s["condition"] for s in lab["segments"]) < 0.85
            and d >= lab.get("nextMeeting", 0)
            and (lab.get("board") or {}).get("state") != "convocada"
        ):
            commons.propose(w)
            lab["nextMeeting"] = d + 3
            u = lab["leader"]
            event(
                w,
                "convocatoria",
                "Deterioro del canal por debajo de 85 %",
                u,
                people[u]["home"],
            )


def contract(w, people):
    lab = w["lab"]
    d = w["day"]
    lab["shifts"] = []
    if not lab["flags"]["workshops"]:
        return
    firms = lab.setdefault("shops", {})
    limit = 8
    reserved = set()
    if circuito.active(w):
        b = circuito.book(w)
        previous = b.get("days", [])[1:8]
        # Una plaza adicional por cada cinco pedidos diarios que quedaron sin atender.
        backlog = sum(day["unmet"] for day in previous) / max(1, len(previous))
        limit += min(len(people) // 20, int(backlog // 5))
        b["limit"] = limit
        slots = lab["socialBook"].get("appointments", {}).get("slots", {})
        reserved = {
            u for u, r in slots.items() if r["day"] == d and r["status"] == "Reservado"
        }
        for key, firm in list(firms.items()):
            a = people.get(int(key))
            if a and d - firm.setdefault("lastSale", d) >= 14 and a["cash"] < 10:
                del firms[key]
                circuito.note(w, a, "Cierre por falta de liquidez")
    workers = [
        a
        for a in people.values()
        if not (
            a.get("contract")
            or a["titles"]
            or a["employer"]
            or a.get("rents")
            or a["absent"]
        )
        and profile(w, a)["ill"] <= d
        and str(a["id"]) not in firms
        and a["uid"] not in reserved
    ]
    workers.sort(
        key=lambda a: (
            profile(w, a).get("goal") != "Asegurar ingresos",
            a["cash"],
            a["id"],
        )
    )
    owners = [
        a
        for a in people.values()
        if a["titles"]
        and a["cash"] >= 40
        and profile(w, a)["ambition"] > 0.65
        and not a["absent"]
        and profile(w, a)["ill"] <= d
    ]
    if workers and len(firms) < limit:
        for a in sorted(owners, key=lambda a: -profile(w, a)["ambition"]):
            if str(a["id"]) in firms:
                continue
            a["cash"] -= 10
            w["society"]["groups"][w["homes"][a["home"] - 1]["side"]]["cash"] += 10
            firms[str(a["id"])] = dict(sales=0, wages=0, day=d)
            event(
                w,
                "apertura",
                "Inversión de 10 UM en herramientas",
                a["id"],
                a["home"],
                amount=10,
            )
            break
    for key in list(firms):
        u = int(key)
        if u not in people:
            del firms[key]
            continue
        a = people[u]
        if a["absent"] or profile(w, a)["ill"] > d or a["cash"] < 5:
            continue
        for b in workers:
            v = b["id"]
            if b["home"] == a["home"]:
                continue
            p = profile(w, b)
            wage = round(3 + p["skill"] + 0.4 * p["ambition"], 2)
            offer = round(3.2 + profile(w, a)["solidarity"] + p["skill"], 2)
            if wage > offer:
                event(
                    w,
                    "rechazo",
                    f"Solicitud {wage} UM supera oferta {offer}",
                    v,
                    b["home"],
                    peer=u,
                )
                continue
            lab["shifts"].append(dict(day=d, owner=u, worker=v, minutes=0, wage=wage))
            workers.remove(b)
            event(
                w,
                "turno",
                f"C{u} contrata a C{v} por {wage} UM · oferta máxima {offer}",
                u,
                a["home"],
                amount=wage,
                peer=v,
            )
            break


def schedule(w, people):
    lab = w["lab"]
    if w["minute"] == 360:
        contract(w, people)
        circuito.match(w, people)
    if not lab["flags"]["workshops"] or not 420 <= w["minute"] < 720:
        return
    for s in lab.get("shifts", []):
        a = people.get(s["worker"])
        if (
            not a
            or s["day"] != w["day"]
            or s["minutes"] >= 90
            or s["owner"] not in people
        ):
            continue
        if (
            a["absent"]
            or a["careDuty"]
            or a["houseTask"]
            or a["outing"]
            or a["assignment"] not in ("", *households.JOBS)
        ):
            continue
        if "site" in s:
            if circuito.active(w):
                h = w["homes"][s["site"] - 1]
                a.update(assignment=circuito.ACTION, destX=h["x"], destY=h["y"])
        else:
            a.update(assignment=SHIFT, destX=-22, destY=-10)


def account(w, people):
    lab = w["lab"]
    if not lab["flags"]["workshops"]:
        return
    for s in lab.get("shifts", []):
        a, b = people.get(s["owner"]), people.get(s["worker"])
        if "site" in s:
            if a and b and s["day"] == w["day"] and s["minutes"] < 90:
                if (
                    b["action"] == circuito.ACTION
                    and b.get("assignment") == circuito.ACTION
                ):
                    s["minutes"] += 1
                if s["minutes"] == 90 or w["minute"] == 720:
                    circuito.finish(w, s, people)
            continue
        if not a or not b or b["action"] != SHIFT or s["day"] != w["day"]:
            continue
        s["minutes"] += 1
        if s["minutes"] != 90:
            continue
        firm = lab["shops"][str(a["id"])]
        wage = s["wage"]
        sale = 5 if not lab["flags"]["closure"] else 2
        wage = min(wage, a["cash"] + sale)
        firm["lastSale"] = w["day"]
        firm["sales"] += sale
        firm["wages"] += wage
        lab["workIncome"] += sale
        for person, value in [(a, sale - wage), (b, wage)]:
            person["cash"] += value
            person["earnings"] += value
        msg = f"Taller de C{a['id']} · venta externa {sale} UM · pago {wage:.2f} UM a C{b['id']}"
        remember(profile(w, b), w["day"], msg)
        event(w, "taller", msg, a["id"], a["home"], amount=wage, peer=b["id"])
