"""Contratos a plazo y turnos públicos. Los guardas BESA confirman la presencia."""

from math import hypot
from .evidence import event, profile, stream
from . import gobierno

# sede, competencia, umbral, centésimas de UM por minuto, resultado
JOBS = {
    "Dirección escolar": (17.5, 8.5, "curiosity", 0.60, 3, "Coordinando clases"),
    "Medicina": (-16, 8, "curiosity", 0.70, 4, "Atendiendo consulta"),
    "Enfermería": (-15, 8, "solidarity", 0.55, 3, "Asistiendo pacientes"),
    "Auxiliar de cuidado": (-17, 8, "duty", 0.45, 2, "Apoyando cuidados"),
    "Comercio": (-6, 8, "social", 0.48, 2, "Administrando mercado"),
    "Tienda": (-5, 8, "social", 0.35, 2, "Abasteciendo tienda"),
    "Transporte": (21.5, 0, "resilience", 0.50, 2, "Transportando mercancía"),
    "Construcción": (1, 8, "duty", 0.50, 3, "Construyendo"),
    "Carpintería": (-21, -8, "duty", 0.42, 2, "Reparando vivienda"),
    "Mecánica": (-22, -8, "resilience", 0.48, 3, "Reparando equipos"),
    "Obras viales": (0, 6.5, "resilience", 0.42, 2, "Manteniendo vía"),
    "Electricidad": (1, 8, "curiosity", 0.54, 3, "Reparando red"),
    "Administración": (1.5, 8, "duty", 0.55, 2, "Gestionando solicitudes"),
    "Reciclaje": (-7, 8, "duty", 0.35, 2, "Clasificando residuos"),
    "Liderazgo comunitario": (9, 8, "solidarity", 0.55, 2, "Organizando comunidad"),
    "Liderazgo religioso": (-6, -14, "tradition", 0.65, 2, "Acompañando comunidad"),
}


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("careers", False)


def recruit(w, people):
    day = w["day"]
    v = w["village"]
    by = {a["uid"]: a for a in people.values()}
    contracts = v["contracts"]
    reserved = set(w["lab"]["socialBook"]["staff"].values())
    for job, c in list(contracts.items()):
        a = by.get(c["uid"])
        if not a or c["uid"] in reserved or day >= c["until"] or a["age"] >= 68:
            if a:
                event(w, "contrato", f"Fin de contrato · {job}", a["id"], a["home"])
            del contracts[job]
        else:
            reserved.add(a["uid"])
    for job, (x, y, trait, threshold, rate, action) in JOBS.items():
        if job in contracts:
            continue
        candidates = []
        for a in by.values():
            if a["uid"] in reserved or not 18 <= a["age"] < 68 or a.get("absent"):
                continue
            p = profile(w, a)
            if (
                p["ill"] > day
                or p[trait] < threshold
                or a.get("employer")
                or a.get("rents")
            ):
                continue
            xp = p.setdefault("career", {}).get(job, 0)
            fit = (
                p[trait]
                + 0.4 * p["skill"]
                + min(0.5, xp / 6000)
                + 0.25 * (not a["titles"])
            )
            distance = hypot(x - a["homeX"], y - a["homeY"])
            noise = stream(w, "vacancy", day, a["uid"], job).uniform(-0.05, 0.05)
            candidates.append(
                (round(fit - 0.012 * distance + noise, 4), a["uid"], a, noise)
            )
        if not candidates:
            continue
        candidates.sort(key=lambda c: (-c[0], c[1]))
        score, uid, a, noise = candidates[0]
        reserved.add(uid)
        contracts[job] = dict(
            uid=uid,
            start=day,
            until=day + 28,
            rate=rate,
            minutes=0,
            score=score,
            trait=trait,
            threshold=threshold,
            noise=round(noise, 4),
            applicants=len(candidates),
            alternate=candidates[1][1] if len(candidates) > 1 else None,
        )
        event(
            w,
            "contrato",
            f"{job} · 28 días · {rate / 100:.2f} UM/min · {score} puntos",
            a["id"],
            a["home"],
        )


def prepare(w, people):
    if not enabled(w):
        for a in people.values():
            a.pop("contract", None)
        v = w["village"]
        v.update(working={}, outreach=False)
        v.pop("rosterDay", None)
        if w["minute"] == 0:
            v.update(shifts={}, paid=0, pension=0, taxes=0, pensioners=[])
        return
    v = w["village"]
    day = w["day"]
    if v.get("rosterDay") != day or w["minute"] == 330:
        recruit(w, people)
        v["rosterDay"] = day
    if w["minute"] == 0:
        v["outreach"] = v["shifts"].get("Administración", 0) >= 60
        v.update(shifts={}, paid=0, pension=0, taxes=0, pensioners=[])
        gov = w["society"]["state"]
        if gov["enabled"]:
            # Con gobierno elegido el patrimonio paga predial anual (campo/gobierno.py).
            for a in [] if gobierno.enabled(w) else people.values():
                tax = min(0.25, round(max(0, a["cash"] - 40) * 0.001, 2))
                a["cash"] -= tax
                gov["budget"] += tax
                v["taxes"] += tax
            for a in sorted(people.values(), key=lambda a: (a["cash"], a["uid"])):
                if a["age"] >= 68 and gov["budget"] >= 0.5 and gobierno.can(w, "cuidado", 0.5):
                    gov["budget"] -= 0.5
                    gobierno.charge(w, "cuidado", 0.5)
                    a["cash"] += 0.5
                    v["pension"] += 0.5
                    v["pensioners"].append(a["uid"])
            event(
                w,
                "presupuesto",
                f"Recaudo {v['taxes']:.2f} · pensiones {v['pension']:.2f} UM",
            )
    assigned = {c["uid"]: name for name, c in v["contracts"].items()}
    for a in people.values():
        a["contract"] = assigned.get(a["uid"], "")


