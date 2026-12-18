"""Copia analítica en Parquet para consultar el historial con DuckDB.

Solo lee history.sqlite y escribe archivos derivados en otra carpeta: no borra
ni cambia filas del historial. Cada tabla de análisis se copia por días
cerrados, con un día de margen (el día en curso y el anterior nunca). Los días se juntan en tramos de TRAMO días;
mientras un tramo está abierto, cada día cerrado va en su propio archivo, y al
cerrarse el tramo esos archivos se reemplazan por uno solo.
"""

import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

TRAMO = 30
BASE = {"sesion": "string", "utc_s": "int64", "paso": "int64", "dia": "int64", "minuto": "int64"}
CRONICA = ("hitos", "jornadas")  # tablas de la crónica con columna dia
ARCHIVO = re.compile(r"^([td])(\d+)\.parquet$")
MUESTRA = 20000


def tablas():
    from .history import TABLES

    return (*TABLES, *CRONICA)


def carpeta(path=None):
    if os.getenv("CAMPO_ANALITICA"):
        return Path(os.environ["CAMPO_ANALITICA"])
    path = Path(path or os.getenv("CAMPO_HISTORY") or Path(os.getenv("CAMPO_STATE", "world.json")).with_name("history.sqlite"))
    return path.with_name("analitica")


def historia(path=None):
    return Path(path or os.getenv("CAMPO_HISTORY") or Path(os.getenv("CAMPO_STATE", "world.json")).with_name("history.sqlite"))


def _q(name):
    return '"' + name.replace('"', '""') + '"'


def inferir(db, tabla):
    """Tipo de cada columna a partir de las filas recientes. Las columnas de SQLite no declaran tipo."""
    tipos = {}
    for _, col, *_ in db.execute(f"PRAGMA table_info({_q(tabla)})"):
        if col in BASE:
            tipos[col] = BASE[col]
            continue
        kinds = {
            r[0]
            for r in db.execute(
                f"SELECT DISTINCT typeof({_q(col)}) FROM (SELECT {_q(col)} FROM {_q(tabla)} ORDER BY rowid DESC LIMIT {MUESTRA})"
            )
        } - {"null"}
        if not kinds or kinds & {"text", "blob"}:
            tipos[col] = "string"
        elif kinds == {"integer"}:
            tipos[col] = "int64"
        else:
            tipos[col] = "float64"
    return tipos


def esquema(db, folder, tabla):
    """El esquema queda fijo en esquema.json para que todos los archivos de la tabla coincidan."""
    path = folder / "esquema.json"
    if path.exists():
        return json.loads(path.read_text())
    tipos = inferir(db, tabla)
    _guardar(path, json.dumps(tipos, indent=1).encode())
    return tipos


