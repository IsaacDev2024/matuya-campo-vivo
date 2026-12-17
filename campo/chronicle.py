"""Archivo de lectura del pueblo. Nunca rebobina el motor en ejecución."""

import gzip, json, sqlite3
from . import archivo
from .lifecourse import activity
from .families import needs

TIMES = (0, 330, 420, 720, 960, 1080, 1260)
KEEP = {
    "intención realizada", "replanificación",
    "incidente", "remisión", "política",
    "contrato", "nómina", "avería", "presupuesto", "aviso",
    "diálogo",
    "especialidad",
    "convivencia",
    "vocación",
    "desarrollo",
    "cuidado BESA",
    "nacimiento",
    "escolaridad",
    "incorporación",
    "mentoría",
    "cumpleaños",
    "gestación",
    "parentalidad",
    "fallecimiento",
    "herencia",
    "matrimonio",
    "logro",
    "liderazgo",
    "obra",
    "plan",
    "salud",
    "amistad",
    "conflicto",
    "reconciliación",
    "apertura",
    "viaje",
    "retorno",
    "visita",
    "meta",
    "aprendizaje",
    "taller",
    "rechazo",
}


def frame(w):
    return dict(
        w,
        paused=True,
        capacity=300,
        farmers=[
            {
                k: v
                for k, v in a.items()
                if k not in ("last", "seen", "winner", "alternate")
            }
            for a in w["farmers"]
        ],
    )


def pack(data):
    return gzip.compress(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(),
        compresslevel=2,
    )


class Archive:
    def __init__(self, db, days):
        self.db = db
        self.days = days
        self.error = None
        self.started = False
        db.execute(
            "CREATE TABLE IF NOT EXISTS dialogos(clave TEXT PRIMARY KEY,paso INTEGER,dia INTEGER,emisor TEXT,receptor TEXT,datos TEXT)"
        )
        for col in ("emisor", "receptor", "dia"):
            db.execute(
                f"CREATE INDEX IF NOT EXISTS dialogos_{col} ON dialogos({col},paso)"
            )
        db.execute(
            "CREATE TABLE IF NOT EXISTS escenas(paso INTEGER PRIMARY KEY,dia INTEGER,minuto INTEGER,estado BLOB)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS hitos(persona TEXT,paso INTEGER,dia INTEGER,minuto INTEGER,tipo TEXT,detalle TEXT,hogar INTEGER)"
        )
        archivo.setup(db)
        db.execute("CREATE INDEX IF NOT EXISTS hitos_persona ON hitos(persona,paso)")

    def record(self, w):
        l = w["lab"]
        d, t, k = w["day"], w["minute"], w["tick"]
        capture = not self.started or t in TIMES
        events = [e for e in l["outbox"] if e["kind"] in KEEP]
        changes = [
            (
                r["uid"],
                k,
                d,
                t,
                "actividad BESA",
                f"{r['action']} · {r['reason']} · energía {r['energy']:.1f} · hambre {r['hunger']:.1f}",
                h["id"],
            )
            for h in w["homes"]
            for r in h["relatives"]
            if r.get("since") == k
        ]
        if not capture and not events and not changes:
            return
        by = {a["id"]: a["uid"] for a in w["farmers"]}
        entries = changes
        for e in events:
            for uid in {
                e.get("uid") or by.get(e["agent"]),
                by.get(e.get("peer")),
                e.get("resident"),
            } - {None}:
                entries.append((uid, k, d, t, e["kind"], e["text"], e["home"]))
        try:
            with self.db:
                if capture:
                    self.db.execute(
                        "INSERT OR IGNORE INTO escenas VALUES(?,?,?,?)",
                        (k, d, t, pack(frame(w))),
                    )
                if capture and not archivo.enabled():
                    self.db.execute(
                        "DELETE FROM escenas WHERE dia<=?", (d - self.days,)
                    )
                    self.db.execute(
                        "DELETE FROM dialogos WHERE dia<=?", (d - self.days,)
                    )
                self.db.executemany(
                    "INSERT OR IGNORE INTO dialogos VALUES(?,?,?,?,?,?)",
                    (
                        (
                            m["key"],
                            k,
                            d,
                            m["source"],
                            m["target"],
                            json.dumps(m, ensure_ascii=False, separators=(",", ":")),
                        )
                        for e in events
                        if (m := e.get("dialogue"))
                    ),
                )
                if entries:
                    self.db.executemany(
                        "INSERT INTO hitos VALUES(?,?,?,?,?,?,?)", entries
                    )
            self.started = True
            self.error = None
        except sqlite3.Error as exc:
            self.error = str(exc)

    def dialogues(self, uid, k):
        rows = [
            json.loads(r[0])
            for r in self.db.execute(
                "SELECT datos FROM dialogos WHERE (emisor=? OR receptor=?) AND paso<=? ORDER BY paso DESC LIMIT 80",
                (uid, uid, k),
            )
        ]

        return rows if len(rows)==80 else rows + archivo.dialogues(self.db,uid,k,80-len(rows))

    def lookup(self, k):
        row = self.db.execute(
            "SELECT estado FROM escenas WHERE paso=?", (k,)
        ).fetchone()
        return row[0] if row else archivo.scene(self.db,k)

    def index(self):
        return list(
            self.db.execute("SELECT paso,dia,minuto FROM escenas UNION ALL SELECT paso,dia,minuto FROM cortes ORDER BY paso DESC")
        )

    def milestones(self, uid, k):
        return list(
            self.db.execute(
                "SELECT paso,dia,minuto,tipo,detalle,hogar FROM hitos WHERE persona=? AND paso<=? ORDER BY paso DESC,rowid DESC LIMIT 120",
                (uid, k),
            )
        )


