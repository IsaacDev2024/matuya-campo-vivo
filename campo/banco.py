"""Banco de alimentos y registro de faltantes (bandera `sinMagia`).

Regla del modelador (2026-12-19): nada aparece por magia. Cada kilo que una familia come
sale de alguien: su huerta, su despensa, la vereda, la tienda o, como último recurso,
el banco de alimentos. Por ahora el banco cubre todo lo que le piden, pero cada kilo que
entrega viene de fuera del pueblo y queda anotado: esa dependencia es la señal que se
analiza para que el pueblo llegue a sostenerse con su propia producción.

Nadie sabe lo que no percibió:
- El banco solo conoce a las familias que fueron a recoger.
- Si en un hogar nadie puede ir (todos fuera, enfermos o agotados), el banco no se
  entera; el faltante queda en el hogar y solo lo ve el observatorio.
- El gobierno conoce los faltantes por el informe semanal del banco, no por el mundo.

Valores marcados (D): propuesta delegada, funcional mientras el modelador no la revise.
"""

from .evidence import event

EPS = 1e-6
REPORT_DAYS = 7  # el banco informa al gobierno cada semana (D)
KEEP_DAYS = 400  # días de serie diaria que guarda el banco (D)
KEEP_REPORTS = 104  # informes que conserva el gobierno: dos años (D)
MIN_ENERGY = 20  # energía mínima para ir a recoger (igual que las tareas domésticas)


def enabled(w):
    return "lab" in w and w["lab"].get("flags", {}).get("sinMagia", False)


def state(w):
    return w.setdefault(
        "banco",
        dict(
            stock=0.0,
            external=0.0,
            delivered=0.0,
            days=[],
            pending=[],
            nextReport=None,
        ),
    )


def collector(w, h):
    """Adulto del hogar que puede ir al banco hoy, o None."""
    people = w["lab"].get("people", {})
    for a in w["farmers"]:
        if a["home"] != h["id"] or a.get("absent"):
            continue
        if people.get(str(a["id"]), {}).get("ill", 0) > w["day"]:
            continue
        if a.get("energy", 90) < MIN_ENERGY:
            continue
        return a
    return None


def attend(w):
    """Después del cierre del mercado: cada hogar con faltante busca el banco."""
    if not enabled(w):
        return None
    b = state(w)
    day = w["day"]
    row = dict(day=day, need=0.0, missing=0.0, delivered=0.0, external=0.0,
               homes=0, unreached=0, unreachedKg=0.0)
    for h in w["homes"]:
        f = h.get("food")
        if not f or f.get("day") != day:
            continue
        row["need"] += f["need"]
        gap = f["missing"]
        if gap <= EPS:
            continue
        row["missing"] += gap
        a = collector(w, h)
        if a is None:
            row["unreached"] += 1
            row["unreachedKg"] += gap
            event(w, "faltante", f"H{h['id']} sin quien vaya al banco · alimentación {gap:.2f} kg",
                  home=h["id"], amount=gap)
            continue
        if b["stock"] < gap:
            # El banco pide fuera lo que le falta. Hoy siempre llega (decisión del modelador).
            extra = gap - b["stock"]
            b["stock"] += extra
            b["external"] += extra
            row["external"] += extra
        b["stock"] -= gap
        b["delivered"] += gap
        f["bank"] = gap
        f["received"] += gap
        f["missing"] = 0.0
        row["delivered"] += gap
        row["homes"] += 1
        b["pending"].append(dict(day=day, home=h["id"], kg=gap))
        event(w, "faltante", f"C{a['id']} recogió {gap:.2f} kg en el banco de alimentos para H{h['id']}",
              agent=a["id"], home=h["id"], amount=gap)
    b["days"] = [*b["days"][-(KEEP_DAYS - 1):], row]
    report(w, b)
    return row


def report(w, b):
    """Informe semanal del banco. El gobierno solo conoce lo que el banco le cuenta."""
    day = w["day"]
    if b["nextReport"] is None:
        b["nextReport"] = day + REPORT_DAYS
    if day < b["nextReport"]:
        return
    rows = b["pending"]
    b["pending"] = []
    b["nextReport"] = day + REPORT_DAYS
    if not rows:
        return
    entry = dict(
        day=day,
        item="alimentación",
        source="banco de alimentos",
        kg=round(sum(r["kg"] for r in rows), 3),
        homes=len({r["home"] for r in rows}),
        deliveries=len(rows),
        since=min(r["day"] for r in rows),
    )
    from . import gobierno
    if gobierno.enabled(w):
        g = gobierno.state(w)
        g["faltantes"] = [*g.get("faltantes", [])[-(KEEP_REPORTS - 1):], entry]
    event(w, "informe", f"Banco de alimentos informa {entry['kg']:.1f} kg a {entry['homes']} hogares en {REPORT_DAYS} días",
          amount=entry["kg"])


def summary(w, days=30):
    """Autosuficiencia alimentaria de los últimos días: 1 − kg externos / necesidad."""
    rows = w.get("banco", {}).get("days", [])[-days:]
    need = sum(r["need"] for r in rows)
    delivered = sum(r["delivered"] for r in rows)
    return dict(
        days=len(rows),
        needKg=need,
        bankKg=delivered,
        externalKg=sum(r["external"] for r in rows),
        unreachedKg=sum(r["unreachedKg"] for r in rows),
        # Lo que no cubrió el pueblo: lo que trajo el banco y lo que nadie fue a buscar.
        selfSufficiency=1 - (delivered + sum(r["unreachedKg"] for r in rows)) / need if need > EPS else None,
    )
