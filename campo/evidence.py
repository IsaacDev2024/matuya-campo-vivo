"""Instrumentación y fuentes. Las semillas no dependen del orden de ejecución."""

from hashlib import blake2s
from random import Random
import json
from pathlib import Path
from datetime import date, timedelta
import calendar

SERIES = json.loads(Path(__file__).with_name("series.json").read_text())


def stream(w, kind, *keys):
    code = str((w["lab"]["seed"], kind, *keys)).encode()
    return Random(int.from_bytes(blake2s(code, digest_size=8).digest(), "big"))


def month(day):
    return (date(2025, 1, 1) + timedelta(days=(day - 1) % 365)).month - 1


def climate(w):
    m = month(w["day"])
    data = SERIES["normal"]
    days = data["days"][m]
    r = stream(w, "climate", w["day"])
    wet = r.random() < days / calendar.monthrange(2025, m + 1)[1]
    rain = 1 + r.expovariate(1 / (data["mm"][m] / days - 1)) if wet else 0
    if w["lab"]["flags"]["drought"]:
        rain *= 0.15
    return dict(rain=round(rain, 2), et=round(r.uniform(3, 6), 2))


def event(w, kind, msg, agent=0, home=0, plot=-1, amount=0, peer=0):
    l = w["lab"]
    row = dict(
        tick=w["tick"],
        day=w["day"],
        minute=w["minute"],
        kind=kind,
        peer=peer,
        agent=agent,
        home=home,
        plot=plot,
        amount=round(amount, 4),
        text=msg,
    )
    l["events"].insert(0, row)
    del l["events"][60:]
    l["outbox"].append(row)
    stats = l["counts"]
    stats[kind] = stats.get(kind, 0) + 1


def profile(w, f):
    key = str(f["id"])
    profiles = w["lab"]["people"]
    if key not in profiles:
        r = stream(w, "person", key)
        profiles[key] = dict(
            **{
                k: round(r.uniform(0.08, 0.92), 2)
                for k in (
                    "risk",
                    "social",
                    "curiosity",
                    "solidarity",
                    "tradition",
                    "ambition",
                    "resilience",
                    "attachment",
                    "duty",
                    "trust",
                )
            },
            plan="",
            dest=[0, 0],
            shift=0,
            planned=0,
            hours=0,
            travel=0,
            help=0,
            skill=0,
            job=r.choice(["Transporte", "Comercio", "Taller"]),
            away=0,
            ill=0,
            contacts=[],
            helpHome=0,
        )
    return profiles[key]
