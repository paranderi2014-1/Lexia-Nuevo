"""Autenticación, sesiones y control de acceso por organización."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Optional

from fastapi import Depends, HTTPException, Request

from . import config
from .db import connect, get_db, now

PBKDF2_ITERATIONS = 240_000


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt, digest = stored.split("$")
    except ValueError:
        return False
    if algorithm != "pbkdf2_sha256":
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iterations))
    return hmac.compare_digest(candidate.hex(), digest)


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def _unb64(raw: str) -> bytes:
    return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))


def _secret() -> bytes:
    if config.TOKEN_SECRET:
        return config.TOKEN_SECRET.encode()
    # Desarrollo: clave persistente local para no romper el arranque.
    path = config.DATA_DIR / ".token_secret"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip().encode()


def create_token(user: dict) -> str:
    payload = {
        "sub": user["id"],
        "org": user["org_id"],
        "rol": user["rol"],
        "exp": int(time.time()) + config.TOKEN_TTL_HOURS * 3600,
    }
    body = _b64(json.dumps(payload, separators=(",", ":")).encode())
    signature = _b64(hmac.new(_secret(), body.encode(), hashlib.sha256).digest())
    return f"{body}.{signature}"


def decode_token(token: str) -> dict:
    try:
        body, signature = token.split(".")
    except ValueError:
        raise HTTPException(status_code=401, detail="Sesión inválida")
    expected = _b64(hmac.new(_secret(), body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=401, detail="Sesión inválida")
    payload = json.loads(_unb64(body))
    if int(payload.get("exp", 0)) < time.time():
        raise HTTPException(status_code=401, detail="Sesión expirada")
    return payload


def _user_from_payload(payload: dict) -> dict:
    with get_db() as conn:
        row = conn.execute(
            "SELECT u.id, u.org_id, u.email, u.nombre, u.rol, o.nombre AS org_nombre"
            " FROM users u JOIN organizations o ON o.id = u.org_id WHERE u.id = ?",
            (payload["sub"],),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return dict(row)


def current_user(request: Request) -> dict:
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Falta el token de sesión")
    payload = decode_token(header.split(" ", 1)[1].strip())
    return _user_from_payload(payload)


def require_roles(*roles: str):
    def dependency(user: dict = Depends(current_user)) -> dict:
        if roles and user["rol"] not in roles:
            raise HTTPException(status_code=403, detail="Permiso insuficiente para esta operación")
        return user

    return dependency


def create_user(conn, org_id: int, email: str, nombre: str, rol: str, password: str) -> dict:
    cursor = conn.execute(
        "INSERT INTO users (org_id, email, nombre, rol, password_hash, created_at) VALUES (?,?,?,?,?,?)",
        (org_id, email.lower().strip(), nombre.strip(), rol, hash_password(password), now()),
    )
    return {"id": cursor.lastrowid, "org_id": org_id, "email": email.lower().strip(), "nombre": nombre, "rol": rol}


def authenticate(conn, email: str, password: str) -> dict:
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),)).fetchone()
    if row is None or not verify_password(password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
    user = dict(row)
    user.pop("password_hash", None)
    org = conn.execute("SELECT nombre FROM organizations WHERE id = ?", (user["org_id"],)).fetchone()
    user["org_nombre"] = org["nombre"] if org else None
    return user
