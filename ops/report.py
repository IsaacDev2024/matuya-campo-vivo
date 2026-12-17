"""python ops/report.py < abc.jsonl > comparacion.csv. Solo tríos completos."""

import csv, sys, json, math, statistics
from collections import defaultdict


def report(rows, out):
    runs = defaultdict(dict)
    for row in rows:
        key = (row["seed"], row["mode"])
        if "initial" in row:
            runs[key] = {0: row}
        else:
            runs[key][row["day"]] = row
    writer = csv.writer(out)
    writer.writerow(
        "semilla modo ventanas minutos_por_ventana ambito grupo senales sin_par falsas falsas_verificadas reales observadas sin_verificar sin_datos_observacion mediana_observacion p90_observacion mediana_respuesta p90_respuesta avisos_repetidos visitas_extra perdida_kg".split()
    )

    def stats(xs):
        return (
            [statistics.median(xs), sorted(xs)[math.ceil(0.9 * len(xs)) - 1]]
            if xs
            else ["", ""]
        )

    for s in sorted(set(seed for seed, _ in runs)):
        series = [runs[s, m] for m in "ABC"]
        days = min((max(v, default=0) for v in series))
        if not days:
            continue
        for v in series:
            if not all(day in v for day in range(days + 1)):
                raise ValueError("Serie incompleta")
        if (
            len(
                {
                    (
                        v[0]["sha256"],
                        v[0]["initial"],
                        v[0].get("minutes", 1440),
                        str(sorted(v[0]["flags"].items())),
                    )
                    for v in series
                }
            )
            != 1
        ):
            raise ValueError("Condiciones iniciales distintas")
        cohorts = []
        for v in series:
            cohorts.append(
                {
                    (r["start"], r["i"], r["false"]): r
                    for d in range(1, days + 1)
                    for r in v[d]["incidents"]
                }
            )
        matched = set.intersection(*(set(c) for c in cohorts))
        for m, v, items in zip("ABC", series, cohorts):
            records = {r["id"]: r for d in range(1, days + 1) for r in v[d]["closed"]}
            records.update({r["id"]: r for r in v[days].get("pending", [])})
            buckets = defaultdict(list)
            for k in sorted(matched):
                item = items[k]
                for tag in ("total", "group", "area", "home"):
                    if tag != "total" and tag not in item:
                        continue
                    buckets[tag, item.get(tag, "*")].append(
                        (item, records.get(item["id"], {}))
                    )
            for (tag, group), pairs in buckets.items():
                reals = [r for item, r in pairs if not item["false"]]
                obs = [
                    r["first"] - r["start"] for r in reals if r.get("first") is not None
                ]
                response = [
                    r["end"] - r["start"]
                    for r in reals
                    if r.get("outcome") == "verificada"
                ]

                def count(field):
                    return (
                        round(sum(r[field] for r in reals), 5)
                        if reals and all(field in r for r in reals)
                        else ""
                    )

                writer.writerow(
                    [
                        s,
                        m,
                        days,
                        v[0].get("minutes", 1440),
                        tag,
                        group,
                        len(pairs),
                        len(items) - len(matched) if tag == "total" else "",
                        len(pairs) - len(reals),
                        sum(
                            item["false"] and r.get("outcome") == "falsa"
                            for item, r in pairs
                        ),
                        len(reals),
                        len(obs),
                        len(reals) - len(response),
                        sum("first" not in r for r in reals),
                        *stats(obs),
                        *stats(response),
                        count("duplicates"),
                        count("visits"),
                        count("damage"),
                    ]
                )


if __name__ == "__main__":
    report((json.loads(line) for line in sys.stdin if line.startswith("{")), sys.stdout)
