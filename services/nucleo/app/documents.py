"""Procesamiento documental: extracción, cronología y señales de contradicción."""

import io
import re
import unicodedata
from datetime import date

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
    "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}

RE_ISO = re.compile(r"\b(20\d{2}|19\d{2})-(\d{1,2})-(\d{1,2})\b")
RE_BARRAS = re.compile(r"\b(\d{1,2})[/.](\d{1,2})[/.](20\d{2}|19\d{2})\b")
RE_TEXTO = re.compile(
    r"\b(\d{1,2})\s+de\s+(" + "|".join(MESES) + r")\s+(?:de|del)\s+(20\d{2}|19\d{2})\b", re.I
)
RE_MONTO = re.compile(r"(?:Gs\.?|₲|USD|US\$)\s?([\d.,]{3,})|([\d.,]{4,})\s?(?:gs|guaran[ií]es)", re.I)
RE_EXPEDIENTE = re.compile(r"(?:expediente|expte\.?|causa)\s*(?:n[°ºo.]*\s*)?([\w./-]{3,})", re.I)


def _norm(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def extraer(nombre: str, mime: str | None, data: bytes) -> dict:
    """Devuelve (pasajes por página, método, estado)."""
    lower = (nombre or "").lower()
    if lower.endswith(".pdf") or (mime or "").endswith("pdf"):
        return _extraer_pdf(data)
    if lower.endswith(".docx") or "wordprocessingml" in (mime or ""):
        return _extraer_docx(data)
    if lower.endswith((".txt", ".md")) or (mime or "").startswith("text/"):
        return {
            "pages": [(1, data.decode("utf-8", errors="replace"))],
            "metodo": "texto_plano",
            "estado": "indexado",
            "detalle": "Texto plano leído directamente.",
        }
    return {
        "pages": [],
        "metodo": None,
        "estado": "formato_no_soportado",
        "detalle": "Formato no soportado por el extractor actual (PDF, DOCX y TXT).",
    }


def _extraer_pdf(data: bytes) -> dict:
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(data))
    except Exception as exc:  # PDF dañado o protegido
        return {"pages": [], "metodo": None, "estado": "error_lectura", "detalle": f"No se pudo abrir el PDF: {exc}"}
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        try:
            texto = page.extract_text() or ""
        except Exception:
            texto = ""
        pages.append((index, texto))
    con_texto = [p for p in pages if len(p[1].strip()) > 40]
    if not con_texto:
        return {
            "pages": pages,
            "metodo": "pdf_sin_capa_de_texto",
            "estado": "requiere_ocr",
            "detalle": "El PDF no tiene capa de texto (escaneado). Requiere OCR, que no está habilitado en este servicio.",
        }
    return {
        "pages": pages,
        "metodo": "pdf_texto",
        "estado": "indexado",
        "detalle": f"{len(pages)} páginas, {len(con_texto)} con texto extraíble.",
    }


def _extraer_docx(data: bytes) -> dict:
    from docx import Document

    try:
        document = Document(io.BytesIO(data))
    except Exception as exc:
        return {"pages": [], "metodo": None, "estado": "error_lectura", "detalle": f"No se pudo abrir el DOCX: {exc}"}
    texto = "\n\n".join(p.text for p in document.paragraphs if p.text.strip())
    for table in document.tables:
        for row in table.rows:
            celdas = [c.text.strip() for c in row.cells if c.text.strip()]
            if celdas:
                texto += "\n" + " | ".join(celdas)
    return {
        "pages": [(1, texto)],
        "metodo": "docx",
        "estado": "indexado",
        "detalle": f"{len(texto)} caracteres extraídos del documento.",
    }


def _fecha_desde(match) -> str | None:
    try:
        if match.re is RE_ISO:
            year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
        elif match.re is RE_BARRAS:
            day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
        else:
            day, month, year = int(match.group(1)), MESES[match.group(2).lower()], int(match.group(3))
        return date(year, month, day).isoformat()
    except (ValueError, KeyError):
        return None


