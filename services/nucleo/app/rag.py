"""Recuperación documental (RAG) con índice BM25 sobre SQLite.

No usa vectores externos ni servicios de terceros: el índice se construye en
la propia base y se recalcula al ingerir documentos. Cada pasaje recuperado
conserva su fuente, página y URL oficial para que la respuesta sea verificable.
"""

import hashlib
import math
import re
import unicodedata
from collections import Counter

from .db import now

K1 = 1.4
B = 0.72

STOPWORDS = {
    "a", "al", "algo", "ante", "con", "contra", "cual", "cuando", "de", "del", "desde", "donde", "el",
    "ella", "en", "entre", "era", "es", "esa", "ese", "eso", "esta", "este", "esto", "fue", "ha", "hasta",
    "hay", "la", "las", "le", "les", "lo", "los", "me", "mi", "mis", "muy", "no", "nos", "o", "para",
    "pero", "por", "que", "se", "ser", "si", "sin", "sobre", "su", "sus", "te", "tu", "un", "una", "uno",
    "y", "ya", "yo", "cómo", "como", "qué", "quien", "puede", "debe", "son", "the",
}

# Expansión de sinónimos jurídicos frecuentes en consultas paraguayas.
EXPANSION = {
    "despido": ["indemnizacion", "preaviso", "desahucio"],
    "indemnizacion": ["despido", "preaviso"],
    "plazo": ["plazos", "vencimiento", "habiles", "caducidad"],
    "plazos": ["plazo", "vencimiento", "habiles"],
    "alimentos": ["alimentaria", "cuota", "filiacion"],
    "alimentaria": ["alimentos", "cuota"],
    "usucapion": ["prescripcion", "posesion", "inmueble"],
    "amparo": ["constitucional", "urgencia", "derecho"],
    "aguinaldo": ["remuneracion", "sueldo"],
    "vacaciones": ["descanso", "habiles"],
    "honorarios": ["arancel", "1376"],
    "contrato": ["contratos", "clausula"],
    "datos": ["proteccion", "privacidad", "confidencialidad"],
    "jurisprudencia": ["fallo", "sentencia", "precedente"],
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").lower())
    return "".join(ch for ch in text if unicodedata.category(ch) != "Mn")


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", normalize(text))
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def expand(terms: list[str]) -> list[str]:
    out: list[str] = []
    for term in terms:
        out.append(term)
        for extra in EXPANSION.get(term, []):
            if extra not in out:
                out.append(extra)
    return out


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_text(text: str, max_chars: int = 900, overlap: int = 120) -> list[str]:
    """Divide un texto en pasajes por párrafos, sin cortar oraciones a la mitad."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", (text or "").strip()) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 2 <= max_chars:
            current = f"{current}\n\n{paragraph}".strip()
            continue
        if current:
            chunks.append(current)
            tail = current[-overlap:] if overlap else ""
            current = f"{tail}\n\n{paragraph}".strip()
        else:
            # Párrafo más largo que el máximo: se corta por oraciones.
            sentences = re.split(r"(?<=[.;:])\s+", paragraph)
            buffer = ""
            for sentence in sentences:
                if len(buffer) + len(sentence) + 1 <= max_chars:
                    buffer = f"{buffer} {sentence}".strip()
                else:
                    if buffer:
                        chunks.append(buffer)
                    buffer = sentence
            current = buffer
    if current:
        chunks.append(current)
    return [c for c in chunks if c.strip()]


def index_chunks(conn, kind: str, ref_id: int, org_id, pages: list[tuple[int | None, str]]) -> int:
    """Indexa pasajes de una fuente de corpus o de un documento. Devuelve el total."""
    conn.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE kind = ? AND ref_id = ?)",
                 (kind, ref_id))
    conn.execute("DELETE FROM chunks WHERE kind = ? AND ref_id = ?", (kind, ref_id))
    total = 0
    for page, text in pages:
        for piece in chunk_text(text):
            terms = tokenize(piece)
            if not terms:
                continue
            cursor = conn.execute(
                "INSERT INTO chunks (kind, ref_id, org_id, ord, page, texto, len, created_at) VALUES (?,?,?,?,?,?,?,?)",
                (kind, ref_id, org_id, total, page, piece, len(terms), now()),
            )
            chunk_id = cursor.lastrowid
            for term, tf in Counter(terms).items():
                conn.execute("INSERT OR REPLACE INTO postings (term, chunk_id, tf) VALUES (?,?,?)",
                             (term, chunk_id, tf))
            total += 1
    return total


def _filter_sql(kind: str, org_id, tipos: list[str] | None):
    where = ["c.kind = ?"]
    params: list = [kind]
    if org_id is not None:
        if kind == "corpus":
            where.append("(c.org_id IS NULL OR c.org_id = ?)")
        else:
            where.append("c.org_id = ?")
        params.append(org_id)
    if tipos:
        where.append(f"s.tipo IN ({','.join('?' for _ in tipos)})")
        params.extend(tipos)
    return " AND ".join(where), params


def search(conn, query: str, kind: str = "corpus", org_id=None, tipos: list[str] | None = None,
           limit: int = 8) -> list[dict]:
    terms = expand(tokenize(query))
    if not terms:
        return []
    where, params = _filter_sql(kind, org_id, tipos)
    sql = (
        "SELECT c.id, c.texto, c.len, c.page, c.ref_id, s.id AS source_id, s.tipo, s.titulo, s.norma,"
        " s.articulo, s.estado_vigencia, s.vigencia_fecha, s.fuente_url, s.editor, s.nota, s.jurisdiccion"
        " FROM chunks c LEFT JOIN sources s ON s.id = c.ref_id AND c.kind = 'corpus'"
        f" WHERE {where}"
    )
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    if not rows:
        return []
    allowed = {row["id"]: row for row in rows}
    total = len(rows)
    avgdl = sum(row["len"] for row in rows) / max(total, 1)

    placeholders = ",".join("?" for _ in terms)
    postings = conn.execute(
        f"SELECT term, chunk_id, tf FROM postings WHERE term IN ({placeholders})", terms
    ).fetchall()

    df: Counter = Counter()
    for posting in postings:
        if posting["chunk_id"] in allowed:
            df[posting["term"]] += 1

    scores: dict[int, float] = {}
    for posting in postings:
        chunk = allowed.get(posting["chunk_id"])
        if chunk is None:
            continue
        n_q = df[posting["term"]]
        idf = math.log(1 + (total - n_q + 0.5) / (n_q + 0.5))
        tf = posting["tf"]
        denom = tf + K1 * (1 - B + B * chunk["len"] / max(avgdl, 1e-9))
        scores[chunk["id"]] = scores.get(chunk["id"], 0.0) + idf * tf * (K1 + 1) / denom

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:limit]
    results = []
    for chunk_id, score in ranked:
        chunk = allowed[chunk_id]
        results.append({
            "chunk_id": chunk_id,
            "texto": chunk["texto"],
            "page": chunk["page"],
            "score": round(score, 4),
            "source_id": chunk["source_id"],
            "ref_id": chunk["ref_id"],
            "tipo": chunk["tipo"],
            "titulo": chunk["titulo"],
            "norma": chunk["norma"],
            "articulo": chunk["articulo"],
            "estado_vigencia": chunk["estado_vigencia"],
            "vigencia_fecha": chunk["vigencia_fecha"],
            "fuente_url": chunk["fuente_url"],
            "editor": chunk["editor"],
            "nota": chunk["nota"],
            "jurisdiccion": chunk["jurisdiccion"],
        })
    return results


def index_document(conn, document_id: int, org_id: int, pages: list[tuple[int, str]]) -> int:
    return index_chunks(conn, "documento", document_id, org_id, pages)


def corpus_stats(conn, org_id=None) -> dict:
    total = conn.execute("SELECT COUNT(*) AS n FROM sources WHERE org_id IS NULL").fetchone()["n"]
    por_tipo = {
        row["tipo"]: row["n"]
        for row in conn.execute(
            "SELECT tipo, COUNT(*) AS n FROM sources WHERE org_id IS NULL GROUP BY tipo"
        ).fetchall()
    }
    chunks = conn.execute("SELECT COUNT(*) AS n FROM chunks WHERE kind = 'corpus'").fetchone()["n"]
    return {"fuentes": total, "por_tipo": por_tipo, "pasajes": chunks}
