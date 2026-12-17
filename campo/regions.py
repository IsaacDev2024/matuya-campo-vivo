"""Expansión única del escenario regional de 50 a 300 agentes."""

from . import families, land

SITES = [
    ("Matuya", 0, 0),
    ("El Cedro", -96, 0),
    ("La Vega", 96, 0),
    ("El Prado", 0, 48),
    ("Los Mangos", -96, 48),
    ("La Esperanza", 96, 48),
]


def expand(w, agro, society):
    if "regions" in w:
        return
    if tuple(len(w[k]) for k in ("farmers", "homes", "plots")) != (50, 20, 45):
        raise ValueError("La expansión requiere 50 agentes, 20 hogares y 45 parcelas")
    w["regions"] = [dict(name=name, x=x, y=y) for name, x, y in SITES]
    for k in ("farmers", "homes", "plots"):
        for obj in w[k]:
            obj["district"] = 0
    for f in w["farmers"]:
        for k in ("last", "seen"):
            if k in f:
                f[k].extend([0] * 225)
    for d, (name, x, y) in enumerate(SITES[1:], 1):
        for h in w["homes"][:20]:
            w["homes"].append(
                dict(
                    id=len(w["homes"]) + 1,
                    name=f"{h['name']} · {name}",
                    x=h["x"] + x,
                    y=h["y"] + y,
                    side=h["side"],
                    shared=0,
                    district=d,
                )
            )
        start = w["serial"]
        for i in range(50):
            side, j = divmod(i, 25)
            h = w["homes"][20 * d + side * 10 + j // 5 * 2 + int(j % 5 >= 3)]
            w["serial"] += 1
            w["farmers"].append(
                dict(
                    id=w["serial"],
                    x=h["x"],
                    y=h["y"],
                    home=h["id"],
                    district=d,
                    community=side,
                    goal=-1,
                )
            )
        counts = [0, 0]
        for i, src in enumerate(w["plots"][:45]):
            side = src["community"]
            j = counts[side]
            counts[side] += 1
            owner = (
                start + side * 25 + j % 9 + 1
                if j < sum(p["community"] == side for p in w["plots"][:45]) - 9
                else 0
            )
            z = dict(
                x=x + src["x"],
                y=y + src["y"],
                community=side,
                owner=owner,
                district=d,
                crop=("rice", "corn", "beans", "yam", "banana")[(i + d) % 5],
                version=1,
                alert=False,
                water=82,
                checks=0,
            )
            agro.plant(z, 30 + (17 * i + 11 * d) % 70)
            w["plots"].append(z)
    land.refresh(w)
    society.members(w)
