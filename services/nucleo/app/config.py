"""Configuración del núcleo multiagente (variables de entorno, sin valores sensibles)."""

import os
from pathlib import Path

DATA_DIR = Path(os.environ.get("NUCLEO_DATA_DIR", "/data"))
DB_PATH = Path(os.environ.get("NUCLEO_DB_PATH", str(DATA_DIR / "nucleo.db")))
UPLOAD_DIR = Path(os.environ.get("NUCLEO_UPLOAD_DIR", str(DATA_DIR / "uploads")))

# Clave de firma de tokens de sesión. Se entrega por el gestor de secretos
# (/run/base44/app.env). Si falta, se genera una clave local persistente en
# DATA_DIR para que el entorno de desarrollo arranque igualmente.
TOKEN_SECRET = os.environ.get("NUCLEO_TOKEN_SECRET", "")
TOKEN_TTL_HOURS = int(os.environ.get("NUCLEO_TOKEN_TTL_HOURS", "12"))

# Usuario de desarrollo sembrado en la base. Cambiar en producción.
SEED_ADMIN_EMAIL = os.environ.get("NUCLEO_SEED_ADMIN_EMAIL", "admin@lexiapy.com.py")
SEED_ADMIN_PASSWORD = os.environ.get("NUCLEO_SEED_ADMIN_PASSWORD", "lexia-demo-2026")
SEED_ABOGADO_EMAIL = os.environ.get("NUCLEO_SEED_ABOGADO_EMAIL", "abogado@lexiapy.com.py")
SEED_ABOGADO_PASSWORD = os.environ.get("NUCLEO_SEED_ABOGADO_PASSWORD", "lexia-demo-2026")

PUBLIC_HOST_SUFFIX = os.environ.get("BASE44_PUBLIC_HOST_SUFFIX", "").strip()

# Motor generativo opcional. Sin clave el núcleo funciona en modo
# "recuperación documental" y lo declara en cada respuesta.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("NUCLEO_GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_BASE_URL = os.environ.get("NUCLEO_GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")
LLM_TIMEOUT_SECONDS = float(os.environ.get("NUCLEO_LLM_TIMEOUT", "25"))


def cors_origins() -> list[str]:
    """Orígenes permitidos para la SPA (dev local y host público del sandbox)."""
    extra = [o.strip() for o in os.environ.get("NUCLEO_CORS_ORIGINS", "").split(",") if o.strip()]
    origins = ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"]
    if PUBLIC_HOST_SUFFIX:
        origins.append(f"https://3000-{PUBLIC_HOST_SUFFIX}")
    origins.extend(extra)
    return sorted(set(origins))


def generation_mode() -> str:
    return "gemini" if GEMINI_API_KEY else "recuperacion_documental"
