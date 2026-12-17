"""Diario de transiciones BESA. Acceso bajo el bloqueo de World."""

from collections import defaultdict, Counter
import json
import os
import sqlite3
import zlib
from . import archivo

TERMS = "total prioridad ocupación recencia distancia continuidad localidad vínculo mercado curiosidad deber propiedad urgencia familia permiso".split()


def fields(src, names):
    return {
        k: round(src[k], 4) if isinstance(src[k], float) else src[k]
        for k in names.split()
        if k in src
    }


def scores(values):
    return {k: round(v, 5) for k, v in zip(TERMS, values or []) if v or k == "total"}


class Journal:
    def __init__(self, db, run):
        self.db, self.run = db, run
        self.days = max(1, int(os.getenv("CAMPO_TRACE_DAYS", "90")))
        self.last = {}
        self.pending = defaultdict(list)
        self.error = None
        self.totals = {}
        db.execute(
            "CREATE TABLE IF NOT EXISTS jornadas(agente INTEGER, dia INTEGER, detalle TEXT, PRIMARY KEY(agente,dia))"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS traza_besa(dia INTEGER, agente INTEGER, hogar INTEGER, inicio INTEGER, sesion TEXT, datos BLOB)"
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS traza_besa_dh ON traza_besa(dia,hogar,inicio)"
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS traza_besa_da ON traza_besa(dia,agente,inicio)"
        )

    def record(self, w, before):
        lab = w["lab"]
        t, d = w["minute"], w["day"]
        events = defaultdict(list)

        def add(u, v, kind, msg, amount=0, plot=-1, home=0):
            item = dict(kind=kind, text=msg, amount=amount, plot=plot, actor=u, peer=v)
            if u in before and home and before[u]["home"] != home:
                self.pending[d, 0, home].append(
                    dict(minute=t, tick=w["tick"], events=[item])
                )
            if not u:
                self.pending[d, 0, home].append(
                    dict(minute=t, tick=w["tick"], events=[item])
                )
            else:
                events[u].append(item)
                if v and v != u:
                    events[v].append(item)

        for e in lab["outbox"]:
            add(
                e["agent"],
                e.get("peer", 0),
                e["kind"],
                e["text"],
                e["amount"],
                e["plot"],
                e["home"],
            )
        for u, v, x, y in lab.get("meetings", []):
            add(u, v, "encuentro", f"C{u} · {x} / C{v} · {y}")
        from .land import WAGE

        for a in w["farmers"]:
            u = a["id"]
            if a["paidDay"] == d and before[u]["paidDay"] != d:
                add(
                    a["employer"],
                    u,
                    "jornal",
                    f"C{a['employer']} pagó {WAGE} UM a C{u}",
                    WAGE,
                    a["focus"],
                )
        prior_states = self.last.copy()
        for a in w["farmers"]:
            u, h = a["id"], a["home"]
            sig = (
                h,
                a["action"],
                a.get("task"),
                a["reason"],
                a["focus"],
                a["emotion"],
                a["trigger"],
                a["employer"],
                a["titles"],
                round(a["cash"], 4),
                a.get("reports"),
                a.get("assignment"),
                a.get("helpHome"),
                a.get("stranded"),
                a.get("passage"),
                a.get("yieldTo"),
                a.get("rule"),
                a.get("passes"),
            )
            self.last[u] = sig
        for a in w["farmers"]:
            u, h = a["id"], a["home"]
            old = before[u]
            sig = self.last[u]
            prior = prior_states.get(u)
            if (d, u) not in self.totals:
                r = self.db.execute(
                    "SELECT detalle FROM jornadas WHERE agente=? AND dia=?", (u, d)
                ).fetchone()
                totals = (
                    json.loads(r[0])
                    if r
                    else dict(actions={}, peers={}, effects={}, first=t)
                )
                for k in ("actions", "peers", "effects"):
                    totals[k] = Counter(totals[k])
                self.totals[d, u] = totals
            totals = self.totals[d, u]
            totals.update(last=t, home=h, cash=round(a["cash"], 3))
            totals["actions"][a["action"]] += 1
            if a.get("effect"):
                totals["effects"][a["effect"]] += 1
            for e in events.get(u, ()):
                if e["peer"]:
                    other = e["peer"] if e["actor"] == u else e["actor"]
                    totals["peers"][str(other)] += 1
            if (
                prior == sig
                and t % 60
                and not a.get("choice")
                and not a.get("effect")
                and u not in events
                and not (a["focus"] >= 0 and old.get("goal") == -1)
            ):
                continue
            p = lab["people"].get(str(u), {})
            row = fields(
                a,
                "action task reason rule focus effect emotion trigger emergency stranded passage yieldTo waiting pressure choice alternatives runnerUp energy hunger motivation connection stress joy cash x y careToday domesticToday age role uid category stage sex birthday parents contract lastTeacher school missed path titles employer helpHome",
            )
            row.update(
                minute=t,
                tick=w["tick"],
                events=events.pop(u, []),
                mode=lab["mode"],
                seed=lab["seed"],
                leader=lab.get("leader"),
                family=fields(
                    w["homes"][h - 1],
                    "name level target provided waterOK rural relatives",
                )
                if not prior
                or t % 60 == 0
                or prior[0] != h
                or not self.pending[d, u, h]
                else None,
                policy=lab["policy"],
                flags=[k for k, v in lab["flags"].items() if v],
                pre=fields(
                    old,
                    "energy hunger motivation stress connection cash careDuty houseTask assignment outing reports sources passes friction absent",
                ),
                profile=fields(
                    p,
                    "skill trust risk duty curiosity social resilience ambition attachment solidarity goal plan planned away ill episodes project experience memories reputation",
                ),
                winner=scores(a.get("winner")),
                alternate=scores(a.get("alternate")),
            )
            self.pending[d, u, h].append(row)
        for u in self.last.keys() - before.keys():
            self.pending[d, u, self.last[u][0]].append(
                dict(minute=t, tick=w["tick"], exit=True, events=events.pop(u, []))
            )
            del self.last[u]
        for u, items in events.items():
            self.pending[d, u, 0].append(dict(minute=t, tick=w["tick"], events=items))

    def flush(self, day):
        if not self.pending:
            return
        try:
            with self.db:
                self.db.executemany(
                    "INSERT OR REPLACE INTO jornadas VALUES (?,?,?)",
                    (
                        (i, d, json.dumps(r, ensure_ascii=False, separators=(",", ":")))
                        for (d, i), r in self.totals.items()
                    ),
                )
                self.db.executemany(
                    "INSERT INTO traza_besa VALUES(?,?,?,?,?,?)",
                    (
                        (
                            *key,
                            rows[0]["minute"],
                            self.run,
                            zlib.compress(
                                json.dumps(
                                    rows, ensure_ascii=False, separators=(",", ":")
                                ).encode(),
                                3,
                            ),
                        )
                        for key, rows in self.pending.items()
                    ),
                )
                if not archivo.enabled():
                    self.db.execute("DELETE FROM traza_besa WHERE dia<=?", (day-self.days,))
            self.totals = {key: v for key, v in self.totals.items() if key[0] >= day}
            self.pending.clear()
            self.error = None
        except sqlite3.Error as e:
            self.error = str(e)

    def report(self, w, d, t, u, home=0):
        # Sólo cargar los bloques del hogar y las residencias de la persona elegida.
        db = self.db
        params = (d, t)
        roster = {}
        homes = set()

        def member(i, h):
            if i and h:
                roster[i] = h
                if i == u:
                    homes.add(h)

        for i, h in db.execute(
            "SELECT agente,hogar FROM traza_besa WHERE dia=? AND inicio<=? ORDER BY inicio,rowid",
            params,
        ):
            member(i, h)
        if not roster:
            for r in sorted(archivo.traces(db,d,t,metadata=True),key=lambda x:x["inicio"]):
                member(r["agente"],r["hogar"])
        for (day, i, h), items in self.pending.items():
            if day == d and items[0]["minute"] <= t:
                member(i, h)
        detailed = bool(roster)
        rows = []

        def query(sql, args):
            c = db.execute(sql, args)
            return [dict(zip([k[0] for k in c.description], r)) for r in c]

        daily = query("SELECT * FROM personas WHERE dia=? AND minuto<=?", params)
        if not detailed:
            for r in daily:
                member(r["agente"], r["hogar"])
        if not u and roster:
            u = next((i for i, h in roster.items() if h == home), min(roster))
        home = home or roster.get(u, 0)
        homes.update([home, 0])

        def collect(i, h, session, items):
            for r in items:
                if r["minute"] <= t:
                    rows.append(dict(r, id=i, home=h, session=session))

        for h in homes:
            for i, session, blob in db.execute(
                "SELECT agente,sesion,datos FROM traza_besa WHERE dia=? AND inicio<=? AND hogar=? ORDER BY rowid",
                (*params, h),
            ):
                collect(i, h, session, json.loads(zlib.decompress(blob)))
        if not rows:
            for r in archivo.traces(db,d,t,homes=homes):
                collect(r["agente"],r["hogar"],r["sesion"],json.loads(r["datos"]))
        for (day, i, h), items in self.pending.items():
            if day == d and h in homes:
                collect(i, h, self.run, items)
        rows.sort(key=lambda r: r["tick"])
        macro = {}
        if daily:
            for field in ("saldo_um", "energia", "hambre", "cuidado_min"):
                macro[field] = sum(float(r[field]) for r in daily) / len(daily)
        ids = {i for i, h in roster.items() if h in homes} | {u}
        legacy = [
            r
            for r in query(
                "SELECT * FROM decisiones WHERE dia=? AND minuto<=? ORDER BY paso",
                params,
            )
            if r["agente"] in ids or r["hogar"] == home
        ]
        return dict(
            version=1,
            trajectory=[
                dict(day=day, **json.loads(detail))
                for day, detail in db.execute(
                    "SELECT dia,detalle FROM jornadas WHERE agente=? AND dia<? ORDER BY dia DESC LIMIT 90",
                    (u, d),
                )
            ],
            macro=macro,
            day=d,
            minute=t,
            id=u,
            home=home,
            roster=roster,
            rows=rows,
            daily=[r for r in daily if r["agente"] in ids],
            households=[
                r
                for r in query(
                    "SELECT * FROM hogares WHERE dia=? AND minuto<=?", params
                )
                if r["hogar"] in homes
            ],
            emotions=[
                r
                for r in query(
                    "SELECT * FROM emociones WHERE dia=? AND minuto<=?", params
                )
                if r["agente"] in ids
            ],
            decisions=legacy,
            now=[w["day"], w["minute"]],
            retention=self.days,
            error=self.error,
        )
