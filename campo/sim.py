"""Recorridos pareados con alertas sintéticas y decisiones BESA."""

import json, math, random, subprocess, os, statistics
from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(
    os.environ.get("MATUYA", ROOT / "web/matuya.json")
)


@contextmanager
def besa():
    with subprocess.Popen(
        ["bash", str(ROOT / "campo/besa.sh")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:

        def decide(**obs):
            print(json.dumps(obs), file=proc.stdin, flush=True)
            for line in proc.stdout:
                if line.startswith("ZONE "):
                    return int(line.split()[1])
            raise RuntimeError("BESA no devolvió una zona")

        try:
            yield decide
        finally:
            proc.stdin.close()
            proc.wait(timeout=8)


def scenario(seed, zones):
    rng = random.Random(seed)
    hidden = set(rng.sample(range(len(zones)), 3))
    alerts = [rng.random() < (0.75 if j in hidden else 0.2) for j in range(len(zones))]
    return hidden, alerts


def play(zones, seed, share, decide):
    hidden, alerts = scenario(seed, zones)
    centers = [tuple(map(statistics.mean, zip(*z["polygon"]))) for z in zones]
    positions = [0, len(zones) - 1]
    visited, found = set(), set()
    path = []
    distance = 0
    for turn in range(5):
        for i in range(2):
            scores = [
                int(alerts[j]) - math.dist(centers[positions[i]], p) / 3000
                for j, p in enumerate(centers)
            ]
            choice = decide(
                id=i, turn=turn, score=scores, reported=sorted(visited) if share else []
            )
            assert 0 <= choice < len(zones) and (not share or choice not in visited)
            distance += math.dist(centers[positions[i]], centers[choice])
            positions[i] = choice
            visited.add(choice)
            if choice in hidden:
                found.add(choice)
            path.append(
                dict(
                    agent=i,
                    zone=choice,
                    hit=choice in hidden,
                    found=len(found),
                    coverage=len(visited),
                    distance=round(distance),
                )
            )
    return dict(
        seed=seed,
        share=share,
        alerts=alerts,
        path=path,
        found=len(found),
        coverage=len(visited),
        distance=round(distance),
    )


def main():
    zones = [
        dict(id=z["id"], polygon=z["polygon"])
        for z in json.loads(SOURCE.read_text())["zones"]
    ]
    with besa() as decide:
        runs = [
            [play(zones, s, share, decide) for share in (False, True)]
            for s in range(100)
        ]
    for i in range(2):
        print(
            ["Individual", "Cooperativo"][i],
            {
                k: statistics.mean(r[i][k] for r in runs)
                for k in ("found", "coverage", "distance")
            },
        )
    target = ROOT / "web/campo.json"
    target.write_text(json.dumps(dict(zones=zones, runs=runs), separators=(",", ":")))


if __name__ == "__main__":
    main()
