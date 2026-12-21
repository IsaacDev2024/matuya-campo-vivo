import unittest

from campo import livelihoods


class Despensa(unittest.TestCase):
    def test_share_gives_a_product_the_other_pantry_never_had(self):
        # Regresión del día 1081: la leche de la granja no existía en la despensa vecina.
        people = {"1": dict(solidarity=0.9, contacts=[2]), "2": dict(solidarity=0.1, contacts=[])}
        w = dict(
            tick=1, day=1, minute=540,
            farmers=[dict(id=1, home=1), dict(id=2, home=2)],
            homes=[
                dict(id=1, members=[1], food=dict(need=1, missing=0), reserveDays=1, pantry={"milk": 5.0}),
                dict(id=2, members=[2], food=dict(need=1, missing=2), reserveDays=1, pantry={"yam": 0.0}),
            ],
            lab=dict(flags=dict(commerce=True), people=people, economics=dict(shared=0),
                     events=[], outbox=[], counts={}),
        )
        livelihoods.share(w)
        self.assertEqual(w["homes"][1]["pantry"]["milk"], 1)
        self.assertEqual(w["homes"][0]["pantry"]["milk"], 4.0)


if __name__ == "__main__":
    unittest.main()
