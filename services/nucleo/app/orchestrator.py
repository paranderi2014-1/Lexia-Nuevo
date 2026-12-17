"""Orquestador central: clasifica, planifica, convoca agentes, verifica y entrega."""

import json
import time

from . import agents, config, llm, plazos
from .db import audit, now
from .rag import corpus_stats

MATERIAS = {
    "laboral": ("despido", "indemniz", "preaviso", "aguinaldo", "vacacion", "trabajador", "empleador", "salario", "jornal"),
    "familia": ("alimento", "divorcio", "filiaci", "tenencia", "cuota"),
    "civil": ("usucapi", "contrato", "alquiler", "posesi", "propiedad", "daño", "obligaci"),
    "constitucional": ("amparo", "constitucional", "habeas"),
    "penal": ("penal", "delito", "denuncia", "imputad", "hurto", "robo"),
    "tributario": ("tribut", "impuesto", "dnit", "fiscal"),
    "administrativo": ("administrativ", "municipal", "licitaci", "contrataci"),
    "niñez": ("niño", "nna", "adolescente", "niñez", "ninez"),
}

# El orden importa: una consulta que pide un plazo se clasifica como plazo aunque
# mencione «demanda», porque el cálculo es la tarea concreta solicitada.
TIPOS = {
    "plazos": ("plazo", "vencim", "dias habiles", "días hábiles", "caduc"),
    "jurisprudencia": ("jurisprudencia", "fallo", "sentencia", "precedente", "acuerdo y sentencia"),
    "redaccion": ("redact", "escrib", "demanda", "contestaci", "recurso", "escrito", "modelo", "borrador", "contrato"),
    "documento": ("expediente", "documento", "pdf", "analiz"),
}

JURISDICCION = "PY"


def clasificar(consulta: str, materia_hint: str | None = None, case_id: int | None = None) -> dict:
    texto = (consulta or "").lower()
    materia = materia_hint if materia_hint else None
    if not materia:
        for candidata, claves in MATERIAS.items():
            if any(clave in texto for clave in claves):
                materia = candidata
                break
    tipo = "consulta"
    for candidato, claves in TIPOS.items():
        if any(clave in texto for clave in claves):
            tipo = candidato
            break
    if case_id and tipo == "consulta":
        tipo = "documento"
    riesgo = "alto" if tipo in {"redaccion"} else "medio" if tipo in {"documento", "plazos"} else "bajo"
    return {
        "materia": materia,
        "tipo": tipo,
        "jurisdiccion": JURISDICCION,
        "riesgo": riesgo,
        "regla": "clasificación por reglas léxicas explícitas (agente de triage)",
    }


def _paso(orden: int, agente: str, estado: str, resumen: str, ms: int = 0, detalle=None) -> dict:
    return {"orden": orden, "agente": agente, "estado": estado, "resumen": resumen, "ms": ms, "detalle": detalle or {}}


def _dedupe(pasajes: list[dict]) -> list[dict]:
    vistos, unicos = set(), []
    for pasaje in pasajes:
        clave = (pasaje.get("source_id"), pasaje.get("chunk_id"))
        if clave in vistos:
            continue
        vistos.add(clave)
        unicos.append(pasaje)
    return unicos


def _fuente_publica(pasaje: dict) -> dict:
    return {
        "source_id": pasaje.get("source_id"),
        "titulo": pasaje.get("titulo"),
        "norma": pasaje.get("norma"),
        "articulo": pasaje.get("articulo"),
        "tipo": pasaje.get("tipo"),
        "estado_vigencia": pasaje.get("estado_vigencia"),
        "fuente_url": pasaje.get("fuente_url"),
        "pasaje": pasaje.get("texto"),
        "nota": pasaje.get("nota"),
    }


