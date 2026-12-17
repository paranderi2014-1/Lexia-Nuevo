"""Registro de agentes y herramientas jurídicas especializadas.

Cada agente del informe se mapea a un componente real de este servicio o a una
etapa planificada con su justificación. El registro alimenta la matriz de
trazabilidad que muestra la plataforma (`GET /api/agentes`).
"""

import re
from collections import Counter

from . import plazos
from .rag import search

# (n, nombre, catálogo, prioridad, módulo, estado, componente, prueba, justificación)
REGISTRO = [
    (1, "Master Legal Orchestrator", "151", "P0", "Inteligencia jurídica", "implementado", "orchestrator.ejecutar", "test_orquestador_plan_y_trazabilidad", "Clasifica la consulta, arma el plan, convoca agentes y registra cada paso."),
    (2, "Legal Research", "1", "P0", "Inteligencia jurídica", "implementado", "agents.investigar", "test_investigacion_estructurada", "Integra recuperación normativa, jurisprudencial y de guías en una investigación estructurada."),
    (3, "Legislation Finder", "2", "P0", "Inteligencia jurídica", "implementado", "agents.buscar_legislacion", "test_recuperacion_normativa", "Búsqueda BM25 por norma, artículo y tema con estado de vigencia."),
    (4, "Jurisprudence Search", "3", "P0", "Inteligencia jurídica", "parcial", "agents.buscar_jurisprudencia", "test_jurisprudencia_sin_inventar", "Motor operativo; el corpus de fallos está vacío y se declara expresamente hasta ingestar sentencias oficiales."),
    (5, "Legal Precedent", "4", "P1", "Inteligencia jurídica", "planificado", None, None, "Requiere un corpus de fallos con ratio identificable; se habilita después de la ingesta jurisprudencial."),
    (6, "Normative Interpretation", "6", "P0", "Inteligencia jurídica", "implementado", "agents.interpretar", "test_interpretacion_separa_texto_e_inferencia", "Separa texto recuperado, inferencia y vacíos; no completa artículos ausentes."),
    (7, "Legal Updates", "8", "P1", "Inteligencia jurídica", "planificado", None, None, "Necesita fuentes externas autorizadas (BACN/CSJ) con monitoreo y comparación de versiones."),
    (8, "Legal Citation", "9", "P0", "Inteligencia jurídica", "implementado", "agents.extraer_citas", "test_citas_detecta_referencias", "Extrae leyes, artículos y acuerdos y sentencias del texto y los contrasta con el corpus."),
    (9, "Legal Source Verification", "154", "P0", "Inteligencia jurídica", "implementado", "agents.verificar_fuentes", "test_verificacion_dominios_oficiales", "Valida dominio oficial de la fuente, fecha y estado de vigencia declarado."),
    (10, "Legal Hallucination Detection", "153", "P0", "Inteligencia jurídica", "implementado", "agents.detectar_alucinaciones", "test_deteccion_alucinaciones", "Marca citas no respaldadas, fallos no verificables y afirmaciones absolutas."),
    (11, "Legal Quality Control", "152", "P1", "Inteligencia jurídica", "planificado", None, None, "Depende de métricas de precisión con revisión humana acumulada."),
    (12, "Legal Confidentiality", "155", "P0", "Inteligencia jurídica", "implementado", "auth + db scoping", "test_aislamiento_entre_organizaciones", "Todo acceso filtra por organización y expediente; los accesos quedan auditados."),
    (13, "Legal Human Review", "157", "P0", "Inteligencia jurídica", "implementado", "main.aprobar_borrador", "test_aprobacion_humana_obligatoria", "Ningún borrador pasa a aprobado sin un usuario ABOGADO/ADMIN identificado."),
    (14, "Legal Audit Trail", "158", "P1", "Inteligencia jurídica", "implementado", "db.audit + main.auditoria", "test_auditoria_registra_operaciones", "Bitácora inmutable por operación con usuario, entidad y detalle."),
    (15, "Legal OCR", "101", "P0", "Documentos", "parcial", "documents.extraer", "test_extraccion_pdf_y_docx", "Extrae capa de texto de PDF, DOCX y TXT; un PDF escaneado se marca 'requiere_ocr' (sin motor OCR instalado)."),
    (16, "Document Classification", "102", "P1", "Documentos", "planificado", None, None, "Requiere etiquetado de tipos documentales y corpus de entrenamiento validado."),
    (17, "Document Extraction", "103", "P1", "Documentos", "parcial", "documents.analizar", "test_analisis_documental_extrae_datos", "Extrae fechas, montos y números de expediente con su pasaje de origen."),
    (18, "Document Summarization", "104", "P1", "Documentos", "parcial", "documents.analizar", "test_resumen_extractivo", "Resumen extractivo por pasajes; sin modelo generativo configurado no produce síntesis abstractiva."),
    (19, "Evidence Organization", "106", "P1", "Documentos", "planificado", None, None, "Depende de clasificación documental y de la ficha de expediente completa."),
    (20, "Document Intelligence", "110", "P0", "Documentos", "implementado", "agents.consultar_documento", "test_consulta_sobre_documento_con_pagina", "Consultas sobre el expediente con cita de documento y página."),
    (21, "Case Analysis", "32", "P0", "Documentos", "implementado", "documents.analizar", "test_analisis_documental_extrae_datos", "Cronología, datos clave, señales de contradicción y vacíos de información."),
    (22, "Evidence Analysis", "37", "P1", "Documentos", "planificado", None, None, "Requiere criterios probatorios por fuero y revisión profesional."),
    (23, "Procedural Timeline", "38", "P1", "Documentos", "implementado", "documents.cronologia", "test_cronologia_ordena_actuaciones", "Cronología ordenada con fecha y pasaje de origen."),
    (24, "Procedural Deadline", "33", "P0", "Documentos", "implementado", "plazos.calcular", "test_plazos_habiles_con_feriados", "Cálculo en días hábiles con feriados cargados y supuestos declarados."),
    (25, "Legal Drafting", "11", "P0", "Redacción", "implementado", "agents.redactar", "test_borrador_con_campos_pendientes", "Borrador sobre plantilla aprobada, con fuentes recuperadas y campos pendientes visibles."),
    (26, "Lawsuit Drafting", "12", "P1", "Redacción", "parcial", "agents.redactar", "test_borrador_con_campos_pendientes", "Cubre demanda laboral y de alimentos; el resto de materias queda planificado."),
    (27, "Legal Response", "13", "P1", "Redacción", "parcial", "agents.redactar", "test_borrador_con_campos_pendientes", "Plantilla de contestación de demanda disponible; sin generación libre."),
    (28, "Legal Appeal", "14", "P2", "Redacción", "planificado", None, None, "Requiere plantillas de agravios por fuero y revisión de resoluciones."),
    (29, "Legal Motion", "15", "P2", "Redacción", "planificado", None, None, "Escritos de trámite: etapa posterior al núcleo."),
    (30, "Legal Style", "19", "P1", "Redacción", "planificado", None, None, "Requiere guía de estilo validada por el estudio."),
    (31, "Legal Document Validator", "20", "P0", "Redacción", "implementado", "agents.validar_documento", "test_validador_detecta_secciones_faltantes", "Verifica secciones obligatorias de la plantilla y consistencia de citas."),
    (32, "Contract Analyzer", "21", "P1", "Contratos", "planificado", None, None, "Módulo comercial: requiere corpus contractual y criterios de riesgo."),
    (33, "Contract Risk", "23", "P1", "Contratos", "planificado", None, None, "Depende del analizador contractual."),
    (34, "Contract Drafting", "22", "P2", "Contratos", "planificado", None, None, "Etapa 3 del informe."),
    (35, "Client Intake", "112", "P1", "Productividad", "planificado", None, None, "Requiere portal de clientes y formularios guiados."),
    (36, "Legal Triage", "122", "P1", "Productividad", "parcial", "orchestrator.clasificar", "test_clasificacion_materia_y_tipo", "Clasifica materia y tipo de solicitud por reglas explícitas; sin derivación automática a personas."),
    (37, "Legal Document Collection", "128", "P1", "Productividad", "parcial", "main.subir_documento", "test_carga_documental_por_expediente", "Recepción de documentos por expediente con hash y control de acceso."),
    (38, "Legal Task Manager", "116", "P1", "Productividad", "planificado", None, None, "Requiere modelo de tareas y asignación por usuario."),
    (39, "Legal Calendar", "117", "P1", "Productividad", "parcial", "plazos.calcular", "test_plazos_habiles_con_feriados", "Calcula vencimientos; la agenda con recordatorios está planificada."),
    (40, "Paraguay Legal Research", "PY-1", "P0", "Especialización PY", "parcial", "corpus + orchestrator", "test_recuperacion_normativa", "Perfil jurisdiccional PY activo con corpus de referencia; falta ingesta de textos oficiales completos."),
    (41, "Paraguay Civil Procedure", "PY-2", "P1", "Especialización PY", "parcial", "corpus (CPC)", "test_recuperacion_normativa", "Fichas del CPC cargadas (arts. 148 y 226); procedimiento completo pendiente."),
    (42, "Paraguay Criminal Procedure", "PY-3", "P1", "Especialización PY", "planificado", None, None, "Sin corpus procesal penal verificado en el repositorio."),
    (43, "Paraguay Labor Law", "PY-4", "P1", "Especialización PY", "parcial", "corpus (CT)", "test_recuperacion_normativa", "Artículos 87, 91, 218 y 243 del Código del Trabajo cargados como referencia."),
    (44, "Paraguay Corporate Law", "PY-5", "P2", "Especialización PY", "planificado", None, None, "Requiere corpus societario y registral."),
    (45, "Paraguay Tax Law", "PY-6", "P2", "Especialización PY", "planificado", None, None, "Requiere normativa tributaria y criterios administrativos."),
    (46, "Paraguay Registry Agent", "PY-7", "P2", "Especialización PY", "planificado", None, None, "Depende de integración con servicios registrales/catastrales."),
    (47, "Paraguay Notarial Agent", "PY-8", "P2", "Especialización PY", "planificado", None, None, "Requiere protocolos notariales y plantillas específicas."),
    (48, "Paraguay Judicial Monitoring", "PY-9", "P2", "Especialización PY", "planificado", None, None, "Requiere acceso autorizado a sistemas de la CSJ; no se simula."),
    (49, "Paraguay Legal Updates", "PY-10", "P0", "Especialización PY", "planificado", None, None, "Monitoreo de novedades oficiales: integración externa pendiente."),
    (50, "Data Privacy", "141", "P0", "Privacidad", "parcial", "auth + audit", "test_aislamiento_entre_organizaciones", "Aislamiento por organización y trazabilidad; falta anonimización y política de retención configurable."),
    (51, "Privacy Policy", "142", "P1", "Privacidad", "planificado", None, None, "Requiere revisión legal de la política publicada."),
    (52, "Data Protection Impact", "145", "P2", "Privacidad", "planificado", None, None, "Evaluación de impacto: etapa posterior."),
    (53, "Data Breach Response", "146", "P1", "Privacidad", "planificado", None, None, "Protocolo de incidentes pendiente de definición institucional."),
    (54, "AI Governance", "148", "P0", "Privacidad", "parcial", "corpus versionado + registro", "test_registro_agentes_trazabilidad", "Registro de agentes, versiones del corpus y aprobación humana; falta comité y métricas de precisión."),
]