def assign(w, people):
    if not enabled(w):
        return
    v = w["village"]
    t = w["minute"]
    v["working"] = {}
    if not (390 <= t < 720 or 840 <= t < 1020):
        return
    # Relevo de obra cuando la jornada avanza sin presencia del titular.
    build = v["tasks"].get("Construcción")
    if (
        t in (540, 840)
        and build
        and "Construcción" in v["contracts"]
        and w["lab"]["flags"]["infrastructure"]
        and not v["shifts"].get("Construcción")
    ):
        slots = w["lab"]["socialBook"].get("appointments", {}).get("slots", {})
        candidates = [
            a
            for a in people.values()
            if 18 <= a["age"] < 68
            and not any(
                a.get(k)
                for k in (
                    "absent",
                    "contract",
                    "careDuty",
                    "houseTask",
                    "outing",
                    "assignment",
                    "employer",
                )
            )
            and a["uid"] not in w["lab"]["socialBook"]["staff"].values()
            and slots.get(a["uid"], {}).get("status") != "Reservado"
            and profile(w, a)["ill"] <= w["day"]
            and profile(w, a)["duty"] >= JOBS["Construcción"][3]
        ]
        if candidates:
            helper = min(
                candidates,
                key=lambda a: (
                    hypot(a["x"] - build["x"], a["y"] - build["y"])
                    - 4 * profile(w, a)["skill"]
                ),
            )
            build.update(relief=helper["uid"], reliefDay=w["day"])
            event(
                w, "relevo", "Relevo en " + build["name"], helper["id"], helper["home"]
            )
    relief = (
        build.get("relief")
        if build
        and build.get("reliefDay") == w["day"]
        and w["lab"]["flags"]["infrastructure"]
        else None
    )
    for a in people.values():
        job = a.get("contract")
        if relief and job == "Construcción":
            continue
        if a["uid"] == relief and not job:
            job = "Construcción"
        if (
            not job
            or a["absent"]
            or a["careDuty"]
            or a["houseTask"]
            or a["outing"]
            or a["assignment"]
        ):
            continue
        if profile(w, a)["ill"] > w["day"]:
            continue
        x, y, _, _, _, action = JOBS[job]
        task = v["tasks"].get(job) if w["lab"]["flags"]["infrastructure"] else None
        if task:
            gov = w["society"]["state"]
            if not task["work"] and (
                not gov["enabled"]
                or gov["budget"] < (12 if job == "Construcción" else 3)
                or not gobierno.can(w, gobierno.task_item(task), 12 if job == "Construcción" else 3)
            ):
                continue
            x, y = task["x"], task["y"]
        elif job in (
            "Carpintería",
            "Obras viales",
            "Construcción",
            "Electricidad",
            "Mecánica",
        ):
            continue
        if job == "Liderazgo religioso" and w["day"] % 7 not in (0, 6):
            continue
        if job == "Reciclaje" and v["recycled"] >= w.get("municipal", {}).get(
            "removed", 0
        ):
            continue
        if job == "Dirección escolar" and (w["day"] % 7 in (6, 0) or t >= 720):
            continue
        a.update(assignment=action, destX=x, destY=y)


def account(w):
    if not enabled(w):
        return
    v = w["village"]
    by = {a["uid"]: a for a in w["farmers"]}
    gov = w["society"]["state"]
    for job, c in v["contracts"].items():
        task = v["tasks"].get(job, {})
        substitute = task.get("relief") if task.get("reliefDay") == w["day"] else None
        a = by.get(substitute or c["uid"])
        if not a or a["action"] != JOBS[job][-1]:
            continue
        v["working"][job] = a["uid"]
        if substitute:
            task["reliefMinutes"] = task.get("reliefMinutes", 0) + 1
        else:
            c["minutes"] += 1
        v["shifts"][job] = v["shifts"].get(job, 0) + 1
        p = profile(w, a)
        xp = p.setdefault("career", {})
        xp[job] = xp.get(job, 0) + 1
        if xp[job] % 120 == 0:
            p["skill"] = min(1, p["skill"] + 0.002)
        due = v["due"]
        due[a["uid"]] = due.get(a["uid"], 0) + c["rate"]
        if (
            job in ("Liderazgo comunitario", "Liderazgo religioso")
            and w["minute"] % 15 == 0
        ):
            for b in w["farmers"]:
                if not b["indoors"] and hypot(b["x"] - a["x"], b["y"] - a["y"]) <= 3:
                    b["connection"] = min(100, b.get("connection", 50) + 0.4)
        if job == "Reciclaje":
            v["recycled"] = min(w["municipal"]["removed"], v["recycled"] + 1)
        task = v["tasks"].get(job)
        if task:
            from .territorio import repair

            repair(w, job, task, a)
    if w["minute"] == 1020 and gov["enabled"]:
        # Las obligaciones se conservan si no alcanza la tesorería.
        for uid, cents in list(v["due"].items()):
            if uid not in by:
                continue
            a = by[uid]
            item = gobierno.contract_item(a.get("contract"))
            paid = min(int(gobierno.available(w, item, gov["budget"]) * 100), cents)
            if paid <= 0:
                continue
            amount = paid / 100
            gov["budget"] -= amount
            gobierno.charge(w, item, amount)
            a["cash"] += amount
            a["earnings"] += amount
            v["paid"] = round(v["paid"] + amount, 2)
            if paid == cents:
                del v["due"][uid]
            else:
                v["due"][uid] -= paid
            event(
                w,
                "nómina",
                f"{a.get('contract') or 'Contrato'} · {amount:.2f} UM",
                a["id"],
                a["home"],
                amount=amount,
            )
