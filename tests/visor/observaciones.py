"""Lee las posiciones de los familiares antes del visor en una partida temporal."""

import csv
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from campo.history import History
from campo.live import World


def inspect(w, previous, rows):
    for home in w["homes"]:
        for r in home["relatives"]:
            uid = r["uid"]
            if r.get("mapX") is None or r["action"] == "En ruta escolar":
                previous.pop(uid, None)
                continue
            point = r["mapX"], r["mapY"]
            old = previous.get(uid)
            previous[uid] = point
            if old is None or old == point:
                continue
            # Una casilla mide 0,5 unidades. También se permite un paso diagonal.
            if r.get("gait") != "En pausa" and max(abs(a-b) for a, b in zip(old, point)) <= .5:
                continue
            hour, minute = divmod(w["minute"], 60)
            rows.writerow([w["tick"], w["day"], f"{hour:02}:{minute:02}", uid,
                           r["action"], r.get("gait"), *old, *point])


def main():
    rows = csv.writer(sys.stdout)
    rows.writerow(["Paso", "Día", "Hora", "Persona", "Actividad", "Marcha",
                   "X anterior", "Y anterior", "X actual", "Y actual"])
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "partida.json"
        world = World(path, population=50, regional=True, expand=True, realism=True, seed=678)
        try:
            world.state["speed"] = 8
            world.history = History(path.with_name("history.sqlite"))
            world.history.save(world.state, "inicio", world.state)
            previous = {}
            for _ in range(1440):
                world.advance()
                assert not world.error
                inspect(world.state, previous, rows)
        finally:
            world.close()


if __name__ == "__main__":
    main()