ESTADOS = {"implementado", "parcial", "planificado"}

FUEROS = {
    "laboral": {"glosario": ["preaviso", "indemnización", "aguinaldo", "vacaciones"], "normas": ["213/93"]},
    "civil": {"glosario": ["usucapión", "posesión", "prescripción"], "normas": ["1183/85", "1680/01"]},
    "familia": {"glosario": ["alimentos", "filiación", "cuota provisoria"], "normas": ["1680/01"]},
    "constitucional": {"glosario": ["amparo", "urgencia", "derecho constitucional"], "normas": ["Constitución"]},
    "penal": {"glosario": ["denuncia", "imputación", "medidas cautelares"], "normas": []},
    "tributario": {"glosario": ["determinación", "impugnación"], "normas": []},
    "administrativo": {"glosario": ["acto administrativo", "recurso"], "normas": []},
    "niñez": {"glosario": ["alimentos", "interés superior del niño"], "normas": ["1680/01"]},
}

DOMINIOS_OFICIALES = ("bacn.gov.py", "csj.gov.py", "pj.gov.py", "catastro.gov.py", "gov.py", "mtess.gov.py")

CITA_LEY = re.compile(r"ley\s*(?:n[°ºo.]*\s*)?(\d{1,5})\s*[/\-]\s*(\d{2,4})", re.I)
CITA_ART = re.compile(r"art(?:[íi]culo|s)?\.?\s*(\d{1,5})(?:\s*(?:y\s*ss\.?|ss\.?))?", re.I)
CITA_AS = re.compile(r"acuerdo\s+y\s+sentencia\s*n[°ºo.]*\s*([0-9.,/\-]+)", re.I)


