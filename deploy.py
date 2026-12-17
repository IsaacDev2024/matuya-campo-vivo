"""Un proceso por mundo y varias conexiones HTTP concurrentes."""

import gzip, json
from pathlib import Path
import os
import signal
import uuid
import time
from campo.metrics import Monitor
from campo import chronicle
import threading

from flask import Flask, jsonify, redirect, request, Response
from waitress import create_server

from campo.live import World
from campo.history import History, TABLES


def application(world, clock, monitor=None):
    app = Flask(__name__, static_folder="web", static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = 4096

    @app.get("/")
    def index():
        return redirect("/campo.html")

    @app.get("/policy")
    def policy():
        path = Path("/results/care.jsonl")
        rows = []
        if path.is_file():
            for line in path.read_text().splitlines():
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                rows.append(
                    dict(
                        seed=record["seed"],
                        steps=record["steps"],
                        effects=record["effects"],
                        spent=record["treatment"]["spent"],
                        start=record["control"]["start"],
                    )
                )
        return jsonify(rows), 200, {"Cache-Control": "private, no-store"}

    @app.get("/metrics")
    def metrics():
        sample = monitor.latest if monitor else None
        if not sample or time.monotonic() - sample["sampled"] > 15:
            return (
                jsonify(error="Sin muestra reciente"),
                503,
                {"Cache-Control": "no-store"},
            )
        return (
            jsonify({k: v for k, v in sample.items() if k != "sampled"}),
            200,
            {"Cache-Control": "private, no-store"},
        )

    @app.get("/healthz")
    def health():
        w = world.state
        ok = clock.is_alive() and world.bridge.proc.poll() is None and not world.error
        return jsonify(
            ok=ok,
            farmers=len(w["farmers"]),
            registry=w.get("humanRegistry"),
            tick=w["tick"],
            paused=w["paused"],
            historyError=(
                world.history.error
                or world.history.journal.error
                or world.history.archive.error
            )
            if world.history
            else None,
            error=world.error,
        ), 200 if ok else 503

    instance = uuid.uuid4().hex
    cache = {}

    @app.get("/history/<table>.csv")
    def history(table):
        if table not in TABLES or world.history is None:
            return jsonify(error="Serie no disponible"), 404
        end = request.args.get("hasta", world.state["day"], type=int)
        start = request.args.get("desde", max(1, end - 29), type=int)
        if not 1 <= start <= end <= world.state["day"] or end - start >= 366:
            return jsonify(error="Elige un intervalo de hasta 366 días simulados"), 400
        return Response(
            world.history.export(table, start, end),
            content_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="{table}-{start}-{end}.csv"',
                "Cache-Control": "private, no-store",
            },
        )

    @app.get("/biography")
    def biography():
        with world.lock:
            w = world.state
            if not world.history or "lab" not in w:
                return jsonify(error="Diario no disponible"), 404
            try:
                d = int(request.args.get("day", w["day"]))
                t = int(request.args.get("minute", 1439))
                u = int(request.args.get("id", 0))
                h = int(request.args.get("home", 0))
                if not (
                    1 <= d <= w["day"]
                    and 0 <= t < 1440
                    and 0 <= u <= 10000000
                    and 0 <= h <= 10000000
                ):
                    raise ValueError()
            except ValueError:
                return jsonify(error="Consulta inválida"), 400
            data = world.history.journal.report(
                w, d, min(t, w["minute"]) if d == w["day"] else t, u, h
            )
        body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        headers = {"Cache-Control": "private, no-store", "Vary": "Accept-Encoding"}
        if request.accept_encodings["gzip"]:
            headers["Content-Encoding"] = "gzip"
            body = gzip.compress(body, compresslevel=3)
        return Response(body, mimetype="application/json", headers=headers)

    @app.get("/census")
    @app.get("/frozen")
    def census():
        frozen = request.path == "/frozen"
        try:
            k = int(request.args["tick"]) if "tick" in request.args else None
            if k is not None and not 0 <= k < 2**62 or frozen and k is None:
                raise ValueError
        except ValueError:
            return jsonify(error="Paso inválido"), 400
        with world.lock:
            if not world.history or "lab" not in world.state:
                return jsonify(error="Archivo no disponible"), 404
            archive = world.history.archive
            if k is not None:
                blob = archive.lookup(k)
                if not blob:
                    return jsonify(error="Corte fuera del archivo"), 404
            else:
                data = chronicle.census(world.state)
            if not frozen:
                frames = archive.index()
        if not frozen:
            if k is not None:
                data = chronicle.census(json.loads(gzip.decompress(blob)))
            data["frames"] = frames
            blob = chronicle.pack(data)
        headers = {"Cache-Control": "private, no-store", "Vary": "Accept-Encoding"}
        if request.accept_encodings["gzip"]:
            headers["Content-Encoding"] = "gzip"
        else:
            blob = gzip.decompress(blob)
        return Response(blob, mimetype="application/json", headers=headers)

    @app.get("/replay/example")
    def replay_example():
        example = world.path.with_name("plaza-385.json.gz")
        if not example.is_file():
            return jsonify(error="Ejemplo no instalado"), 404
        data = example.read_bytes()
        headers = {"Cache-Control": "private, no-store", "Vary": "Accept-Encoding"}
        if request.accept_encodings["gzip"]:
            headers["Content-Encoding"] = "gzip"
        else:
            data = gzip.decompress(data)
        return Response(data, mimetype="application/json", headers=headers)

    @app.get("/replay")
    def replay():
        from campo.replay import clip

        headers = {"Cache-Control": "private, no-store", "Vary": "Accept-Encoding"}
        with world.lock:
            store = getattr(world.history, "replay", None)
            if not store:
                return jsonify(error="Registro no disponible"), 404
            now = world.state["tick"]
            if not request.args:
                catalog = store.index(now)
                catalog["example"] = hasattr(world,"path") and world.path.with_name("plaza-385.json.gz").is_file()
                return jsonify(catalog), 200, headers
            try:
                start, end = (int(request.args[k]) for k in ("start", "end"))
                if not 0 <= start <= end <= now or end-start > 120:
                    raise ValueError
            except (ValueError, KeyError):
                return jsonify(error="Intervalo inválido, máximo 121 minutos"), 400
            recording = store.read(start, end)
        if not recording:
            return jsonify(error="Hay minutos sin registro en este intervalo"), 404
        raw = clip(recording)
        if request.accept_encodings["gzip"]:
            raw = gzip.compress(raw, compresslevel=2, mtime=0)
            headers["Content-Encoding"] = "gzip"
        return Response(raw, mimetype="application/json", headers=headers)

    @app.get("/study")
    def study():
        from campo.estudio import study as report
        uid = request.args.get("uid","")
        k = request.args.get("tick", "")
        if k and (not k.isascii() or not k.isdigit() or len(k)>16):
            return jsonify(error="Paso inválido"),400
        with world.lock:
            if not world.history or "lab" not in world.state:
                return jsonify(error="Archivo no disponible"),404
            archive = world.history.archive
            blob = archive.lookup(int(k)) if k else None
            if k and not blob:
                return jsonify(error="Corte no disponible"),404
        old = json.loads(gzip.decompress(blob)) if blob else None
        with world.lock:
            try:
                data = report(old or world.state,uid,world.history)
            except KeyError as exc:
                if exc.args != (uid,):
                    raise
                return jsonify(error="Persona ausente en este corte"),404
            data["frames"]=archive.index()
            data["coldDays"]=[r[0] for r in archive.db.execute("SELECT DISTINCT dia FROM cortes")]
            if not k and hasattr(world,"performance"):data["performance"]=world.performance()
            raw=json.dumps(data,ensure_ascii=False,separators=(",",":")).encode()
        headers={"Cache-Control":"private, no-store","Vary":"Accept-Encoding"}
        if request.accept_encodings["gzip"]:
            raw=gzip.compress(raw,compresslevel=2)
            headers["Content-Encoding"]="gzip"
        return Response(raw,mimetype="application/json",headers=headers)

    @app.get("/dialogues")
    @app.get("/milestones")
    def milestones():
        uid = request.args.get("uid", "")
        k = request.args.get("tick", type=int)
        if (
            not uid
            or len(uid) > 20
            or uid[0] not in "RC"
            or not uid[1:].isdigit()
            or k is None
            or not 0 <= k < 2**62
        ):
            return jsonify(error="Consulta inválida"), 400
        with world.lock:
            if not world.history:
                return jsonify(error="Sin archivo"), 404
            return (
                jsonify(
                    (
                        world.history.archive.dialogues
                        if request.path == "/dialogues"
                        else world.history.archive.milestones
                    )(uid, min(k, world.state["tick"]))
                ),
                200,
                {"Cache-Control": "private, no-store"},
            )

    @app.route("/live", methods=["GET", "POST"])
    def live():
        command = None
        if request.method == "POST":
            if request.headers.get("X-Campo") != "1":
                return jsonify(error="Falta X-Campo"), 403
            command = request.get_json(silent=True)
            if not isinstance(command, dict):
                return jsonify(error="Comando inválido"), 400
        try:
            with world.lock:
                if command is not None:
                    world.request(command)
                tag = f"{instance}-{world.state['tick']}-{world.revision}-{int(bool(world.error))}"
                if command is None and request.headers.get("X-Matuya-Version") == tag:
                    return Response(
                        status=204, headers={"Cache-Control": "private, no-store"}
                    )
                if cache.get("tag") != tag:
                    # La memoria individual se consulta bajo demanda en /census.
                    state = world.state
                    if "lab" in state:
                        state = dict(
                            state,
                            steps=getattr(world, "steps", []),
                            lab={
                                k: v
                                for k, v in state["lab"].items()
                                if k != "socialBook"
                            },
                        )
                    data = jsonify(
                        dict(
                            state,
                            error=world.error,
                            capacity=world.capacity,
                            farmers=[
                                {
                                    k: v
                                    for k, v in f.items()
                                    if k not in ("last", "seen", "winner", "alternate")
                                }
                                for f in world.state["farmers"]
                            ],
                        )
                    ).data
                    cache.update(
                        tag=tag, raw=data, gz=gzip.compress(data, compresslevel=1)
                    )
                compressed = bool(request.accept_encodings["gzip"])
                response = Response(
                    cache["gz" if compressed else "raw"], mimetype="application/json"
                )
            response.headers["X-Matuya-Version"] = tag
            response.headers["Cache-Control"] = "private, no-store"
            response.vary.add("Accept-Encoding")
            if compressed:
                response.headers["Content-Encoding"] = "gzip"
        except (ValueError, KeyError, TypeError) as exc:
            return jsonify(error=str(exc)), 400
        return response

    return app


def main():
    world = World(
        realism=os.getenv("CAMPO_REALISM", "0") == "1",
        expand=os.getenv("CAMPO_EXPAND") == "300",
        regional=os.getenv("CAMPO_REGION", "1") == "1",
        population=int(os.environ.get("CAMPO_POPULATION", "50")),
    )
    if "rural" in world.state:
        world.history = History(world.path.with_name("history.sqlite"))
        world.history.save(world.state, "inicio", world.state)
    clock = threading.Thread(target=world.run, daemon=True)
    monitor = Monitor(world)
    server = create_server(
        application(world, clock, monitor),
        host="0.0.0.0",
        port=8080,
        threads=4,
        max_request_body_size=8192,
    )

    def terminate(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, terminate)

    def supervise():
        clock.join()
        if not world.stop.is_set():
            os.kill(os.getpid(), signal.SIGTERM)

    try:
        world.save()
        clock.start()
        monitor.start()
        threading.Thread(target=supervise, daemon=True).start()
        server.run()
    finally:
        world.close()


if __name__ == "__main__":
    main()
