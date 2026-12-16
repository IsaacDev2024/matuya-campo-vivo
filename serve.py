from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, re
from functools import lru_cache
import threading
from campo.live import World


def run(seed):
    from experiment import run as simulate

    return simulate(seed)


episode = lru_cache(maxsize=8)(lambda seed: json.dumps(run(seed)).encode())


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent / "web"), **kwargs)

    def log_request(self, code="-", size="-"):
        if self.path != "/live" or code != 200:
            super().log_request(code, size)

    def api(self, command=None):
        try:
            body = json.dumps(self.server.world.request(command)).encode()
            self.send_response(200)
        except (ValueError, KeyError, TypeError) as e:
            body = json.dumps({"error": str(e)}).encode()
            self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/live" or self.headers.get("X-Campo") != "1":
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 1024:
                raise ValueError()
            command = json.loads(self.rfile.read(size))
            if not isinstance(command, dict):
                raise ValueError()
        except (ValueError, TypeError):
            return self.send_error(400)
        self.api(command)

    def do_GET(self):
        if self.path == "/live":
            return self.api()
        match = re.fullmatch(r"/episode/([0-9]{1,8})", self.path)
        if not match:
            return super().do_GET()
        body = episode(int(match[1]))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    import signal

    def shutdown(*args):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, shutdown)
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        server.world = World()
        clock = threading.Thread(target=server.world.run, daemon=True)
        clock.start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.world.close()
            clock.join()