def registro() -> list[dict]:
    items = []
    for n, nombre, catalogo, prioridad, modulo, estado, componente, prueba, justificacion in REGISTRO:
        items.append({
            "n": n,
            "nombre": nombre,
            "catalogo": catalogo,
            "prioridad": prioridad,
            "modulo": modulo,
            "estado": estado,
            "componente": componente,
            "prueba": prueba,
            "justificacion": justificacion,
        })
    return items


def resumen_registro() -> dict:
    items = registro()
    conteo = Counter(item["estado"] for item in items)
    return {
        "total": len(items),
        "implementado": conteo.get("implementado", 0),
        "parcial": conteo.get("parcial", 0),
        "planificado": conteo.get("planificado", 0),
        "por_modulo": dict(Counter(item["modulo"] for item in items)),
    }


# ---------------------------------------------------------------- herramientas


def buscar_legislacion(conn, org_id, query: str, limit: int = 6) -> list[dict]:
    return search(conn, query, kind="corpus", org_id=org_id, tipos=["norma", "procedimiento"], limit=limit)


def _es_citable(pasaje: dict) -> bool:
    """Un pasaje sin tribunal, fecha ni número de fallo no es citable como precedente."""
    texto = f"{pasaje.get('titulo') or ''} {pasaje.get('nota') or ''}".lower()
    return "referencia sin identificaci" not in texto and "no debe citarse como precedente" not in texto