async def ejecutar(conn, user: dict, consulta: str, materia: str | None = None, case_id: int | None = None) -> dict:
    inicio = time.perf_counter()
    pasos: list[dict] = []

    clasificacion = clasificar(consulta, materia, case_id)
    pasos.append(_paso(1, "orquestador", "ok",
                       f"Consulta clasificada: materia {clasificacion['materia'] or 'no determinada'}, "
                       f"tipo {clasificacion['tipo']}, jurisdicción {JURISDICCION}."))

    marca = time.perf_counter()
    investigacion = agents.investigar(conn, user["org_id"], consulta, clasificacion["materia"])
    pasos.append(_paso(2, "legislacion", "ok" if investigacion["normas"] else "sin_resultados",
                       f"{len(investigacion['normas'])} pasajes normativos recuperados.",
                       int((time.perf_counter() - marca) * 1000)))
    marca = time.perf_counter()
    pasos.append(_paso(3, "jurisprudencia", "sin_corpus" if investigacion["jurisprudencia"]["corpus_vacio"] else "ok",
                       investigacion["jurisprudencia"]["mensaje"] or
                       f"{len(investigacion['jurisprudencia']['citables'])} fallos citables recuperados.",
                       int((time.perf_counter() - marca) * 1000)))

    interpretacion = agents.interpretar(investigacion["normas"], clasificacion["materia"])
    pasos.append(_paso(4, "interpretacion", "ok",
                       f"{len(interpretacion['texto_expreso'])} pasajes en texto expreso, "
                       f"{len(interpretacion['vacios'])} vacíos declarados."))

    pasajes = _dedupe(investigacion["normas"] + investigacion["guias"])
    analisis_ia, error_ia = await llm.generar(consulta, investigacion["normas"], clasificacion["materia"])
    generacion = config.generation_mode()
    if generacion == "gemini":
        pasos.append(_paso(5, "redaccion_analisis", "ok" if analisis_ia else "error",
                           "Análisis generado por el motor configurado." if analisis_ia
                           else f"Motor generativo no disponible ({error_ia}). Se responde por recuperación."))
    else:
        pasos.append(_paso(5, "redaccion_analisis", "modo_recuperacion",
                           "Sin motor generativo configurado: la respuesta se compone por recuperación documental."))

    plazo_info = None
    if clasificacion["tipo"] == "plazos":
        pasos.append(_paso(6, "plazos", "requiere_datos",
                           "El cálculo de plazos requiere fecha de inicio y cantidad de días: usar la calculadora."))

    secciones = _componer_secciones(consulta, clasificacion, investigacion, interpretacion, analisis_ia, pasajes, plazo_info)

    texto_verificable = "\n".join(
        parrafo["texto"] for seccion in secciones for parrafo in seccion["parrafos"]
    )
    citas = agents.extraer_citas(texto_verificable)
    citas_verificadas = agents.verificar_citas(conn, citas)
    fuentes_check = agents.verificar_fuentes(pasajes)
    alucinaciones = agents.detectar_alucinaciones(texto_verificable, citas_verificadas)

    if not investigacion["normas"]:
        nivel = "insuficiente"
    elif alucinaciones["nivel"] in {"alto", "medio"} or fuentes_check["hallazgos"]:
        nivel = "baja"
    else:
        nivel = "media"
    pasos.append(_paso(7, "verificacion", "ok",
                       f"{sum(1 for c in citas_verificadas if c['verificada'])}/{len(citas_verificadas)} citas "
                       f"localizadas; nivel de confianza {nivel}."))
    pasos.append(_paso(8, "auditoria", "ok", "Flujo y fuentes registrados en la bitácora."))

    verificacion = {
        "nivel_confianza": nivel,
        "citas": citas_verificadas,
        "fuentes": fuentes_check,
        "alucinaciones": alucinaciones,
        "corpus": corpus_stats(conn, user["org_id"]),
        "regla_entrega": "Toda salida requiere revisión del profesional responsable antes de su presentación.",
    }
    respuesta = {
        "titulo": "Investigación jurídica asistida",
        "resumen": _resumen_ejecutivo(clasificacion, investigacion, nivel),
        "secciones": secciones,
        "fuentes": [_fuente_publica(p) for p in pasajes],
        "jurisprudencia": {
            "corpus_vacio": investigacion["jurisprudencia"]["corpus_vacio"],
            "mensaje": investigacion["jurisprudencia"]["mensaje"],
            "citables": [_fuente_publica(p) for p in investigacion["jurisprudencia"]["citables"]],
        },
        "siguientes_pasos": _siguientes_pasos(clasificacion, investigacion, nivel),
    }

    duration = int((time.perf_counter() - inicio) * 1000)
    cursor = conn.execute(
        "INSERT INTO runs (org_id, user_id, consulta, materia, case_id, plan_json, respuesta_json,"
        " verificacion_json, generacion, requiere_revision, duration_ms, created_at)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (user["org_id"], user["id"], consulta, clasificacion["materia"], case_id,
         json.dumps(pasos, ensure_ascii=False), json.dumps(respuesta, ensure_ascii=False),
         json.dumps(verificacion, ensure_ascii=False), generacion, 1, duration, now()),
    )
    run_id = cursor.lastrowid
    for paso in pasos:
        conn.execute(
            "INSERT INTO run_steps (run_id, orden, agente, estado, resumen, detalle_json, ms)"
            " VALUES (?,?,?,?,?,?,?)",
            (run_id, paso["orden"], paso["agente"], paso["estado"], paso["resumen"],
             json.dumps(paso["detalle"], ensure_ascii=False), paso["ms"]),
        )
    audit(conn, user["org_id"], user["id"], "consulta.ejecutada", "run", run_id,
          {"consulta": consulta[:200], "nivel_confianza": nivel, "generacion": generacion})

    return {
        "id": run_id,
        "consulta": consulta,
        "clasificacion": clasificacion,
        "plan": pasos,
        "respuesta": respuesta,
        "verificacion": verificacion,
        "generacion": generacion,
        "requiere_revision": True,
        "duration_ms": duration,
    }


