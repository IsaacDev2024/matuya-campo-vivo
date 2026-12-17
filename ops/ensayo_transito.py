"""Reproduce una jornada parcial o un ejercicio controlado en una copia local."""

from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from tempfile import TemporaryDirectory
import json
from campo.live import World
from campo import transito, movilidad


def exercise(s):
    available = [
        a
        for a in s["farmers"]
        if not a.get("contract")
        and not a.get("absent")
        and a["age"] >= 18
        and s["lab"]["people"][str(a["id"])]["ill"] <= s["day"]
    ]
    driver, client, patient = available[:3]
    for i, a in enumerate((driver, client)):
        a.update(x=-22 + i, y=6.5, energy=65, stress=10, cash=30, indoors=False)
    v = dict(kind="Moto", distance=0.0, fuel=4.0, condition=100, day=s["day"], price=72)
    b = movilidad.book(s)
    b["fleet"][driver["uid"]] = dict(v, owner=driver["uid"], px=-22, py=6.5)
    b["fleet"][patient["uid"]] = dict(v, owner=patient["uid"])
    nurse = s["village"]["contracts"]["Enfermería"]["uid"]
    medic = next(a for a in s["farmers"] if a["uid"] == nurse)
    patient.update(x=medic["x"] + 1, y=medic["y"])
    transito.incident(s, patient, b["fleet"][patient["uid"]], 1, 0)


def simulate(source, controlled):
    s = json.loads(source.read_bytes())
    start = 749 if controlled else 348
    if s["minute"] > start:
        raise ValueError("Se requiere una escena anterior al inicio")
    s.update(tick=s["tick"] + start - s["minute"], minute=start)
    s["lab"]["flags"].update(mobility=True, traffic=True)
    if controlled:
        exercise(s)
    with TemporaryDirectory() as temp:
        p = Path(temp) / "world.json"
        p.write_text(json.dumps(s))
        obj = World(p, regional=True, expand=True, realism=True)
        try:
            for step in range(48 if controlled else 556):
                obj.advance(False)
                w = obj.state
                b = movilidad.book(w)
                s = w["traffic"]
                members = []
                for car in s["cars"]:
                    members.extend([car["driver"], *car["passengers"]])
                    assert len(car["passengers"]) <= (
                        1 if car["kind"] == "Mototaxi" else 10
                    )
                assert len(members) == len(set(members))
                occupied = [p["bay"] for p in s["parked"] if p.get("bay") is not None]
                assert len(occupied) == len(set(occupied))
                if w["minute"] in (
                    350,
                    400,
                    480,
                    540,
                    600,
                    630,
                    720,
                    750,
                    765,
                    780,
                    797,
                    870,
                    900,
                ):
                    print(
                        json.dumps(
                            dict(
                                day=w["day"],
                                minute=w["minute"],
                                controlled=controlled,
                                owners=len(b["fleet"]),
                                parked=len(s["parked"]),
                                wait=s["wait"],
                                counts=Counter(
                                    a["kind"] for a in b.get("trafficLog", [])
                                ),
                            )
                        ),
                        flush=True,
                    )
        finally:
            obj.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--exercise",
        action="store_true",
        help="Introducir una emergencia, una moto y demanda de transporte en la copia",
    )
    args = parser.parse_args()
    simulate(args.source, args.exercise)
