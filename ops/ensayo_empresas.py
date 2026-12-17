"""Ensayo en copia privada. La salida normal contiene solo estadísticas agregadas."""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from math import isclose
from campo.live import World


def simulate(source, quick, opening=False):
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world.json"
        s = json.loads(source.read_bytes())
        if s["minute"] != 0:
            raise ValueError("Se requiere un mundo de medianoche")
        if quick or opening:
            s.update(minute=358, tick=s["tick"] + 358)
        s["lab"]["flags"].update(enterprises=True, commerce=True)
        p.write_text(json.dumps(s))
        obj = World(p, regional=True, expand=True, realism=True)
        try:
            while obj.state["minute"] < 1020:
                obj.advance(False)
                w = obj.state
                if w["minute"] not in (362, 840, 900, 1020):
                    continue
                b = w["lab"]["socialBook"]["enterprise"]
                firms = list(b["firms"].values())
                purchases = (
                    [
                        r
                        for h in w["homes"]
                        for r in (h.get("receipt") or {}).get("stores", [])
                    ]
                    if w["minute"] == 1020
                    else []
                )
                if w["minute"] == 1020:
                    for h in w["homes"]:
                        f = h["food"]
                        assert isclose(
                            f["need"],
                            f["garden"]
                            + f["community"]
                            + f["own"]
                            + h["receipt"]["purchased"]
                            + f["missing"],
                            abs_tol=1e-6,
                        )
                    for f in firms:
                        assert isclose(
                            f["stockStart"] + f["bought"],
                            f["spoilage"] + f["sold"] + f["stock"],
                            abs_tol=1e-6,
                        )
                        assert isclose(
                            f["cashStart"] + f["sales"],
                            f["paid"]
                            + f["expenses"]
                            + f["overhead"]
                            + f["tax"]
                            + f["distributed"]
                            + f["cash"],
                            abs_tol=1e-6,
                        )
                    today = (
                        b["days"][0]["rows"]
                        if b["days"] and b["days"][0]["day"] == w["day"]
                        else []
                    )
                    for item, key in (("amount", "sales"), ("qty", "sold")):
                        assert isclose(
                            sum(x[item] for x in purchases),
                            sum(x[key] for x in today),
                            abs_tol=1e-6,
                        )
                print(
                    json.dumps(
                        dict(
                            day=w["day"],
                            minute=w["minute"],
                            seed=w["lab"]["seed"],
                            firms=len(firms),
                            **{
                                k: round(sum(f[k] for f in firms), 5)
                                for k in (
                                    "minutes",
                                    "paid",
                                    "sold",
                                    "sales",
                                    "profit",
                                    "tax",
                                )
                            },
                            clients=sum(
                                bool((h.get("receipt") or {}).get("stores"))
                                for h in w["homes"]
                            )
                            if purchases
                            else 0,
                        )
                    ),
                    flush=True,
                )
                if quick and w["minute"] == 362:
                    w["minute"] = 779
                    w["tick"] += 417
        finally:
            obj.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--opening",
        action="store_true",
        help="Comenzar a las 05:58 y simular cada minuto hasta el cierre",
    )
    mode.add_argument(
        "--quick",
        action="store_true",
        help="Saltar hasta la apertura y del contrato al turno para pruebas mecánicas",
    )
    args = parser.parse_args()
    simulate(args.source, args.quick, args.opening)
