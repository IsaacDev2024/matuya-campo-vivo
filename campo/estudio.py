"""Vista de solo lectura. Los registros futuros no forman parte de un corte."""

import json
import zlib
from . import archivo, biografia, empresas, movilidad, ritmos, pueblo
from collections import Counter
from . import ebdi, aprendizaje, obras, agenda, inmuebles, vivienda, circuito
from .oficios import JOBS
from .evidence import stream
from .memoria import entropy
from .territorio import sector


def timeline(history, w, a):
    tick, day, uid = w["tick"], w["day"], a["uid"]
    rows = []
    if a.get("id"):
        j = history.journal
        blocks = [
            json.loads(zlib.decompress(row[0]))
            for row in j.db.execute(
                "SELECT datos FROM traza_besa WHERE dia=? AND agente=? AND inicio<=? ORDER BY rowid",
                (day, a["id"], w["minute"]),
            )
        ]
        if not blocks:
            blocks=[json.loads(r["datos"]) for r in archivo.traces(j.db,day,w["minute"],agent=a["id"])]
        blocks.extend(
            items for (d, i, _), items in j.pending.items() if d == day and i == a["id"]
        )
        prev = None
        for block in blocks:
            for r in block:
                if (
                    r.get("tick", tick + 1) > tick
                    or not r.get("action")
                    or r.get("uid", uid) != uid
                ):
                    continue
                key = r["action"], r.get("reason"), r.get("focus"), r.get("emotion")
                if (
                    prev == key
                    and not r.get("choice")
                    and not r.get("effect")
                    and not r.get("events")
                ):
                    continue
                prev = key
                rows.append(
                    {
                        k: r[k]
                        for k in (
                            "tick",
                            "minute",
                            "action",
                            "reason",
                            "rule",
                            "emotion",
                            "trigger",
                            "cash",
                            "energy",
                            "pre",
                            "choice",
                            "pressure",
                            "winner",
                            "alternate",
                            "events",
                            "effect",
                            "focus",
                        )
                        if k in r
                    }
                )
    else:
        rows = [
            dict(tick=k, minute=t, action=kind, reason=text)
            for k, t, kind, text in history.archive.db.execute(
                "SELECT paso,minuto,tipo,detalle FROM hitos WHERE persona=? AND dia=? AND paso<=? ORDER BY paso,rowid",
                (uid, day, tick),
            )
        ]
    return sorted(rows, key=lambda r: r["tick"], reverse=True)