def census(w):
    l = w["lab"]
    residents = []
    for h in w["homes"]:
        for r in h["relatives"]:
            residents.append(
                dict(
                    r,
                    home=h["id"],
                    action=r.get("action") or activity(r, w["minute"]),
                    care=needs(r),
                )
            )
    for a in w["farmers"]:
        p = l["people"].get(str(a["id"]), {})
        item = {
            k: a[k]
            for k in (
                "uid",
                "id",
                "role",
                "age",
                "stage",
                "category",
                "sex",
                "home",
                "action",
                "passage",
                "yieldTo",
                "waiting",
                "parents",
                "contract",
                "lastTeacher",
                "school",
                "missed",
                "path",
                "birthday",
                "cash",
                "emotion",
                "careToday",
                "reason",
                "hunger",
                "energy",
                "connection",
            )
            if k in a
        }
        item.update(
            {
                k: p[k]
                for k in (
                    "reputation",
                    "experience",
                    "project",
                    "skill",
                    "goal",
                    "risk",
                    "memories",
                )
                if k in p
            }
        )
        item["partner"] = l["dynamics"]["partners"].get(str(a["id"]))
        residents.append(item)
    book = l.get("socialBook", {})
    staff = {u: job for job, u in book.get("staff", {}).items()}
    if l["flags"].get("socialLife"):
        for a in residents:
            a["socialLife"] = book.get("people", {}).get(a["uid"])
            a["specialty"] = staff.get(a["uid"])
    # Componentes de amistades recíprocas consolidadas.
    available = {a["uid"]: a for a in residents if a.get("socialLife")}
    unseen = set(available)
    circles = []
    while unseen:
        u = min(unseen)
        unseen.remove(u)
        members = [u]
        for v in members:
            for other, x in available[v]["socialLife"]["links"].items():
                if (
                    other in unseen
                    and x["days"] >= 3
                    and available[other]["socialLife"]["links"]
                    .get(v, {})
                    .get("days", 0)
                    >= 3
                ):
                    members.append(other)
                    unseen.remove(other)
        if len(members) >= 3:
            circles.append(members)
    return dict(
        circles=circles,
        socialCounts=book.get("counts", {}),
        staff=book.get("staff", {}),
        tick=w["tick"],
        day=w["day"],
        minute=w["minute"],
        residents=residents,
        registry=w.get("humanRegistry"),
        homes=[
            {
                k: h[k]
                for k in (
                    "id",
                    "name",
                    "rural",
                    "provided",
                    "target",
                    "dueDay",
                    "expectedParents",
                )
                if k in h
            }
            for h in w["homes"]
        ],
        totals={k: l["dynamics"][k] for k in ("births", "deaths", "weddings")},
    )