def buscar_jurisprudencia(conn, org_id, query: str, limit: int = 4) -> dict:
    pasajes = search(conn, query, kind="corpus", org_id=org_id, tipos=["jurisprudencia"], limit=limit)
    citables = [p for p in pasajes if _es_citable(p)]
    return {
        "pasajes": pasajes,
        "citables": citables,
        "corpus_vacio": len(citables) == 0,
        "mensaje": (
            "El corpus de jurisprudencia no contiene fallos completos verificables. No se citan acuerdos y "
            "sentencias: debe ingestarse el fallo oficial (tribunal, fecha, carátula y número) antes de usarlo."
            if not citables else ""
        ),
    }


def investigar(conn, org_id, consulta: str, materia: str | None) -> dict:
    normas = buscar_legislacion(conn, org_id, f"{consulta} {materia or ''}", limit=6)
    juris = buscar_jurisprudencia(conn, org_id, consulta)
    guias = search(conn, consulta, kind="corpus", org_id=org_id, tipos=["glosario", "plantilla"], limit=3)
    return {
        "normas": normas,
        "jurisprudencia": juris,
        "guias": guias,
        "cuestiones": _cuestiones(consulta, materia),
    }


def _cuestiones(consulta: str, materia: str | None) -> list[str]:
    cuestiones = ["Determinar la norma aplicable y su vigencia."]
    if materia:
        cuestiones.append(f"Encuadrar el caso en el fuero {materia}.")
    if any(word in consulta.lower() for word in ("plazo", "venc", "contestar")):
        cuestiones.append("Calcular el plazo procesal aplicable en días hábiles.")
    if any(word in consulta.lower() for word in ("despido", "indemniz", "laboral")):
        cuestiones.append("Verificar preaviso, indemnización y rubros laborales adeudados.")
    cuestiones.append("Confirmar los hechos y documentos que respaldan la pretensión.")
    return cuestiones


