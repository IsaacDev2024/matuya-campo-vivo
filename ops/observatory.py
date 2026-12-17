"""Construye el resumen publicado de experimentos completos a partir de JSONL."""

from pathlib import Path
import io, csv, json, sys
from statistics import mean, median
from report import report


def build(root):
    base = [
        json.loads(line) for line in (root / "base30.jsonl").read_text().splitlines()
    ]
    meta = base.pop(0)
    if len(base) != 30 or any(
        r["tick"] != meta["tick"] + 1440 * i for i, r in enumerate(base, 1)
    ):
        raise ValueError("Faltan días de referencia")
    rows = []
    for seed in (381, 382, 383):
        for mode in "ABC":
            data = [
                json.loads(line)
                for line in (root / "pareadas" / f"{seed}-{mode}.jsonl")
                .read_text()
                .splitlines()
            ]
            head = data[0]
            if (
                head["sha256"] != meta["sha256"]
                or head["initial"] != meta["tick"]
                or head["mode"] != mode
                or head["seed"] != seed
                or [r["day"] for r in data[1:]] != list(range(1, 8))
            ):
                raise ValueError("Tandas incompletas o incompatibles")
            rows += data
    buf = io.StringIO()
    report(rows, buf)
    totals = [
        r
        for r in csv.DictReader(buf.getvalue().splitlines())
        if r["ambito"] in ("total", "area", "home")
    ]
    return dict(
        snapshot=meta["sha256"],
        base=dict(
            days=len(base),
            harvest=mean(r["harvest"] for r in base),
            wages=mean(r["wages"] for r in base),
            care=median(r["care"][1] for r in base),
        ),
        trials=totals,
    )


if __name__ == "__main__":
    print(
        json.dumps(build(Path(sys.argv[1])), ensure_ascii=False, separators=(",", ":"))
    )