def _componer_secciones(consulta, clasificacion, investigacion, interpretacion, analisis_ia, pasajes, plazo_info):
    secciones = []

    encuadre = [
        f"Jurisdicción: Paraguay. Materia: {clasificacion['materia'] or 'no determinada por las reglas de triage'}.",
        f"Tipo de solicitud detectado: {clasificacion['tipo']}. Nivel de riesgo: {clasificacion['riesgo']}.",
    ]
    secciones.append({
        "titulo": "Encuadre de la consulta",
        "etiqueta": "clasificacion",
        "parrafos": [{"texto": linea, "tipo": "clasificacion", "fuentes": []} for linea in encuadre],
    })

    if interpretacion["texto_expreso"]:
        parrafos = [
            {"texto": f"{item['cita']}: {item['pasaje']}", "tipo": "fuente_oficial",
             "fuentes": [item.get("fuente_url")] if item.get("fuente_url") else []}
            for item in interpretacion["texto_expreso"]
        ]
    else:
        parrafos = [{
            "texto": ("No se recuperaron pasajes normativos en el corpus para esta consulta. No se completa la "
                      "respuesta con norma supuesta."),
            "tipo": "insuficiente",
            "fuentes": [],
        }]
    secciones.append({"titulo": "Normativa y material recuperado", "etiqueta": "fuente_oficial", "parrafos": parrafos})

    aplicacion = [{"texto": texto, "tipo": "interpretacion", "fuentes": []} for texto in interpretacion["inferencias"]]
    if analisis_ia:
        aplicacion.append({"texto": analisis_ia, "tipo": "inferencia_ia", "fuentes": []})
    if interpretacion["vacios"]:
        aplicacion.extend({"texto": vacio, "tipo": "insuficiente", "fuentes": []} for vacio in interpretacion["vacios"])
    secciones.append({"titulo": "Interpretación y aplicación", "etiqueta": "interpretacion", "parrafos": aplicacion})

    juris = investigacion["jurisprudencia"]
    if juris["corpus_vacio"]:
        parrafos_j = [{"texto": juris["mensaje"], "tipo": "insuficiente", "fuentes": []}]
    else:
        parrafos_j = [
            {"texto": f"{_titulo_pasaje(p)}: {p['texto'][:400]}", "tipo": "fuente_oficial",
             "fuentes": [p.get("fuente_url")] if p.get("fuente_url") else []}
            for p in juris["citables"]
        ]
    secciones.append({"titulo": "Jurisprudencia", "etiqueta": "fuente_oficial", "parrafos": parrafos_j})

    secciones.append({
        "titulo": "Límites de esta respuesta",
        "etiqueta": "control",
        "parrafos": [
            {"texto": "El material disponible son fichas de referencia del producto: el texto íntegro y la "
                      "vigencia deben verificarse en BACN o en la CSJ antes de citar.", "tipo": "insuficiente", "fuentes": []},
            {"texto": "Ningún escrito se presenta ni se envía automáticamente: la aprobación es humana.",
             "tipo": "control", "fuentes": []},
        ],
    })
    return secciones


