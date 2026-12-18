"""Publica Campo en la raíz de Apache sin crear ni reiniciar ningún mundo."""

import json
import os
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import sys

root = Path("/var/www/matuya")
project = Path(__file__).resolve().parent.parent
# --cuentas: la aplicación exige sesión (CAMPO_AUTH=1) y Apache solo reenvía.
accounts = "--cuentas" in sys.argv[1:]
before = (root / ".htaccess").read_text()
if accounts:
    auth, sep = "", ""
    rules = (project / "ops/matuya-cuentas.htaccess").read_text()
else:
    rules = (project / "ops/matuya.htaccess").read_text().split("RewriteEngine On", 1)[1]
    auth, sep, _ = before.partition("RewriteEngine On")
    if not sep or "Require valid-user" not in auth or "AuthType Basic" not in auth:
        raise RuntimeError("Revisar autenticación antes de publicar")
with urllib.request.urlopen("http://127.0.0.1:8772/healthz", timeout=15) as response:
    health = json.load(response)
if not health.get("ok") or not health.get("registry", {}).get("agents"):
    raise RuntimeError("No se confirmó la partida BESA activa")


def publish(name, content):
    with tempfile.NamedTemporaryFile(mode="w", dir=root, delete=False) as f:
        f.write(content)
    os.chmod(f.name, 0o644)
    os.replace(f.name, root / name)


if accounts:
    # Sin sesión la aplicación responde 401: confirma que el modo con cuentas está activo.
    try:
        urllib.request.urlopen(urllib.request.Request(
            "http://127.0.0.1:8772/live", headers={"X-Forwarded-For": "127.0.0.1"}), timeout=15)
        raise RuntimeError("La aplicación no exige sesión: falta CAMPO_AUTH=1")
    except urllib.error.HTTPError as exc:
        if exc.code != 401:
            raise
    publish(".htaccess", rules)
else:
    publish("observacion.html", (project / "web/observacion.html").read_text())
    publish("campo.html", (project / "web/campo.html").read_text())
    publish(".htaccess", auth + sep + rules)
print("Campo publicado", health["tick"], health["registry"]["agents"])
