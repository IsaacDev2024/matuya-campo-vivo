"""Geometría persistente del pueblo. Los distritos solo organizan el trabajo."""

from math import atan2, ceil
from . import families

PITCH = 5.6
CORE = 5


def ring(radius):
    """Cuatro lados de igual longitud, sin repetir esquinas."""
    for offset in range(-radius, radius - 1):
        x, y = offset + 0.5, radius - 0.5
        for _ in range(4):
            yield round(x * PITCH, 2), round(y * PITCH, 2)
            x, y = y, -x


def fields(count):
    sites = []
    radius = CORE
    while len(sites) < count:
        radius += 1
        cells = list(ring(radius))
        remaining = count - len(sites)
        # Si el anillo queda incompleto, reservar claros en los cuatro lados.
        if remaining < len(cells):
            cells = [cells[i * len(cells) // remaining] for i in range(remaining)]
        sites.extend(cells)
    return sites, radius


def blocks():
    for sign in (-1, 1):
        for y in (-22, -19, 16, 19):
            for x in range(2, 21, 3):
                yield sign * x, y
        for y in (-5, -2, 2, 5):
            for x in range(11, 27, 3):
                if y == 2 and x in (14, 17):
                    continue
                yield sign * x, y
        for x in range(2, 12, 3):
            yield sign * x, -11


def bearing(point):
    return atan2(point[1], point[0])


def layout(w):
    if "town" in w:
        return
    homes = w["homes"]
    if len(homes) != 120 or len(w["plots"]) != 270:
        raise ValueError("El pueblo requiere 120 hogares y 270 parcelas")
    urban = sorted(blocks(), key=bearing)
    sites, radius = fields(len(w["plots"]) + len(homes) - len(urban))
    sites.sort(key=bearing)
    for group in range(6):
        lots = sites[group * 47 : (group + 1) * 47]
        rural = [lots.pop(35), lots.pop(11)]
        for z, (x, y) in zip(
            w["plots"][group * 45 : (group + 1) * 45], lots, strict=True
        ):
            z.update(x=x, y=y)
        addresses = urban[18 * group : 18 * (group + 1)] + rural
        for h, (x, y) in zip(
            homes[group * 20 : (group + 1) * 20], addresses, strict=True
        ):
            name = h["name"].split(" · ")[0]
            h.update(x=x, y=y, rural=(x, y) in rural, name=f"{name} · H{h['id']}")
    families.refresh(w)
    for f in w["farmers"]:
        i = f.get("focus", -1)
        site = (
            w["plots"][i]
            if 0 <= i < len(w["plots"]) and not f.get("indoors")
            else homes[f["home"] - 1]
        )
        f.update(x=site["x"], y=site["y"])
    w["regions"] = [dict(name="Matuya", x=0, y=0)]
    w["town"] = dict(
        half=ceil((radius + 1) * PITCH), pitch=PITCH, rings=radius, core=CORE
    )
