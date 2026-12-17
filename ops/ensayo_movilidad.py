"""Simula una mañana con BESA en una copia de un mundo de medianoche."""

import json
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from campo.live import World


def simulate(source):
    s = json.loads(source.read_bytes())
    if s["minute"] != 0:
        raise ValueError("Se requiere un corte de medianoche")
    s.update(minute=348, tick=s["tick"] + 348)
    s["lab"]["flags"]["mobility"] = True
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "world.json"
        path.write_text(json.dumps(s))
        obj = World(path, regional=True, expand=True, realism=True)
        try:
            for _ in range(407):
                obj.advance(False)
                w = obj.state
                t = w["minute"]
                b = w["lab"]["socialBook"]["mobility"]
                trip = w.get("bus", {})
                drivers = [
                    a["uid"]
                    for a in w["farmers"]
                    if a["action"] == "Conduciendo colectivo"
                ]
                riders = [
                    r["uid"]
                    for h in w["homes"]
                    for r in h["relatives"]
                    if r["action"] == "En ruta escolar"
                ]
                if trip and t >= trip["start"]:
                    assert drivers == [trip["driver"]]
                    assert sorted(riders) == sorted(trip["children"])
                    assert len(riders) + len(trip["adults"]) <= 12
                    assert abs(trip["fares"] + trip["subsidy"] - 0.84) < 1e-6
                if 420 <= t < 720:
                    assert not trip
                if t in (350, 390, 400, 419, 420, 720, 735, 750):
                    fleet = b["fleet"].values()
                    trips = [v for v in b["journeys"] if v["day"] == w["day"]]
                    print(
                        json.dumps(
                            dict(
                                day=w["day"],
                                minute=t,
                                owners=len(fleet),
                                bikes=sum(v["kind"] == "Bicicleta" for v in fleet),
                                distance=round(sum(v["distance"] for v in fleet), 4),
                                trips=len(trips),
                                school=len(riders),
                                driver=len(drivers),
                                fares=round(sum(r["fares"] for r in trips), 2),
                                subsidy=round(sum(r["subsidy"] for r in trips), 2),
                            )
                        ),
                        flush=True,
                    )
        finally:
            obj.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    simulate(parser.parse_args().source)
