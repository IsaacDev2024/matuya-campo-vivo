"""Datos de vivienda y composición del hogar, ECV 2025. Solo exporta agregados."""

import csv, zipfile, io, sys, json, hashlib
from pathlib import Path


def rows(p):
    with zipfile.ZipFile(p) as z:
        with z.open(next(k for k in z.namelist() if k.lower().endswith(".csv"))) as f:
            yield from csv.DictReader(
                io.TextIOWrapper(f, encoding="latin1"), delimiter=";"
            )


def aggregate(housing, people):
    area = {}
    for r in rows(housing):
        k = r["DIRECTORIO"]
        if k in area:
            raise ValueError("Vivienda duplicada")
        area[k] = (r["P1_DEPARTAMENTO"], r["CLASE"])
    counts = [0] * 4
    mass = [0.0] * 4
    for r in rows(people):
        if area[r["DIRECTORIO"]] != ("13", "2") or r["P2057"] != "1":
            continue
        age = int(r["P6040"])
        if age < 18:
            continue
        w = float(r["FEX_C"].replace(",", "."))
        if not 0 < w < 1e8:
            raise ValueError("Peso inválido")
        i = sum(age >= x for x in [30, 45, 60])
        counts[i] += 1
        mass[i] += w
    if min(counts) < 30:
        raise ValueError("Celda insuficiente")
    return dict(
        source="DANE ECV 2025 · Bolívar · centros poblados y rural disperso · autorreconocimiento campesino · 18+",
        counts=counts,
        weights=[x / sum(mass) for x in mass],
        bands=["18–29", "30–44", "45–59", "60+"],
        sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in [housing, people]],
    )


if __name__ == "__main__":
    print(json.dumps(aggregate(*map(Path, sys.argv[1:])), ensure_ascii=False, indent=2))
