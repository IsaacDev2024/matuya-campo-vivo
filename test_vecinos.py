from unittest import TestCase
from campo.vecinos import exchange


class Sharing(TestCase):
    def setUp(self):
        self.b = dict(people={u: {} for u in "abc"}, events=[], counts={})
        self.w = dict(
            minute=990,
            day=8,
            lab=dict(
                flags=dict(despensas=True, commerce=True, socialLife=True),
                socialBook=dict(people={u: dict(links={}) for u in "abc"}),
            ),
            farmers=[
                dict(id=i, uid=u, solidarity=0.8, age=32)
                for i, u in enumerate("abc", 1)
            ],
            homes=[
                dict(
                    id=i,
                    side=0,
                    members=[i],
                    x=i,
                    y=0,
                    food=dict(need=3),
                    pantry=dict(corn=7.5 if i == 1 else 0),
                )
                for i in (1, 2, 3)
            ],
        )

    def test_rotation(self):
        for day in (8, 9):
            self.w["day"] = day
            exchange(self.w, self.b)
            exchange(self.w, self.b)
        self.assertEqual([h["pantry"]["corn"] for h in self.w["homes"]], [6, 1, 0.5])
        self.assertEqual(len(self.b["events"]), 2)
        self.assertIn("a", self.w["lab"]["socialBook"]["people"]["b"]["links"])

    def test_distance(self):
        self.w["homes"][0]["x"] = 90
        exchange(self.w, self.b)
        self.assertEqual(self.w["neighborhood"]["deliveries"], 0)

    def test_toggle(self):
        self.w["lab"]["flags"]["despensas"] = False
        exchange(self.w, self.b)
        self.assertNotIn("neighborhood", self.w)
