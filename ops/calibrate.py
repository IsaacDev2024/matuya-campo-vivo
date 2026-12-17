"""Promedios descriptivos por dominio y unidad, con factores de expansión."""

import csv, math, sys
from collections import defaultdict


def summarize(reader, out):
    groups = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for row in reader:
        key = tuple(
            row[k].strip()
            for k in ("fuente", "periodo", "dominio", "unidad", "indicador")
        )
        w, x = float(row["peso"]), float(row["valor"])
        if not all(key) or not math.isfinite(w + x) or w <= 0 or x < 0:
            raise ValueError("Dato o peso inválido")
        g = groups[key]
        g[0] += 1
        g[1] += w
        g[2] += w * (x > 0)
        g[3] += w * x
    writer = csv.writer(out)
    writer.writerow(
        "fuente periodo dominio unidad indicador n suma_pesos fraccion_positiva media media_positiva".split()
    )
    for k, (n, w, positive, total) in sorted(groups.items()):
        writer.writerow(
            [*k, n, w, positive / w, total / w, total / positive if positive else ""]
        )


if __name__ == "__main__":
    summarize(csv.DictReader(sys.stdin), sys.stdout)