def interpretar(pasajes: list[dict], materia: str | None) -> dict:
    """Separa texto recuperado, inferencia y vacíos. No completa lo que falta."""
    if not pasajes:
        return {
            "texto_expreso": [],
            "inferencias": [],
            "vacios": ["No se recuperaron pasajes normativos para la consulta en el corpus disponible."],
        }
    texto_expreso = [
        {
            "cita": _etiqueta_fuente(p),
            "pasaje": p["texto"],
            "fuente_url": p.get("fuente_url"),
            "estado_vigencia": p.get("estado_vigencia"),
        }
        for p in pasajes
    ]
    inferencias = [
        "La aplicación de estos pasajes al caso concreto exige confirmar los hechos, la fecha de los actos y "
        "la norma vigente al momento de los hechos.",
    ]
    if materia:
        inferencias.append(f"El análisis se orienta al fuero {materia}; corresponde verificar competencia y procedimiento.")
    vacios = []
    if any((p.get("estado_vigencia") or "") not in {"vigente"} for p in pasajes):
        vacios.append("Hay pasajes con estado de vigencia sin confirmar: verificar en BACN antes de citar.")
    if not any(p.get("articulo") for p in pasajes):
        vacios.append("Los pasajes recuperados no identifican un artículo concreto.")
    return {"texto_expreso": texto_expreso, "inferencias": inferencias, "vacios": vacios}


def _etiqueta_fuente(pasaje: dict) -> str:
    partes = [pasaje.get("norma") or pasaje.get("titulo") or "Fuente sin identificar"]
    if pasaje.get("articulo"):
        partes.append(pasaje["articulo"])
    return " — ".join(partes)


def extraer_citas(texto: str) -> list[dict]:
    citas: list[dict] = []
    for match in CITA_LEY.finditer(texto or ""):
        citas.append({"tipo": "ley", "valor": f"Ley {match.group(1)}/{match.group(2)}", "texto": match.group(0)})
    for match in CITA_ART.finditer(texto or ""):
        citas.append({"tipo": "articulo", "valor": f"art. {match.group(1)}", "texto": match.group(0)})
    for match in CITA_AS.finditer(texto or ""):
        citas.append({"tipo": "fallo", "valor": f"Acuerdo y Sentencia {match.group(1)}", "texto": match.group(0)})
    vistos, unicas = set(), []
    for cita in citas:
        clave = (cita["tipo"], cita["valor"])
        if clave not in vistos:
            vistos.add(clave)
            unicas.append(cita)
    return unicas


def verificar_citas(conn, citas: list[dict]) -> list[dict]:
    resultados = []
    for cita in citas:
        encontrada = None
        if cita["tipo"] == "ley":
            numero = cita["valor"].replace("Ley ", "")
            row = conn.execute(
                "SELECT id, titulo, norma, estado_vigencia, fuente_url FROM sources WHERE org_id IS NULL"
                " AND replace(norma, ' ', '') LIKE ? LIMIT 1",
                (f"%{numero.replace(' ', '')}%",),
            ).fetchone()
            encontrada = dict(row) if row else None
        elif cita["tipo"] == "articulo":
            numero = cita["valor"].replace("art. ", "")
            patron = re.compile(rf"(?<!\d){re.escape(numero)}(?!\d)")
            for row in conn.execute(
                "SELECT id, titulo, norma, articulo, estado_vigencia, fuente_url FROM sources"
                " WHERE org_id IS NULL AND articulo IS NOT NULL"
            ).fetchall():
                if patron.search(row["articulo"] or ""):
                    encontrada = dict(row)
                    break
        resultados.append({
            **cita,
            "verificada": bool(encontrada) if cita["tipo"] != "fallo" else False,
            "fuente": encontrada,
            "detalle": (
                "Referencia localizada en el corpus."
                if encontrada
                else "No se localizó respaldo en el corpus para esta referencia."
            ),
        })
    return resultados


def verificar_fuentes(pasajes: list[dict]) -> dict:
    hallazgos = []
    for pasaje in pasajes:
        url = pasaje.get("fuente_url") or ""
        oficial = any(dominio in url for dominio in DOMINIOS_OFICIALES)
        if not url:
            hallazgos.append({"nivel": "alerta", "detalle": f"«{pasaje.get('titulo')}» no declara URL de fuente."})
        elif not oficial:
            hallazgos.append({"nivel": "alerta", "detalle": f"Fuente no oficial: {url}"})
        estado = (pasaje.get("estado_vigencia") or "").lower()
        if estado and estado not in {"vigente", "no_aplica"}:
            hallazgos.append({
                "nivel": "advertencia",
                "detalle": f"«{pasaje.get('titulo')}» tiene vigencia '{estado}': confirmar en la fuente oficial.",
            })
        if not _es_citable(pasaje):
            hallazgos.append({
                "nivel": "alerta",
                "detalle": f"«{pasaje.get('titulo')}» no identifica un fallo concreto: no es citable como precedente.",
            })
    return {
        "hallazgos": hallazgos,
        "fuentes_oficiales": sum(1 for p in pasajes if any(d in (p.get("fuente_url") or "") for d in DOMINIOS_OFICIALES)),
        "total": len(pasajes),
    }


