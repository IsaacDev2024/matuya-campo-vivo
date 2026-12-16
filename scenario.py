# Centro y dimensiones completas.
WALLS = (
    [(0, y, 0.8, 18.4, 0.2, 1.6) for y in (-7.1, 7.1)]
    + [(x, 0, 0.8, 0.2, 14, 1.6) for x in (-9.1, 9.1)]
    + [
        (-4, -2, 0.7, 0.38, 5, 1.4),
        (-5.5, 0.4, 0.7, 3, 0.38, 1.4),
        (4, 2, 0.7, 0.38, 5, 1.4),
        (5.5, -0.4, 0.7, 3, 0.38, 1.4),
        (0, 0, 0.7, 3, 0.4, 1.4),
    ]
)
RAMPS = [(-3, 3, 1), (3, -3, -1)]
START = [(-7, -3), (-6, 4), (7, 3), (6, -4), (-2, -2), (2, 2), (-0.5, 5), (0.5, -5)]


class Map:
    def layout(self):
        return dict(walls=WALLS, ramps=RAMPS)

    def spawn(self, rng):
        return START + rng.uniform(-0.45, 0.45, (8, 2))
