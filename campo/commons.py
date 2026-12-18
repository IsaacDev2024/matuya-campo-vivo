"""Canales compartidos y junta con asistencia física, votación y ejecución."""

from .evidence import event, profile
from . import gobierno


def setup(w):
    l = w["lab"]
    l.update(
        segments=[dict(condition=1, served=0, homes=0) for _ in range(3)],
        board=None,
        repairs=0,
        withoutWater=0,
    )
    for z in w["plots"]:
        z["segment"] = 0 if z["y"] > 16 else 2 if z["y"] < -16 else 1
    for h in w["homes"]:
        h["segment"] = 0 if h["y"] > 9 else 2 if h["y"] < -9 else 1


def propose(w):
    l = w["lab"]
    if l["board"] and l["board"]["state"] == "convocada":
        raise ValueError("Ya hay una convocatoria")
    target = min(range(3), key=lambda i: l["segments"][i]["condition"])
    l["board"] = dict(
        day=w["day"] + int(w["minute"] >= 780),
        state="convocada",
        target=target,
        attendees=[],
        yes=0,
        no=0,
        cost=18,
    )
    event(w, "junta", f"Convocatoria en la plaza · tramo {target + 1}")


def day(w, people):
    l = w["lab"]
    flags = l["flags"]
    t = w["minute"]
    d = w["day"]
    if t == 0 and flags["water"]:
        for i, s in enumerate(l["segments"]):
            s.update(
                condition=max(0.38, s["condition"] - 0.012 * (i + 1)), served=0, homes=0
            )
        # El abastecimiento doméstico precede al agrícola, 20 hogares por turno.
        r = w["rural"]
        from .territorio import service
        supply = min(6, round(service(w,"Acueducto")/12), r["stored"])
        r["stored"] -= supply
        homes = sorted(
            w["homes"],
            key=lambda h: (
                (h["segment"] - d) % 3 if l["policy"] == "turns" else h["segment"],
                (h["id"] + d) % len(w["homes"]),
            ),
        )
        available = supply * 20
        for h in homes:
            s = l["segments"][h["segment"]]
            h["waterOK"] = available > 0 and s["homes"] < round(55 * s["condition"])
            if h["waterOK"]:
                s["homes"] += 1
                available -= 1
        l["withoutWater"] = sum(not h["waterOK"] for h in homes)
        event(
            w,
            "agua",
            f"{l['withoutWater']} hogares sin servicio · {supply} turnos domésticos",
        )
    if not flags["water"] and l["withoutWater"]:
        for h in w["homes"]:
            h["waterOK"] = True
        l["withoutWater"] = 0
    b = l["board"]
    if b and b["state"] == "convocada" and d == b["day"] and t == 839:
        budget = w["society"]["state"]["budget"]
        if len(b["attendees"]) < 12:
            b["state"] = "sin quórum"
        elif b["yes"] <= b["no"]:
            b["state"] = "rechazada"
        elif budget < b["cost"] or not w["society"]["state"]["enabled"] or not gobierno.can(w, "obras", b["cost"]):
            b["state"] = "sin financiación"
        else:
            gov = w["society"]["state"]
            gov["budget"] -= b["cost"]
            gobierno.charge(w, "obras", b["cost"])
            gov["spent"] += b["cost"]
            w["society"]["groups"][b["target"] % 2]["cash"] += b["cost"]
            l["segments"][b["target"]]["condition"] = 1
            l["repairs"] += 1
            b["state"] = "ejecutada"
        if "learning" in b:
            from .aprendizaje import write
            for vote in write(w)["votes"]:
                if vote["tick"]==b["learning"]:
                    vote.update(state=b["state"],yes=b["yes"],no=b["no"],cost=b["cost"] if b["state"]=="ejecutada" else 0)
        event(w, "votación", f"{b['yes']} sí · {b['no']} no · {b['state']}")


def assign(w, people):
    l = w["lab"]
    b = l["board"]
    t = w["minute"]
    if l["flags"]["water"] and l["policy"] != "current":
        r = w["rural"]
        available = min(r["stored"], max(0, r["limit"] - r["used"]))
        queues = [[], [], []]
        for i, z in enumerate(w["plots"]):
            if not z["dry"] or z["crop"] == "empty":
                continue
            z["blocked"] = True
            s = l["segments"][z["segment"]]
            if s["served"] < max(1, round(r["limit"] * s["condition"])):
                queues[z["segment"]].append((z["water"], i))
        for j, q in enumerate(queues):
            s = l["segments"][j]
            cap = max(0, max(1, round(r["limit"] * s["condition"])) - s["served"])
            queues[j] = sorted(q)[:cap][::-1]
        for i in range(available):
            order = [(w["day"] + r["used"] + i + j) % 3 for j in range(3)]
            if l["policy"] == "emergency":
                order.sort(key=lambda j: queues[j][-1][0] if queues[j] else 101)
            q = next((queues[j] for j in order if queues[j]), None)
            if not q:
                break
            w["plots"][q.pop()[1]]["blocked"] = False
    if not b or b["state"] != "convocada" or w["day"] != b["day"] or not 720 <= t < 839:
        return
    for h in w["homes"]:
        delegates = [
            people[i]
            for i in h["members"]
            if not people[i]["absent"] and profile(w, people[i])["ill"] <= w["day"]
        ]
        if not delegates:
            continue
        a = max(delegates, key=lambda a: profile(w, a)["social"])
        if profile(w, a)["social"] > 0.45:
            a.update(
                assignment="En junta",
                destX=(h["id"] % 15 - 7) * 0.8,
                destY=3.1 + (h["id"] // 15 % 4) * 0.5,
            )


def account(w):
    l = w["lab"]
    b = l["board"]
    for a in w["farmers"]:
        if a["effect"] == "water":
            l["segments"][w["plots"][a["focus"]]["segment"]]["served"] += 1
        if a["action"] == "En junta" and b and a["home"] not in b["attendees"]:
            h = w["homes"][a["home"] - 1]
            b["attendees"].append(a["home"])
            vote = (
                not h["waterOK"]
                or h["segment"] == b["target"]
                or profile(w, a)["solidarity"] > 0.55
            )
            b["yes" if vote else "no"] += 1
            reason = (
                "sin servicio"
                if not h["waterOK"]
                else "tramo propio"
                if h["segment"] == b["target"]
                else "solidaridad superior a 0,55"
                if vote
                else "sin beneficio directo y solidaridad hasta 0,55"
            )
            event(
                w,
                "voto",
                ("Sí" if vote else "No") + f" · {reason} · tramo {b['target'] + 1}",
                a["id"],
                a["home"],
            )