def detectar_alucinaciones(texto: str, citas_verificadas: list[dict]) -> dict:
    hallazgos = []
    for cita in citas_verificadas:
        if not cita["verificada"]:
            hallazgos.append({
                "nivel": "alto" if cita["tipo"] == "fallo" else "medio",
                "detalle": f"{cita['valor']} no tiene respaldo localizable en el corpus.",
            })
    for patron, motivo in (
        (r"\b(siempre|nunca|en todos los casos|indudablemente)\b", "Afirmación absoluta: revisar matices."),
        (r"\b(jurisprudencia\s+(?:pac[íi]fica|uniforme))\b", "Afirma jurisprudencia uniforme sin fallos citados."),
    ):
        for match in re.finditer(patron, texto or "", re.I):
            hallazgos.append({"nivel": "bajo", "detalle": f"{motivo} («{match.group(0)}»)"})
    return {
        "hallazgos": hallazgos,
        "nivel": "alto" if any(h["nivel"] == "alto" for h in hallazgos)
        else "medio" if any(h["nivel"] == "medio" for h in hallazgos)
        else "bajo" if hallazgos else "sin_hallazgos",
    }


def consultar_documento(conn, org_id, document_id: int, pregunta: str, limit: int = 4) -> list[dict]:
    pasajes = search(conn, pregunta, kind="documento", org_id=org_id, limit=limit)
    return [p for p in pasajes if p.get("ref_id") == document_id]


def redactar(conn, org_id, plantilla: dict, hechos: str, materia: str | None) -> dict:
    pasajes = search(conn, f"{plantilla.get('titulo', '')} {materia or ''} {hechos}", kind="corpus", org_id=org_id, limit=4)
    secciones = []
    for seccion in plantilla.get("estructura", []):
        contenido = ""
        if "fundamento" in seccion.lower() or "derecho" in seccion.lower():
            citas = [f"{_etiqueta_fuente(p)}: «{p['texto'][:240]}…»" for p in pasajes]
            contenido = "\n".join(citas) if citas else "[PENDIENTE: fundamentos de derecho — sin pasajes recuperados]"
        elif "hecho" in seccion.lower() or "relato" in seccion.lower():
            contenido = hechos.strip() or "[PENDIENTE: relato de hechos]"
        elif "individualización" in seccion.lower():
            contenido = "[PENDIENTE: datos de las partes]"
        else:
            contenido = f"[PENDIENTE: completar «{seccion}»]"
        secciones.append({"seccion": seccion, "contenido": contenido})
    contenido = f"{plantilla.get('sumilla', 'ESCRITO')}\n\n" + "\n\n".join(
        f"{s['seccion']}\n{s['contenido']}" for s in secciones
    )
    return {
        "contenido": contenido,
        "secciones": secciones,
        "fuentes": pasajes,
        "campos_pendientes": [s["seccion"] for s in secciones if "[PENDIENTE" in s["contenido"]],
    }


def validar_documento(contenido: str, plantilla: dict) -> dict:
    faltantes = [s for s in plantilla.get("estructura", []) if s.split(":")[0].lower() not in contenido.lower()]
    pendientes = re.findall(r"\[PENDIENTE:[^\]]*\]", contenido)
    citas = extraer_citas(contenido)
    return {
        "secciones_faltantes": faltantes,
        "campos_pendientes": pendientes,
        "citas_detectadas": [c["valor"] for c in citas],
        "apto_para_revision": len(faltantes) == 0,
        "nota": "La validación es formal: no sustituye la revisión del abogado responsable.",
    }


def calcular_plazo(conn, fecha_inicio: str, dias: int, tipo: str, motivo: str | None) -> dict:
    return plazos.calcular(conn, fecha_inicio, dias, tipo, motivo)