def _guardar(path, data):
    tmp = path.with_name("." + path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _columna(valores, tipo):
    import pyarrow as pa

    if tipo == "string":
        return pa.array([None if v is None else v if isinstance(v, str) else str(v) for v in valores], pa.string())
    if tipo == "int64" and any(v is not None and not isinstance(v, int) for v in valores):
        # pyarrow truncaría 2.5 a 2 sin avisar.
        raise TypeError("valor no entero")
    return pa.array(valores, getattr(pa, tipo)())


def indexada(db, tabla):
    """Si algún índice empieza por dia, SQLite filtra por día sin recorrer la tabla."""
    for _, name, *_ in db.execute(f"PRAGMA index_list({_q(tabla)})"):
        cols = db.execute(f"PRAGMA index_info({_q(name)})").fetchall()
        if cols and cols[0][2] == "dia":
            return True
    return False


def _primero(db, tabla, dia):
    """Primer rowid con dia >= `dia`. Las filas se insertan en orden de día: búsqueda binaria por rowid."""
    lo, hi = db.execute(f"SELECT min(rowid), max(rowid) + 1 FROM {_q(tabla)}").fetchone()
    if lo is None:
        return 0
    while lo < hi:
        mid = (lo + hi) // 2
        row = db.execute(
            f"SELECT rowid, dia FROM {_q(tabla)} WHERE rowid >= ? ORDER BY rowid LIMIT 1", (mid,)
        ).fetchone()
        if row is None or row[1] >= dia:
            hi = mid
        else:
            lo = row[0] + 1
    return lo


def filas(db, tabla, cols, desde, hasta):
    sel = f"SELECT {','.join(map(_q, cols))} FROM {_q(tabla)} WHERE dia BETWEEN ? AND ?"
    if indexada(db, tabla):
        return db.execute(sel + " ORDER BY rowid", (desde, hasta)).fetchall()
    lo, hi = _primero(db, tabla, desde), _primero(db, tabla, hasta + 1)
    return db.execute(sel + " AND rowid >= ? AND rowid < ? ORDER BY rowid", (desde, hasta, lo, hi)).fetchall()


def primer_dia(db, tabla):
    if indexada(db, tabla):
        return db.execute(f"SELECT min(dia) FROM {_q(tabla)}").fetchone()[0]
    row = db.execute(f"SELECT dia FROM {_q(tabla)} ORDER BY rowid LIMIT 1").fetchone()
    return row and row[0]


def escribir(db, folder, tabla, tipos, desde, hasta, nombre):
    """Copia las filas de [desde, hasta] a un archivo Parquet, de forma atómica. Devuelve las filas."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    cols = list(tipos)
    rows = filas(db, tabla, cols, desde, hasta)
    valores = list(zip(*rows)) if rows else [()] * len(cols)
    arrays = []
    for i, col in enumerate(cols):
        try:
            arrays.append(_columna(valores[i], tipos[col]))
        except (pa.ArrowInvalid, pa.ArrowTypeError, TypeError, OverflowError):
            # Un entero que pasó a decimal: se amplía el tipo; DuckDB unifica los archivos anteriores.
            if tipos[col] != "int64":
                raise
            tipos[col] = "float64"
            _guardar(folder / "esquema.json", json.dumps(tipos, indent=1).encode())
            arrays.append(_columna(valores[i], "float64"))
    table = pa.table(arrays, names=cols)
    tmp = folder / f".{nombre}.tmp"
    pq.write_table(table, tmp, compression="zstd", compression_level=6)
    os.replace(tmp, folder / nombre)
    return len(rows)


def presentes(folder):
    found = {"t": set(), "d": set()}
    if folder.is_dir():
        for p in folder.iterdir():
            m = ARCHIVO.match(p.name)
            if m:
                found[m[1]].add(int(m[2]))
    return found


def inicio(dia):
    return (dia - 1) // TRAMO * TRAMO + 1


def exportar(path=None, destino=None, limite=60, log=print):
    """Copia los días cerrados que falten. Escribe como máximo `limite` archivos por llamada."""
    path = historia(path)
    base = Path(destino) if destino else carpeta(path)
    base.mkdir(exist_ok=True)
    escritos = 0
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=10)) as db:
        existentes = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        hoy = db.execute("SELECT max(dia) FROM horas").fetchone()[0] if "horas" in existentes else None
        if hoy is None:
            return 0
        # Un día de margen: algunas tablas (jornadas) se completan al empezar el día siguiente.
        cerrado = hoy - 2
        for tabla in tablas():
            if tabla not in existentes:
                continue
            primero = primer_dia(db, tabla)
            if primero is None or primero > cerrado:
                continue
            folder = base / tabla
            folder.mkdir(exist_ok=True)
            tipos = esquema(db, folder, tabla)
            hay = presentes(folder)
            for start in range(inicio(primero), cerrado + 1, TRAMO):
                end = start + TRAMO - 1
                if escritos >= limite:
                    return escritos
                if end <= cerrado:
                    if start not in hay["t"]:
                        n = escribir(db, folder, tabla, tipos, start, end, f"t{start}.parquet")
                        escritos += 1
                        log(f"{tabla} tramo {start}-{end}: {n} filas")
                    for d in [d for d in hay["d"] if start <= d <= end]:
                        (folder / f"d{d}.parquet").unlink(missing_ok=True)
                else:
                    for d in range(start, cerrado + 1):
                        if d not in hay["d"] and escritos < limite:
                            escribir(db, folder, tabla, tipos, d, d, f"d{d}.parquet")
                            escritos += 1
    return escritos


def archivos(folder):
    """Archivos de una tabla sin días repetidos: los tramos completos y los días sueltos que no cubren."""
    hay = presentes(folder)
    dias = sorted(d for d in hay["d"] if inicio(d) not in hay["t"])
    return [folder / f"t{t}.parquet" for t in sorted(hay["t"])] + [folder / f"d{d}.parquet" for d in dias]


def conectar(destino=None, memoria="1GB", hilos=2):
    """Conexión DuckDB con una vista por tabla analítica. Solo lectura de los archivos Parquet."""
    import duckdb

    base = Path(destino) if destino else carpeta()
    con = duckdb.connect()
    con.execute(f"SET threads={int(hilos)}")
    con.execute(f"SET memory_limit='{memoria}'")
    for tabla in tablas():
        files = archivos(base / tabla)
        if files:
            lista = ",".join("'" + str(p).replace("'", "''") + "'" for p in files)
            con.execute(f"CREATE VIEW {_q(tabla)} AS SELECT * FROM read_parquet([{lista}], union_by_name=true)")
    return con


def cobertura(destino=None):
    """Último día cerrado copiado por tabla."""
    base = Path(destino) if destino else carpeta()
    out = {}
    for tabla in tablas():
        hay = presentes(base / tabla)
        fin = [t + TRAMO - 1 for t in hay["t"]] + list(hay["d"])
        if fin:
            out[tabla] = max(fin)
    return out


def main(argv=None):
    import argparse
    import sys

    parser = argparse.ArgumentParser(prog="python -m campo.analitica")
    sub = parser.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("exportar", help="copiar a Parquet los días cerrados que falten")
    e.add_argument("--historia")
    e.add_argument("--destino")
    e.add_argument("--limite", type=int, default=60)
    c = sub.add_parser("consulta", help="ejecutar SQL de DuckDB sobre las vistas")
    c.add_argument("sql")
    c.add_argument("--destino")
    c.add_argument("--csv", action="store_true")
    sub.add_parser("tablas", help="tablas disponibles y último día copiado")
    a = parser.parse_args(argv)
    if a.orden == "exportar":
        n = exportar(a.historia, a.destino, a.limite, log=lambda m: print(m, flush=True))
        print(f"{n} archivos escritos")
    elif a.orden == "tablas":
        for tabla, dia in cobertura().items():
            print(f"{tabla}\thasta el día {dia}")
    else:
        con = conectar(a.destino)
        if a.csv:
            import csv

            cur = con.execute(a.sql)
            w = csv.writer(sys.stdout)
            w.writerow([d[0] for d in cur.description])
            while chunk := cur.fetchmany(10000):
                w.writerows(chunk)
        else:
            con.sql(a.sql).show(max_rows=60)


if __name__ == "__main__":
    main()
