"""Cuentas, sesiones y registro de acceso de Matuya.

La base vive junto al mundo (volumen de datos), nunca en el repositorio. Las contraseñas se
guardan con scrypt de Werkzeug; la sesión es un testigo aleatorio del que solo se guarda su
huella SHA-256, de modo que una copia de la base no permite entrar.

Alta de la primera cuenta, dentro del contenedor:
    python -m campo.cuentas crear <usuario> admin
"""

import hashlib
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
from getpass import getpass
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

ROLES = ("lector", "admin")
SESSION_SECONDS = 12 * 3600
MAX_FAILS = 5
LOCK_SECONDS = 15 * 60
MIN_PASSWORD = 10
NAME = re.compile(r"^[a-z0-9._-]{3,32}$")
TOUCH_SECONDS = 60
# Comparación de tiempo constante cuando el usuario no existe.
DUMMY = generate_password_hash("matuya-sin-usuario")

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios(
    nombre TEXT PRIMARY KEY,
    clave TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('lector','admin')),
    activo INTEGER NOT NULL DEFAULT 1,
    creado INTEGER NOT NULL,
    ultimo INTEGER
);
CREATE TABLE IF NOT EXISTS sesiones(
    huella TEXT PRIMARY KEY,
    nombre TEXT NOT NULL REFERENCES usuarios(nombre),
    creada INTEGER NOT NULL,
    expira INTEGER NOT NULL,
    ip TEXT
);
CREATE TABLE IF NOT EXISTS intentos(
    nombre TEXT PRIMARY KEY,
    fallos INTEGER NOT NULL,
    hasta INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS registro(
    momento INTEGER NOT NULL,
    nombre TEXT,
    accion TEXT NOT NULL,
    detalle TEXT,
    ip TEXT
);
CREATE INDEX IF NOT EXISTS registro_momento ON registro(momento);
"""


class Rechazo(ValueError):
    """Error que se puede mostrar a quien hizo la petición."""


def huella(token):
    return hashlib.sha256(token.encode()).hexdigest()


def default_path():
    state = Path(os.environ.get("CAMPO_STATE", Path(__file__).with_name("world.json")))
    return Path(os.environ.get("CAMPO_ACCOUNTS", state.with_name("cuentas.sqlite")))


class Cuentas:
    def __init__(self, path=None, clock=time.time):
        self.path = Path(path or default_path())
        self.now = lambda: int(clock())
        self.lock = threading.Lock()
        self.db = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        with self.lock:
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.executescript(SCHEMA)
            columns = {r[1] for r in self.db.execute("PRAGMA table_info(usuarios)")}
            if "visita" not in columns:
                # Si ya vio la visita guiada; se lanza sola en su primera entrada.
                self.db.execute("ALTER TABLE usuarios ADD COLUMN visita INTEGER NOT NULL DEFAULT 0")

    # ---- Registro ----
    def registrar(self, nombre, accion, detalle="", ip=None):
        with self.lock:
            self.db.execute(
                "INSERT INTO registro VALUES (?,?,?,?,?)",
                (self.now(), nombre, accion, str(detalle)[:500], ip),
            )

    def registro(self, limite=200):
        limite = max(1, min(int(limite), 2000))
        with self.lock:
            rows = self.db.execute(
                "SELECT momento,nombre,accion,detalle,ip FROM registro ORDER BY rowid DESC LIMIT ?",
                (limite,),
            ).fetchall()
        return [dict(zip(("momento", "usuario", "accion", "detalle", "ip"), r)) for r in rows]

    # ---- Usuarios ----
    @staticmethod
    def validar(nombre, clave=None, rol=None):
        if not isinstance(nombre, str) or not NAME.match(nombre):
            raise Rechazo("El usuario debe tener de 3 a 32 letras minúsculas, números, punto, guion o guion bajo")
        if clave is not None and (not isinstance(clave, str) or len(clave) < MIN_PASSWORD or len(clave) > 200):
            raise Rechazo(f"La contraseña debe tener al menos {MIN_PASSWORD} caracteres")
        if rol is not None and rol not in ROLES:
            raise Rechazo("Rol desconocido")

    def hay_usuarios(self):
        with self.lock:
            return self.db.execute("SELECT 1 FROM usuarios LIMIT 1").fetchone() is not None

    def crear(self, nombre, clave, rol, por=None, ip=None):
        self.validar(nombre, clave, rol)
        try:
            with self.lock:
                self.db.execute(
                    "INSERT INTO usuarios(nombre,clave,rol,activo,creado) VALUES (?,?,?,1,?)",
                    (nombre, generate_password_hash(clave), rol, self.now()),
                )
        except sqlite3.IntegrityError:
            raise Rechazo("Ese usuario ya existe") from None
        self.registrar(por, "crear usuario", f"{nombre} · {rol}", ip)

    def usuarios(self):
        with self.lock:
            rows = self.db.execute(
                "SELECT nombre,rol,activo,creado,ultimo FROM usuarios ORDER BY nombre"
            ).fetchall()
        return [dict(zip(("usuario", "rol", "activo", "creado", "ultimo"), r), activo=bool(r[2])) for r in rows]

    def _admins_activos(self):
        return self.db.execute("SELECT COUNT(*) FROM usuarios WHERE rol='admin' AND activo=1").fetchone()[0]

    def _existe(self, nombre):
        row = self.db.execute("SELECT rol,activo FROM usuarios WHERE nombre=?", (nombre,)).fetchone()
        if row is None:
            raise Rechazo("Usuario inexistente")
        return row

    def cambiar_rol(self, nombre, rol, por=None, ip=None):
        self.validar(nombre, rol=rol)
        with self.lock:
            actual, activo = self._existe(nombre)
            if actual == "admin" and rol != "admin" and activo and self._admins_activos() <= 1:
                raise Rechazo("Debe quedar al menos un administrador activo")
            self.db.execute("UPDATE usuarios SET rol=? WHERE nombre=?", (rol, nombre))
        self.registrar(por, "cambiar rol", f"{nombre} · {rol}", ip)

    def activar(self, nombre, activo, por=None, ip=None):
        self.validar(nombre)
        with self.lock:
            rol, antes = self._existe(nombre)
            if rol == "admin" and antes and not activo and self._admins_activos() <= 1:
                raise Rechazo("Debe quedar al menos un administrador activo")
            self.db.execute("UPDATE usuarios SET activo=? WHERE nombre=?", (int(bool(activo)), nombre))
            if not activo:
                self.db.execute("DELETE FROM sesiones WHERE nombre=?", (nombre,))
        self.registrar(por, "activar" if activo else "desactivar", nombre, ip)

    def fijar_clave(self, nombre, clave, por=None, ip=None):
        """Restablecer la contraseña. Cierra todas las sesiones de esa cuenta."""
        self.validar(nombre, clave)
        with self.lock:
            self._existe(nombre)
            self.db.execute("UPDATE usuarios SET clave=? WHERE nombre=?", (generate_password_hash(clave), nombre))
            self.db.execute("DELETE FROM sesiones WHERE nombre=?", (nombre,))
            self.db.execute("DELETE FROM intentos WHERE nombre=?", (nombre,))
        self.registrar(por, "restablecer contraseña", nombre, ip)

    def cambiar_clave(self, nombre, actual, nueva, ip=None):
        self.validar(nombre, nueva)
        with self.lock:
            row = self.db.execute("SELECT clave FROM usuarios WHERE nombre=?", (nombre,)).fetchone()
        if row is None or not check_password_hash(row[0], actual or ""):
            self.registrar(nombre, "cambio de contraseña rechazado", "", ip)
            raise Rechazo("La contraseña actual no coincide")
        with self.lock:
            self.db.execute("UPDATE usuarios SET clave=? WHERE nombre=?", (generate_password_hash(nueva), nombre))
        self.registrar(nombre, "cambiar contraseña", "", ip)

    # ---- Sesiones ----
    def entrar(self, nombre, clave, ip=None):
        """Devuelve el testigo de sesión o lanza Rechazo con un mensaje que no revela si el usuario existe."""
        nombre = (nombre or "").strip().lower() if isinstance(nombre, str) else ""
        now = self.now()
        with self.lock:
            lock = self.db.execute("SELECT fallos,hasta FROM intentos WHERE nombre=?", (nombre,)).fetchone()
            row = self.db.execute("SELECT clave,activo FROM usuarios WHERE nombre=?", (nombre,)).fetchone()
        if lock and lock[0] >= MAX_FAILS and lock[1] > now:
            self.registrar(nombre or None, "acceso bloqueado", "", ip)
            raise Rechazo("Demasiados intentos. Intenta de nuevo en unos minutos")
        ok = check_password_hash(row[0] if row else DUMMY, clave if isinstance(clave, str) else "")
        if not (row and ok and row[1]):
            with self.lock:
                fallos = (lock[0] if lock and lock[1] > now else 0) + 1
                self.db.execute(
                    "INSERT OR REPLACE INTO intentos VALUES (?,?,?)",
                    (nombre, fallos, now + LOCK_SECONDS),
                )
            self.registrar(nombre or None, "acceso fallido", "", ip)
            raise Rechazo("Usuario o contraseña incorrectos")
        token = secrets.token_urlsafe(32)
        with self.lock:
            self.db.execute("DELETE FROM intentos WHERE nombre=?", (nombre,))
            self.db.execute("DELETE FROM sesiones WHERE expira<?", (now,))
            self.db.execute(
                "INSERT INTO sesiones VALUES (?,?,?,?,?)",
                (huella(token), nombre, now, now + SESSION_SECONDS, ip),
            )
            self.db.execute("UPDATE usuarios SET ultimo=? WHERE nombre=?", (now, nombre))
        self.registrar(nombre, "entrar", "", ip)
        return token

    def sesion(self, token):
        if not token or not isinstance(token, str) or len(token) > 100:
            return None
        now = self.now()
        with self.lock:
            row = self.db.execute(
                "SELECT u.nombre,u.rol,u.ultimo,u.visita FROM sesiones s JOIN usuarios u ON u.nombre=s.nombre "
                "WHERE s.huella=? AND s.expira>? AND u.activo=1",
                (huella(token), now),
            ).fetchone()
            if row and (row[2] or 0) + TOUCH_SECONDS < now:
                self.db.execute("UPDATE usuarios SET ultimo=? WHERE nombre=?", (now, row[0]))
        return dict(usuario=row[0], rol=row[1], visita=bool(row[3])) if row else None

    def visita_vista(self, nombre):
        with self.lock:
            self.db.execute("UPDATE usuarios SET visita=1 WHERE nombre=?", (nombre,))

    def salir(self, token, ip=None):
        s = self.sesion(token)
        with self.lock:
            self.db.execute("DELETE FROM sesiones WHERE huella=?", (huella(token or ""),))
        if s:
            self.registrar(s["usuario"], "salir", "", ip)

    def close(self):
        with self.lock:
            self.db.close()


def main(argv):
    if len(argv) != 4 or argv[1] not in ("crear", "clave"):
        print("Uso: python -m campo.cuentas crear <usuario> <lector|admin>\n"
              "     python -m campo.cuentas clave <usuario> -", file=sys.stderr)
        return 2
    cuentas = Cuentas()
    clave = getpass("Contraseña: ")
    if clave != getpass("Repite la contraseña: "):
        print("Las contraseñas no coinciden", file=sys.stderr)
        return 1
    try:
        if argv[1] == "crear":
            cuentas.crear(argv[2], clave, argv[3], por="consola")
        else:
            cuentas.fijar_clave(argv[2], clave, por="consola")
    except Rechazo as exc:
        print(exc, file=sys.stderr)
        return 1
    print(json.dumps(dict(ok=True, usuario=argv[2], base=str(cuentas.path)), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
