"""Pruebas de cobertura, conservación y pagos por presencia."""
from unittest import TestCase
from campo import municipal, bonds


class Services(TestCase):
    def setUp(self):
        self.staff = {"Docencia": "C1", "Barrido": "C2", "Recolección": "C3"}
        self.by = {
            f"C{i}": dict(uid=f"C{i}", id=i, age=32, x=0, y=5.5, absent=False,
                          careDuty=False, houseTask=0, outing="", assignment="",
                          action="En camino", cash=1, earnings=0)
            for i in range(1, 5)
        }
        self.w = dict(day=1, minute=421, homes=[], farmers=list(self.by.values()),
                      life={"attendance": {"day": 1, "present": 37}},
                      lab=dict(seed=381, flags={"socialLife": True},
                               socialBook=dict(staff=self.staff, until=8),
                               people={str(i): dict(skill=.5, ill=0) for i in range(1, 5)}),
                      society=dict(state=dict(budget=.04)))

    def test_substitute(self):
        child = dict(action="En la escuela", skill=0)
        self.w["homes"] = [dict(relatives=[child])]
        self.by["C1"]["careDuty"] = True
        municipal.appoint(self.w, self.by, bonds.JOBS)
        self.assertEqual(self.by["C4"]["assignment"], "Enseñando")
        municipal.account(self.w, bonds.JOBS)
        self.assertEqual(self.w["municipal"]["taught"], 0)
        self.by["C1"]["careDuty"] = False
        self.by["C4"].update(assignment="", action="Enseñando")
        self.w["minute"] += 1
        municipal.appoint(self.w, self.by, bonds.JOBS)
        municipal.account(self.w, bonds.JOBS)
        self.assertEqual(self.w["municipal"]["teacher"], "C4")
        self.assertEqual(self.by["C4"]["cash"], 1.02)
        self.assertEqual(child["lastTeacher"], "C4")
        self.assertAlmostEqual(child["skill"], 0.0004 / 300)

    def test_two_steps(self):
        s = municipal.prepare(self.w, self.by)
        z = s["zones"]["Plaza"]
        z["loose"] = s["generated"] = 1
        municipal.appoint(self.w, self.by, bonds.JOBS)
        self.by["C2"]["action"] = "Barriendo"
        municipal.account(self.w, bonds.JOBS)
        self.assertEqual((z["loose"], z["bags"], s["removed"]), (0, 1, 0))
        for a in self.by.values():
            a.update(assignment="", action="En camino")
        self.w["minute"] += 1
        municipal.appoint(self.w, self.by, bonds.JOBS)
        self.by["C3"]["action"] = "Recogiendo residuos"
        municipal.account(self.w, bonds.JOBS)
        self.assertEqual((z["loose"], z["bags"], s["removed"]), (0, 0, 1))
        self.assertAlmostEqual(self.w["society"]["state"]["budget"], 0)
        self.assertAlmostEqual(sum(a["cash"] for a in self.by.values()), 4.04)