def _titulo_pasaje(pasaje: dict) -> str:
    partes = [pasaje.get("norma") or pasaje.get("titulo") or "Fuente"]
    if pasaje.get("articulo"):
        partes.append(pasaje["articulo"])
    return " — ".join(partes)


def _resumen_ejecutivo(clasificacion, investigacion, nivel) -> str:
    if not investigacion["normas"]:
        return ("No hay pasajes suficientes en el corpus para responder con respaldo. Se registra la consulta y se "
                "declara el vacío en lugar de improvisar una respuesta.")
    return (f"Se recuperaron {len(investigacion['normas'])} pasajes normativos y "
            f"{len(investigacion['jurisprudencia']['citables'])} fallos citables. Materia "
            f"{clasificacion['materia'] or 'no determinada'}. Nivel de confianza {nivel}. "
            "La respuesta es un insumo para la revisión del abogado responsable.")


def _siguientes_pasos(clasificacion, investigacion, nivel) -> list[str]:
    pasos = ["Verificar el texto vigente en la fuente oficial indicada en cada pasaje."]
    if investigacion["jurisprudencia"]["corpus_vacio"]:
        pasos.append("Ingestar el fallo oficial (tribunal, fecha, carátula y número) antes de citar jurisprudencia.")
    if clasificacion["tipo"] == "redaccion":
        pasos.append("Generar el borrador en el Redactor y aprobarlo con un usuario ABOGADO antes de usarlo.")
    if clasificacion["tipo"] == "plazos":
        pasos.append("Calcular el vencimiento en la Calculadora de Plazos y confirmar ferias y acordadas.")
    if nivel in {"baja", "insuficiente"}:
        pasos.append("Completar datos del caso o ampliar el corpus antes de sostener una posición jurídica.")
    return pasos


def obtener_run(conn, org_id: int, run_id: int) -> dict | None:
    row = conn.execute(
        "SELECT r.*, u.nombre AS usuario FROM runs r JOIN users u ON u.id = r.user_id"
        " WHERE r.id = ? AND r.org_id = ?",
        (run_id, org_id),
    ).fetchone()
    if row is None:
        return None
    pasos = [dict(p) for p in conn.execute(
        "SELECT orden, agente, estado, resumen, detalle_json, ms FROM run_steps WHERE run_id = ? ORDER BY orden",
        (run_id,),
    ).fetchall()]
    for paso in pasos:
        paso["detalle"] = json.loads(paso.pop("detalle_json") or "{}")
    return {
        "id": row["id"],
        "consulta": row["consulta"],
        "materia": row["materia"],
        "case_id": row["case_id"],
        "usuario": row["usuario"],
        "generacion": row["generacion"],
        "duration_ms": row["duration_ms"],
        "created_at": row["created_at"],
        "plan": pasos,
        "respuesta": json.loads(row["respuesta_json"]),
        "verificacion": json.loads(row["verificacion_json"]),
        "requiere_revision": bool(row["requiere_revision"]),
    }
