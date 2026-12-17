"""Persistencia del núcleo multiagente (SQLite, sin servicios externos).

Todas las consultas de negocio filtran por organización: el aislamiento entre
clientes (agente de confidencialidad) se aplica en la capa de acceso a datos.
"""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import config

SCHEMA = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS organizations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER NOT NULL REFERENCES organizations(id),
    email TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('ADMIN', 'ABOGADO', 'CIUDADANO')),
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER REFERENCES organizations(id),  -- NULL = corpus público
    tipo TEXT NOT NULL,
    titulo TEXT NOT NULL,
    norma TEXT,
    articulo TEXT,
    jurisdiccion TEXT NOT NULL DEFAULT 'PY',
    estado_vigencia TEXT NOT NULL DEFAULT 'verificar',
    vigencia_fecha TEXT,
    editor TEXT,
    fuente_url TEXT,
    version INTEGER NOT NULL DEFAULT 1,
    sha256 TEXT,
    nota TEXT,
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL CHECK (kind IN ('corpus', 'documento')),
    ref_id INTEGER NOT NULL,
    org_id INTEGER,
    ord INTEGER NOT NULL,
    page INTEGER,
    texto TEXT NOT NULL,
    len INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_ref ON chunks(kind, ref_id);
CREATE INDEX IF NOT EXISTS idx_chunks_org ON chunks(org_id);

CREATE TABLE IF NOT EXISTS postings (
    term TEXT NOT NULL,
    chunk_id INTEGER NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
    tf INTEGER NOT NULL,
    PRIMARY KEY (term, chunk_id)
);
CREATE INDEX IF NOT EXISTS idx_postings_term ON postings(term);

CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER NOT NULL REFERENCES organizations(id),
    caratula TEXT NOT NULL,
    numero TEXT,
    juzgado TEXT,
    fuero TEXT NOT NULL,
    cliente TEXT,
    estado TEXT NOT NULL DEFAULT 'En trámite',
    proximo_vencimiento TEXT,
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER NOT NULL REFERENCES organizations(id),
    case_id INTEGER REFERENCES cases(id),
    nombre TEXT NOT NULL,
    mime TEXT,
    sha256 TEXT NOT NULL,
    size INTEGER NOT NULL,
    pages INTEGER,
    metodo_extraccion TEXT,
    estado TEXT NOT NULL,
    detalle TEXT,
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER NOT NULL REFERENCES organizations(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    consulta TEXT NOT NULL,
    materia TEXT,
    case_id INTEGER REFERENCES cases(id),
    plan_json TEXT NOT NULL,
    respuesta_json TEXT NOT NULL,
    verificacion_json TEXT NOT NULL,
    generacion TEXT NOT NULL,
    requiere_revision INTEGER NOT NULL DEFAULT 1,
    duration_ms INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS run_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    orden INTEGER NOT NULL,
    agente TEXT NOT NULL,
    estado TEXT NOT NULL,
    resumen TEXT,
    detalle_json TEXT,
    ms INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER NOT NULL REFERENCES organizations(id),
    case_id INTEGER REFERENCES cases(id),
    plantilla TEXT NOT NULL,
    titulo TEXT NOT NULL,
    contenido TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'BORRADOR',
    validacion_json TEXT,
    fuentes_json TEXT,
    run_id INTEGER REFERENCES runs(id),
    created_by INTEGER NOT NULL REFERENCES users(id),
    approved_by INTEGER REFERENCES users(id),
    approved_at TEXT,
    comentario TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS holidays (
    fecha TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    ambito TEXT NOT NULL DEFAULT 'nacional',
    fuente TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id INTEGER,
    user_id INTEGER,
    accion TEXT NOT NULL,
    entidad TEXT,
    entidad_id INTEGER,
    detalle_json TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_org ON audit_log(org_id, id DESC);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path: Path | None = None) -> sqlite3.Connection:
    target = Path(path or config.DB_PATH)
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None


def loads(value, default=None):
    if value in (None, ""):
        return default
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return default


def audit(conn, org_id, user_id, accion, entidad=None, entidad_id=None, detalle=None) -> None:
    conn.execute(
        "INSERT INTO audit_log (org_id, user_id, accion, entidad, entidad_id, detalle_json, created_at)"
        " VALUES (?,?,?,?,?,?,?)",
        (org_id, user_id, accion, entidad, entidad_id, json.dumps(detalle or {}, ensure_ascii=False), now()),
    )
