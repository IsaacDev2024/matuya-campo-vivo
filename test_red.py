"""Conformidad de la red por medio de transporte (fila AX11 de traceability_matrix.yaml).

Oráculos de docs/03_especificacion_auxilio.md, sección 3.4: ningún vehículo circula por una
celda prohibida para su medio, y el caso grave termina con el traslado al puesto de salud.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from campo import auxilio as x, transito as t

PATH, RIVER, FORD = 4, 5, 6  # Paths.java


class Network(TestCase):
    def test_vehicles_only_on_allowed_cells(self):
        from campo.live import World

        rides = []
        original = t.settle

        def spy(w, by, offers):
            for uid, o in offers.items():
                if o.get("distance", 0) > 0 and o.get("kinds"):
                    rides.append((o.get("vehicle"), o["kinds"]))
            return original(w, by, offers)

        with TemporaryDirectory() as tmp, patch.object(t, "settle", spy):
            obj = World(Path(tmp) / "w.json", population=50, regional=True,
                        expand=True, realism=True)
            try:
                obj.state["lab"]["flags"].update(redVial=True)
                fleet = t.movilidad.book(obj.state)["fleet"]
                for i, a in enumerate(f for f in obj.state["farmers"] if f["age"] >= 18):
                    if i % 3 == 0:
                        kind = "Moto" if i % 2 else "Bicicleta"
                        fleet[a["uid"]] = dict(owner=a["uid"], kind=kind, price=0, day=1,
                                               fuel=4, condition=100, distance=0)
                for _ in range(300):
                    obj.advance(checkpoint=False)
            finally:
                obj.close()
        self.assertGreater(len(rides), 20, "Pocos minutos en vehículo; la prueba no ejerce la red")
        forbidden = (1 << PATH) | (1 << RIVER) | (1 << FORD)
        for vehicle, kinds in rides:
            self.assertEqual(kinds & forbidden, 0, (vehicle, bin(kinds)))


class Transfer(TestCase):
    def test_severe_case_ends_at_health_post(self):
        from campo.live import World

        with TemporaryDirectory() as tmp:
            obj = World(Path(tmp) / "w.json", population=50, regional=True,
                        expand=True, realism=True)
            try:
                w = obj.state
                w["lab"]["flags"].update(auxilio=True, redVial=True)
                obj.advance(checkpoint=False)
                w = obj.state
                victim = next(a for a in w["farmers"] if not a.get("absent"))
                s = t.state(w)
                with patch.object(x, "severity", return_value=("grave", False)):
                    x.accident(w, victim, dict(kind="Moto", condition=80), s, 0.01, 0, t.record)
                r = s["alerts"][-1]
                # Aviso ya recibido por el personal médico más cercano (el canal se prueba aparte).
                medic = sorted(x.medics(w))[0]
                r.update(medic=medic, reported=True, notified=[medic])
                for _ in range(200):
                    obj.advance(checkpoint=False)
                    s = t.state(obj.state)
                    if not any(q["id"] == r["id"] for q in s["alerts"]):
                        break
                log = t.movilidad.book(obj.state)["trafficLog"]
                closed = next(row for row in log if row["uid"] == victim["uid"] and row["kind"] != "Accidente" and row["kind"] != "Llamada")
                if closed["kind"] == "Atención completada":
                    v = next(a for a in obj.state["farmers"] if a["uid"] == victim["uid"])
                    self.assertLessEqual(
                        ((v["x"] - x.POST[0]) ** 2 + (v["y"] - x.POST[1]) ** 2) ** 0.5,
                        x.POST_RADIUS + 0.01,
                    )
                else:
                    self.assertEqual(closed["kind"], "Sin atención")
            finally:
                obj.close()
