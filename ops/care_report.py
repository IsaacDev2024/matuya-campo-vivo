"""Verifica las parejas y escribe agregados sin identificadores individuales."""

import csv, json, math, sys
from pathlib import Path
from statistics import mean, median


def read(path):
    trials = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        seed = row["seed"]
        if seed in trials:
            raise ValueError("Semilla repetida")
        a, b = row["control"], row["treatment"]
        if (
            a["start"] != b["start"]
            or a["tick"] != b["tick"]
            or a["homes"].keys() != b["homes"].keys()
        ):
            raise ValueError("Pareja incompatible")
        if row["steps"] != 915 or len(a["homes"]) != 120 or a["spent"] != 0:
            raise ValueError("Ventana o población distinta")
        trials[seed] = row
    return trials


def report(trials, stream):
    if (
        set(trials) != {381, 382, 383}
        or len({row["source"] for row in trials.values()}) != 1
    ):
        raise ValueError("Faltan semillas o son de partidas distintas")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        "semilla grupo hogares variable media mediana p90 disminuyen aumentan iguales gasto_pueblo_um".split()
    )
    names = dict(
        balance="saldo_um",
        missing="faltante_kg",
        care="cuidado_min",
        stress="estres",
        debt="deuda_um",
    )
    for seed, r in sorted(trials.items()):
        a, b = r["control"]["homes"], r["treatment"]["homes"]
        for g, e in r["effects"].items():
            group = [
                i
                for i, h in a.items()
                if g
                in (
                    "total",
                    "rural" if h["rural"] else "centro",
                    "con títulos" if h["titles"] else "sin títulos",
                )
            ]
            for k, label in names.items():
                deltas = sorted(b[i][k] - a[i][k] for i in group)
                avg = mean(deltas)
                if (
                    not math.isclose(e[k]["mean"], avg, abs_tol=1e-9)
                    or len(group) != e["n"]
                ):
                    raise ValueError("Agregados inconsistentes")
                loss = sum(x < -1e-7 for x in deltas)
                gain = sum(x > 1e-7 for x in deltas)
                writer.writerow(
                    [
                        seed,
                        g,
                        len(group),
                        label,
                        round(avg, 6),
                        round(median(deltas), 6),
                        round(deltas[math.ceil(0.9 * len(deltas)) - 1], 6),
                        loss,
                        gain,
                        len(group) - loss - gain,
                        r["treatment"]["spent"],
                    ]
                )


if __name__ == "__main__":
    trials = read(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        audit = read(Path(sys.argv[2]))
        for seed, r in audit.items():
            if trials[seed]["source"] != r["source"] or any(
                trials[seed][arm]["homes"] != r[arm]["homes"]
                or trials[seed][arm]["spent"] != r[arm]["spent"]
                for arm in ("control", "treatment")
            ):
                raise ValueError(f"Cambios en la repetición {seed}")
    report(trials, sys.stdout)
