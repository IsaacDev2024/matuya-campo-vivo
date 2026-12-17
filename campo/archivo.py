"""Bloques Parquet por día. El catálogo y los datos cambian en la misma transacción."""

import gzip
import hashlib
import json
import os
import sqlite3
import zlib

SOURCES = ("escenas", "dialogos", "traza_besa")


def enabled():
    return os.getenv("CAMPO_PARQUET") == "1"


def setup(db):
    db.execute(
        "CREATE TABLE IF NOT EXISTS frio(dia INTEGER, tipo TEXT, filas INTEGER, sha TEXT, bloque BLOB, PRIMARY KEY(dia,tipo))"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS cortes(paso INTEGER PRIMARY KEY, dia INTEGER, minuto INTEGER, posicion INTEGER)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS interlocutores(uid TEXT,paso INTEGER,dia INTEGER,pos INTEGER)"
    )
    db.execute("CREATE INDEX IF NOT EXISTS hablar ON interlocutores(uid,paso)")
    db.execute("CREATE INDEX IF NOT EXISTS dia_escenas ON escenas(dia)")


def unpack(raw, sha):
    import pyarrow as pa
    import pyarrow.parquet as pq

    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("Bloque histórico dañado")
    return pq.ParquetFile(pa.BufferReader(raw))


def pack(source, cols, rows):
    import pyarrow as pa
    import pyarrow.parquet as pq

    decode = {"escenas": gzip.decompress, "traza_besa": zlib.decompress}.get(source)
    values = list(zip(*rows))
    if decode:
        values[-1] = [decode(v) for v in values[-1]]
    table = pa.table(dict(zip(cols, values)))
    buf = pa.BufferOutputStream()
    pq.write_table(
        table,
        buf,
        compression="zstd",
        compression_level=5,
        row_group_size=1 if source == "escenas" else 512,
        use_dictionary=cols[:-1],
        write_statistics=cols[:-1],
    )
    raw = buf.getvalue().to_pybytes()
    sha = hashlib.sha256(raw).hexdigest()
    if not unpack(raw, sha).read(use_threads=False).equals(table):
        raise ValueError("El bloque recuperado no coincide")
    return sha, raw


def move(db, day):
    # Las tablas de jornadas cerradas solo reciben inserciones. La huella de
    # rowid detecta un vaciado o una nueva entrega mientras se comprime.
    if db.execute("SELECT 1 FROM frio WHERE dia=?", (day,)).fetchone():
        return False
    batches = []
    cuts = []
    people = []
    for name in SOURCES:
        cur = db.execute(
            f"SELECT rowid,* FROM {name} WHERE dia=? ORDER BY rowid", (day,)
        )
        rows = cur.fetchall()
        if not rows:
            continue
        if name == "escenas":
            cuts = [(r[1], day, r[3], i) for i, r in enumerate(rows)]
        if name == "dialogos":
            people = [
                (u, r[2], day, i) for i, r in enumerate(rows) for u in {r[4], r[5]}
            ]
        sha, raw = pack(name, [x[0] for x in cur.description], rows)
        batches.append((name, len(rows), rows[-1][0], sha, raw))
    if not batches:
        return False
    with db:
        db.execute("BEGIN IMMEDIATE")
        for name, n, last, sha, raw in batches:
            if db.execute(
                f"SELECT count(*),max(rowid) FROM {name} WHERE dia=?", (day,)
            ).fetchone() != (n, last):
                raise RuntimeError("Día modificado, reintentar")
            db.execute("INSERT INTO frio VALUES(?,?,?,?,?)", (day, name, n, sha, raw))
            db.execute(f"DELETE FROM {name} WHERE dia=?", (day,))
        db.executemany("INSERT INTO interlocutores VALUES(?,?,?,?)", people)
        db.executemany("INSERT INTO cortes VALUES(?,?,?,?)", cuts)
    return True


def block(db, day, source):
    row = db.execute(
        "SELECT bloque,sha FROM frio WHERE dia=? AND tipo=?", (day, source)
    ).fetchone()
    return unpack(*row) if row else None


def scene(db, tick):
    r = db.execute("SELECT dia,posicion FROM cortes WHERE paso=?", (tick,)).fetchone()
    if not r:
        return None
    t = block(db, r[0], "escenas").read_row_group(r[1], use_threads=False)
    if t["paso"][0].as_py() != tick:
        raise ValueError("Índice de escena inválido")
    return gzip.compress(t["estado"][0].as_py(), compresslevel=1)


def traces(db, day, minute, agent=None, homes=None, metadata=False):
    f = block(db, day, "traza_besa")
    if not f:
        return
    cols = ["agente", "hogar", "inicio"] if metadata else None
    for chunk in f.iter_batches(batch_size=512, columns=cols, use_threads=False):
        import pyarrow.compute as pc

        mask = pc.less_equal(chunk.column("inicio"), minute)
        if agent is not None:
            mask = pc.and_(mask, pc.equal(chunk.column("agente"), agent))
        if homes is not None:
            import pyarrow as pa

            mask = pc.and_(
                mask, pc.is_in(chunk.column("hogar"), value_set=pa.array(list(homes)))
            )
        yield from chunk.filter(mask).to_pylist()


def dialogues(db, uid, tick, limit):
    found = []
    prev = None
    for day, pos in db.execute(
        "SELECT dia,pos FROM interlocutores WHERE uid=? AND paso<=? ORDER BY paso DESC,rowid DESC LIMIT ?",
        (uid, tick, limit),
    ):
        if prev != day:
            data = block(db, day, "dialogos").read(
                columns=["datos"], use_threads=False
            )["datos"]
            prev = day
        found.append(json.loads(data[pos].as_py()))
    return found


def run(path, count):
    from contextlib import closing

    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True, timeout=10)) as db:
        setup(db)
        db.commit()
        recent = max(2, int(os.getenv("CAMPO_HOT_DAYS", "30")))
        end = db.execute("SELECT max(dia) FROM escenas").fetchone()[0]
        if end is None:
            return
        sql = " UNION ".join(
            f"SELECT DISTINCT dia FROM {name} WHERE dia<=?" for name in SOURCES
        )
        days = db.execute(
            sql + " ORDER BY dia LIMIT ?", (*([end - recent] * 3), count)
        ).fetchall()
        for (day,) in days:
            if move(db, day):
                print(
                    "Parquet",
                    day,
                    db.execute(
                        "SELECT sum(filas),sum(length(bloque)) FROM frio WHERE dia=?",
                        (day,),
                    ).fetchone(),
                    flush=True,
                )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--days", type=int, default=2)
    args = parser.parse_args()
    if not enabled() or args.days < 1:
        parser.error("Se requiere CAMPO_PARQUET=1 y días positivos")
    run(args.path, args.days)
