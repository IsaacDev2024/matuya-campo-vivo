import argparse, json
from pathlib import Path
from arena import Arena
from policies import Scout, Random


def snapshot(env):
    return dict(
        p=env.engine.p.tolist(),
        yaw=env.yaw.tolist(),
        b=env.engine.b.tolist(),
        sight=env.sight,
        lock=env.lock.copy(),
        held=env.held.copy(),
        prep=bool(env.rules.preparing(env.t)),
    )


def run(seed, factories=None, env=None, capture=snapshot):
    env = env or Arena()
    factories = factories or {}
    obs, _ = env.reset(seed=seed)
    bots = {a: factories.get(a, Scout)(seed * 10 + i) for i, a in enumerate(env.agents)}
    frames = [capture(env)] if capture else []
    returns = dict.fromkeys(env.agents, 0)
    seen = rounds = 0
    while env.agents:
        u = {a: bots[a](obs[a]) for a in env.agents}
        active = not env.rules.preparing(env.t)
        obs, r, _, _, _ = env.step(u)
        rounds += active
        seen += int(active and bool(env.sight))
        for a in r:
            returns[a] += float(r[a])
        if capture:
            frames.append(
                dict(
                    capture(env),
                    actions={a: list(map(float, v)) for a, v in u.items()},
                    rewards=r,
                )
            )
    return dict(
        version=1,
        seed=seed,
        layout=env.layout,
        agents=list(bots),
        dt=0.05,
        policies={a: type(b).__name__ for a, b in bots.items()},
        metrics=dict(returns=returns, seen=seen, rounds=rounds),
        frames=frames,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--out", type=Path, default=Path("runs"))
    parser.add_argument("--random-seekers", action="store_true")
    parser.add_argument("--metrics-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for seed in range(args.seed, args.seed + args.count):
        data = run(
            seed,
            {"s0": Random, "s1": Random} if args.random_seekers else {},
            capture=None if args.metrics_only else snapshot,
        )
        file = args.out / f"{seed}.json"
        with file.open("x") as stream:
            json.dump(data, stream)
        print(file, data["metrics"])
