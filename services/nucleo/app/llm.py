"""Motor generativo opcional (Gemini).

Sin clave configurada el núcleo no inventa texto: responde en modo
"recuperación documental" y lo declara en la respuesta.
"""

import httpx

from . import config

SYSTEM = """Sos un componente de investigación jurídica de LEX IA PARAGUAY (Paraguay).
Reglas obligatorias:
1. Usá únicamente los pasajes de fuente que se te entregan. Si no alcanzan, decilo.
2. No inventes números de ley, artículos, acuerdos y sentencias, expedientes ni citas.
3. Separé siempre: (a) lo que dice el texto de la fuente, (b) tu inferencia, (c) lo que falta verificar.
4. Escribí en castellano jurídico paraguayo, claro y breve (máximo 220 palabras).
5. Cerrá recordando que la salida requiere revisión del abogado responsable.
"""


async def generar(consulta: str, pasajes: list[dict], materia: str | None) -> tuple[str | None, str | None]:
    if not config.GEMINI_API_KEY:
        return None, "sin_clave"
    contexto = "\n\n".join(
        f"[{i + 1}] {p.get('norma') or p.get('titulo')} {p.get('articulo') or ''} ({p.get('fuente_url') or 'sin URL'})\n{p['texto']}"
        for i, p in enumerate(pasajes)
    )
    prompt = (
        f"Materia: {materia or 'no determinada'}.\n"
        f"Consulta del profesional: {consulta}\n\n"
        f"Pasajes de fuente disponibles:\n{contexto or '(ninguno)'}\n\n"
        "Redactá el análisis jurídico aplicable, citando sólo estos pasajes."
    )
    url = f"{config.GEMINI_BASE_URL}/models/{config.GEMINI_MODEL}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 700},
    }
    try:
        async with httpx.AsyncClient(timeout=config.LLM_TIMEOUT_SECONDS) as client:
            response = await client.post(url, params={"key": config.GEMINI_API_KEY}, json=payload)
            response.raise_for_status()
            data = response.json()
        parts = data["candidates"][0]["content"]["parts"]
        texto = "".join(part.get("text", "") for part in parts).strip()
        return (texto or None), (None if texto else "respuesta_vacia")
    except Exception as exc:  # red, cuota o formato
        return None, f"error_motor_generativo: {type(exc).__name__}"