def cronologia(chunks: list[dict]) -> list[dict]:
    eventos = []
    for chunk in chunks:
        texto = chunk["texto"]
        for regex in (RE_ISO, RE_BARRAS, RE_TEXTO):
            for match in regex.finditer(texto):
                iso = _fecha_desde(match)
                if not iso:
                    continue
                inicio = max(0, match.start() - 90)
                fin = min(len(texto), match.end() + 120)
                eventos.append({
                    "fecha": iso,
                    "mencion": match.group(0),
                    "contexto": re.sub(r"\s+", " ", texto[inicio:fin]).strip(),
                    "pagina": chunk.get("page"),
                })
    eventos.sort(key=lambda e: (e["fecha"], e["pagina"] or 0))
    vistos, unicos = set(), []
    for evento in eventos:
        clave = (evento["fecha"], evento["contexto"][:80])
        if clave in vistos:
            continue
        vistos.add(clave)
        unicos.append(evento)
    return unicos


def datos_clave(chunks: list[dict]) -> dict:
    montos, expedientes = [], []
    for chunk in chunks:
        texto = chunk["texto"]
        for match in RE_MONTO.finditer(texto):
            valor = (match.group(1) or match.group(2) or "").strip()
            if not valor:
                continue
            contexto = re.sub(r"\s+", " ", texto[max(0, match.start() - 70): match.end() + 40]).strip()
            montos.append({"valor": valor, "contexto": contexto, "pagina": chunk.get("page")})
        for match in RE_EXPEDIENTE.finditer(texto):
            expedientes.append({"numero": match.group(1).strip(".,;"), "pagina": chunk.get("page")})
    return {
        "montos": montos[:20],
        "expedientes": expedientes[:10],
        "paginas": sorted({c.get("page") for c in chunks if c.get("page")}),
    }


def contradicciones(chunks: list[dict]) -> list[dict]:
    """Señales heurísticas a revisar; no afirma que exista contradicción probada."""
    senales = []
    montos = datos_clave(chunks)["montos"]
    por_concepto: dict[str, set] = {}
    for monto in montos:
        concepto = _norm(monto["contexto"])[:40]
        por_concepto.setdefault(concepto, set()).add(monto["valor"])
    for concepto, valores in por_concepto.items():
        if len(valores) > 1:
            senales.append({
                "tipo": "montos_distintos_en_contexto_similar",
                "detalle": f"Se mencionan valores distintos ({', '.join(sorted(valores))}) en un contexto semejante: «{concepto}».",
                "nivel": "revisar",
            })
    fechas = cronologia(chunks)
    por_mencion: dict[str, set] = {}
    for evento in fechas:
        clave = _norm(evento["contexto"])[:40]
        por_mencion.setdefault(clave, set()).add(evento["fecha"])
    for clave, valores in por_mencion.items():
        if len(valores) > 1:
            senales.append({
                "tipo": "fechas_distintas_en_contexto_similar",
                "detalle": f"Un mismo pasaje refiere fechas distintas ({', '.join(sorted(valores))}): «{clave}».",
                "nivel": "revisar",
            })
    return senales[:10]


def resumen(chunks: list[dict], limite: int = 4) -> str:
    if not chunks:
        return "No hay texto indexado para resumir."
    ordenados = sorted(chunks, key=lambda c: c["len"], reverse=True)[:limite]
    lineas = []
    for chunk in ordenados:
        texto = re.sub(r"\s+", " ", chunk["texto"])[:280]
        lineas.append(f"· (pág. {chunk.get('page') or '—'}) {texto}")
    return "Resumen extractivo por pasajes más extensos:\n" + "\n".join(lineas)


def analizar(chunks: list[dict]) -> dict:
    eventos = cronologia(chunks)
    datos = datos_clave(chunks)
    vacios = []
    if not eventos:
        vacios.append("No se detectaron fechas en el documento.")
    if not datos["montos"]:
        vacios.append("No se detectaron montos.")
    if not datos["expedientes"]:
        vacios.append("No se detectó número de expediente.")
    return {
        "cronologia": eventos,
        "datos_clave": datos,
        "contradicciones": contradicciones(chunks),
        "resumen": resumen(chunks),
        "vacios": vacios,
        "pasajes_analizados": len(chunks),
        "nota": ("El análisis es extractivo y heurístico: identifica pasajes, no interpreta prueba ni "
                 "reemplaza la revisión del abogado."),
    }