def study(w, uid, history):
    v = w.get("village", {})
    l = w["lab"]
    book = l["socialBook"]
    homes = {a["uid"]: a["home"] for a in w["farmers"]}
    by = {a["uid"]: a for a in w["farmers"]}
    for h in w["homes"]:
        for r in h["relatives"]:
            by[r["uid"]] = r
            homes[r["uid"]] = h["id"]
    if not uid:
        uid = next(iter(by))
    if uid not in by:
        raise KeyError(uid)
    a = by[uid]
    h = w["homes"][homes[uid] - 1]
    p = book["people"].get(uid, {})
    profile = l["people"].get(str(a.get("id")), {})
    social = {
        k: p[k]
        for k in (
            "axes",
            "beliefs",
            "intention",
            "quote",
            "forecast",
            "accounts",
            "mood",
            "links",
            "security",
            "samples",
            "sampleDay",
            "episodes",
            "values",
            "mourningUntil",
            "loss",
            "lessons",
        )
        if k in p
    }
    jobs = v.get("contracts", {}) if l["flags"].get("careers") else {}
    special = (
        {u: j for j, u in book["staff"].items()} if l["flags"].get("socialLife") else {}
    )
    roles = {c["uid"]: job for job, c in jobs.items()}

    def status(b):
        u = b["uid"]
        if u in roles or u in special:
            return roles.get(u) or special[u]
        if b["age"] < 18:
            return "Escolar" if b["age"] >= 5 else "Primera infancia"
        if not b.get("id"):
            return "Hogar"
        if b["age"] >= 68 and l["flags"].get("careers"):
            return "Con pensión" if u in v.get("pensioners", []) else "Mayor"
        if b.get("employer"):
            return "Jornal"
        if b.get("titles") or b.get("rents"):
            return "Producción agrícola"
        trait = l["people"].get(str(b["id"]), {})
        if trait.get("planned") == w["day"] and trait.get("plan") in (
            "Transporte",
            "Comercio",
            "Taller",
        ):
            return trait["plan"]
        return "Sin empleo registrado"

    roster = [
        dict(uid=u, home=homes[u], age=b["age"], job=status(b), action=b.get("action"))
        for u, b in by.items()
    ]
    sample = []
    # Una muestra reproducible de hasta dos personas por etapa y zona.
    for rural in (False, True):
        for lo, hi in ((0, 5), (5, 18), (18, 60), (60, 200)):
            pool = sorted(
                r["uid"]
                for r in roster
                if lo <= r["age"] < hi
                and bool(w["homes"][r["home"] - 1]["rural"]) == rural
            )
            sample.extend(
                stream(w, "auditSample", rural, lo).sample(pool, min(2, len(pool)))
            )
    members = [r for r in roster if r["home"] == h["id"]]
    m = w.get("municipal", {})
    zones = m.get("zones", {})
    metrics = dict(v.get("sample", {}))
    metrics.update(
        territorial=entropy([z["loose"] + z["bags"] for z in zones.values()]),
        institutional=entropy(list(v.get("shifts", {}).values())),
    )
    if "sample" not in v:
        metrics = {}
    person = {
        k: a.get(k)
        for k in (
            "uid",
            "id",
            "age",
            "sex",
            "role",
            "action",
            "reason",
            "rule",
            "emotion",
            "energy",
            "hunger",
            "trigger",
            "cash",
            "parents",
            "lastTeacher",
            "passage",
            "since",
        )
    }
    person.update(
        job=status(a),
        social=social,
        diversity=entropy(list(p.get("samples", {}).values())),
        traits={
            k: profile[k]
            for k in (
                "curiosity",
                "skill",
                "solidarity",
                "ambition",
                "risk",
                "tradition",
                "trust",
                "project",
                "career",
                "goal",
                "duty",
                "resilience",
            )
            if k in profile
        },
    )
    return dict(
        version=1,
        day=w["day"],
        minute=w["minute"],
        tick=w["tick"],
        seed=l["seed"],
        flags=l["flags"],
        risk=l.get("risk"),
        learning=aprendizaje.report(w,uid),
        housing=obras.report(w,h["id"]),
        appointments=agenda.report(w,uid,h["id"]),
        pueblo=pueblo.report(w,uid),
        rhythms=ritmos.report(w,uid),
        mobility=movilidad.report(w,uid),
        businesses=empresas.report(w,uid,h["id"]),
        memoryV2=biografia.report(w,p),
        maintenance=circuito.report(w,uid,roster),
        propertyMarket=vivienda.report(w,h,uid),
        buildings=dict(occupied=len(w["homes"]),critical=sum(x.get("condition",100)<60 for x in w["homes"]),
            unfinished=sum(bool(x.get("unfinished")) for x in w["homes"]),
            damage=round(sum(100-x.get("condition",100) for x in w["homes"]),2)),
        cognition=ebdi.report(w, h["id"]) if ebdi.enabled(w) else None,
        roster=roster,
        sample=sample,
        person=person,
        roles=Counter(r["job"] for r in roster),
        family=dict(
            id=h["id"],
            members=members,
            sector=sector(h),
            condition=h.get("condition"),
            wearTotal=h.get("wearTotal",0),restored=h.get("restored",0),
            valuation=vivienda.price(h)/100 if vivienda.enabled(w) else inmuebles.value(h),unfinished=h.get("unfinished",False),
            power=h.get("powerOK"),
            water=h.get("waterOK"),
            care=h.get("provided"),
            target=h.get("target"),
            cash=round(sum(by[r["uid"]].get("cash", 0) for r in members), 2),
        ),
        timeline=timeline(history, w, a),
        milestones=history.archive.milestones(uid, w["tick"]),
        dialogues=history.archive.dialogues(uid, w["tick"]),
        municipal=m,
        territory=dict(
            v,
            contracts=jobs,
            tasks=v.get("tasks", {}) if l["flags"].get("infrastructure") else {},
        )
        if v
        else {},
        metrics=metrics,
        openings=sorted(set(JOBS) - set(jobs)) if l["flags"].get("careers") else [],
        distribution=Counter(b.get("action") or "Sin registro" for b in by.values()),
    )
