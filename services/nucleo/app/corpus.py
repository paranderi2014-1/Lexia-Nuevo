"""Corpus jurídico inicial de referencia (Paraguay).

Procedencia: el material ya publicado en el propio producto LEX IA Paraguay
(pantalla de chat Ley Py, diccionario, guías ciudadanas, plantillas del
redactor y protocolo del asistente de la app Android). No se incorporan textos
legales inventados: cada ficha es una síntesis de referencia y remite a la
fuente oficial para su verificación y para el texto íntegro.

La ingesta de textos oficiales completos se hace por la API
`POST /api/fuentes` (rol ADMIN o ABOGADO), que versiona y reindexa el corpus.
"""

from .db import now
from .rag import index_chunks, sha256_text

BACN = "https://www.bacn.gov.py/leyes-paraguayas"
CSJ_LEG = "https://www.csj.gov.py/legislacion/"
CSJ_JURIS = "https://www.csj.gov.py/jurisprudencia/"
EDITOR = "LEX IA Paraguay (material de referencia del producto)"

NOTA = ("Síntesis de referencia del producto. El texto íntegro y la vigencia deben "
        "verificarse en la fuente oficial antes de citarlo en un escrito.")

FUENTES: list[dict] = [
    {
        "tipo": "norma",
        "titulo": "Constitución Nacional — acción de amparo",
        "norma": "Constitución Nacional de la República del Paraguay",
        "articulo": "art. 134",
        "estado_vigencia": "vigente",
        "vigencia_fecha": "1992-06-20",
        "fuente_url": "https://www.bacn.gov.py/leyes-paraguayas",
        "texto": (
            "El amparo procede ante un acto u omisión ilegítimo de autoridad o de particular que lesiona "
            "un derecho constitucional, cuando no existe otra vía idónea y la urgencia es manifiesta. "
            "El escrito individualiza el derecho conculcado, relata los hechos y pide el restablecimiento "
            "del derecho, con medida cautelar si corresponde."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código del Trabajo — preaviso",
        "norma": "Ley N° 213/93 (Código del Trabajo)",
        "articulo": "art. 87",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "El preaviso es de treinta días con menos de un año de servicio, cuarenta y cinco días de uno "
            "a cinco años, sesenta días entre cinco y diez años y noventa días con más de diez años. "
            "Si el empleador no otorga el preaviso, corresponde su compensación en dinero."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código del Trabajo — indemnización por despido injustificado",
        "norma": "Ley N° 213/93 (Código del Trabajo)",
        "articulo": "art. 91",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "En el despido injustificado corresponde una indemnización de quince jornales por cada año de "
            "servicio hasta cinco años y de doce jornales por cada año que exceda ese plazo, además del "
            "preaviso del art. 87 cuando no fue otorgado."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código del Trabajo — vacaciones",
        "norma": "Ley N° 213/93 (Código del Trabajo)",
        "articulo": "art. 218",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "Las vacaciones son de doce días hábiles por cada año de servicio, proporcionales cuando no se "
            "completó el año trabajado."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código del Trabajo — aguinaldo",
        "norma": "Ley N° 213/93 (Código del Trabajo)",
        "articulo": "art. 243",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "El aguinaldo equivale a un doceavo del total de remuneraciones devengadas en el año por cada "
            "mes trabajado y se abona antes del 31 de diciembre."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código Procesal Civil — cómputo de plazos",
        "norma": "Ley N° 1337/88 (Código Procesal Civil)",
        "articulo": "art. 148",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": CSJ_LEG,
        "texto": (
            "Los plazos se cuentan en días hábiles: se excluyen sábados, domingos y feriados oficiales de la "
            "Corte Suprema de Justicia. El vencimiento opera a las 18:00 hs de Paraguay y, si el plazo cae en "
            "día inhábil, se corre al siguiente día hábil."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código Procesal Civil — excepciones previas",
        "norma": "Ley N° 1337/88 (Código Procesal Civil)",
        "articulo": "art. 226",
        "estado_vigencia": "vigente",
        "vigencia_fecha": None,
        "fuente_url": CSJ_LEG,
        "texto": (
            "La contestación de la demanda reconoce o niega punto por punto cada hecho y opone las "
            "excepciones previas que correspondan, con fundamento en los artículos concretos del Código "
            "Civil y del Código Procesal Civil."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código Civil — obligación alimentaria",
        "norma": "Ley N° 1680/01 (que modifica la Ley N° 1183/85, Código Civil)",
        "articulo": "arts. 94 y ss.",
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "La obligación alimentaria se rige por el Código Civil. Se acredita el vínculo de filiación, las "
            "necesidades del alimentado y la capacidad económica del obligado, y puede pedirse cuota "
            "provisoria desde la presentación de la demanda."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Código Civil — usucapión",
        "norma": "Ley N° 1680/01 (que modifica la Ley N° 1183/85, Código Civil)",
        "articulo": "arts. 1979 y ss.",
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "La usucapión se regula en los arts. 1979 y siguientes del Código Civil. Se deben probar la "
            "posesión, el ánimo de dueño, la continuidad y la pacificidad durante el plazo legal, e "
            "individualizar el inmueble con fracción, superficie, linderos y datos catastrales."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Arancel de honorarios profesionales",
        "norma": "Ley N° 1376/88 (modificada por Ley N° 4590/12)",
        "articulo": None,
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "El arancel de honorarios profesionales rige los montos mínimos y máximos de los honorarios del "
            "abogado. Los cálculos del producto aplican la escala del arancel sobre el monto base y "
            "requieren la verificación del profesional sobre la norma vigente y el criterio judicial."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Protección de datos personales — régimen general",
        "norma": "Ley N° 1969/02",
        "articulo": None,
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "nota": ("El material de origen del producto menciona también la Ley N° 7593/2025 sobre protección de "
                 "datos personales. Ambas referencias deben conciliarse con la fuente oficial antes de citar."),
        "texto": (
            "El tratamiento de datos personales se sujeta al régimen de protección de datos vigente en "
            "Paraguay, que exige finalidad determinada, consentimiento o base legal, seguridad de la "
            "información y derechos del titular."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Protección de datos personales — ley mencionada en el protocolo del asistente",
        "norma": "Ley N° 7593/2025",
        "articulo": None,
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "nota": ("Referencia tomada del protocolo del asistente de la app. Requiere confirmación de número, "
                 "vigencia y texto en el BACN."),
        "texto": (
            "Norma de protección de datos personales citada por el protocolo del asistente LEX IA. Su "
            "aplicación a expedientes y documentos de clientes debe verificarse antes de invocarla."
        ),
    },
    {
        "tipo": "norma",
        "titulo": "Secreto profesional del abogado",
        "norma": "Ley N° 1333/98",
        "articulo": None,
        "estado_vigencia": "verificar",
        "vigencia_fecha": None,
        "fuente_url": BACN,
        "texto": (
            "El abogado tiene el deber de reserva sobre los hechos conocidos por su actuación profesional. "
            "El secreto profesional alcanza a los documentos y comunicaciones del cliente."
        ),
    },
    {
        "tipo": "procedimiento",
        "titulo": "Plazos procesales: cómputo en días hábiles",
        "norma": "Ley N° 1337/88 (Código Procesal Civil)",
        "articulo": "art. 148",
        "estado_vigencia": "vigente",
        "fuente_url": CSJ_LEG,
        "texto": (
            "Para computar un plazo: identificar el auto o acto que lo abre, contar sólo días hábiles, "
            "excluir sábados, domingos y feriados oficiales de la CSJ, y verificar si existe feria judicial "
            "o suspensión por acordada. El vencimiento se registra a las 18:00 hs del día hábil resultante."
        ),
    },
    {
        "tipo": "procedimiento",
        "titulo": "Guía: contrato de alquiler",
        "norma": None,
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Revisar el contrato: plazo, canon, ajuste y garantía. Guardar los recibos de pago y el "
            "inventario del inmueble. Ante falta de pago, el camino es la intimación fehaciente y luego el "
            "juicio de desalojo; la restitución se ejecuta con orden judicial, nunca por mano propia."
        ),
    },
    {
        "tipo": "procedimiento",
        "titulo": "Guía: reclamo de consumo",
        "norma": None,
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Conservar la factura y el comprobante del reclamo. Presentar el reclamo por escrito y guardar la "
            "constancia. Si no hay respuesta, acudir a la vía administrativa y luego a la judicial."
        ),
    },
    {
        "tipo": "procedimiento",
        "titulo": "Guía: carta documento y notas de reclamo",
        "norma": None,
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Relatar los hechos con fechas y montos, indicar qué se pide concretamente y el plazo para "
            "responder, enviar por medio fehaciente y guardar la constancia de envío."
        ),
    },
    {
        "tipo": "procedimiento",
        "titulo": "Guía: urgencias penales y riesgo actual",
        "norma": None,
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": "https://www.pj.gov.py/",
        "texto": (
            "Ante riesgo actual, llamar al 911 o acudir a la comisaría más cercana de inmediato. Pedir "
            "constancia de la denuncia y el número de causa, y luego buscar asesoramiento jurídico."
        ),
    },
    {
        "tipo": "plantilla",
        "titulo": "Modelo: demanda laboral",
        "norma": "Ley N° 213/93 (Código del Trabajo)",
        "articulo": "arts. 87, 91, 218 y 243",
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Estructura: sumilla «DEMANDA LABORAL», juzgado y carátula; individualización del trabajador y "
            "del empleador; relación laboral (ingreso, cargo, salario, jornada, modalidad); hechos con "
            "fechas; fundamentos de derecho (arts. 87, 91, 218 y 243 del Código del Trabajo); liquidación "
            "detallada de preaviso, indemnización, vacaciones, aguinaldo y salarios adeudados; ofrecimiento "
            "de pruebas; petitorio numerado; firma y matrícula profesional."
        ),
    },
    {
        "tipo": "plantilla",
        "titulo": "Modelo: demanda de alimentos",
        "norma": "Ley N° 1680/01 (Código Civil)",
        "articulo": "arts. 94 y ss.",
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Estructura: sumilla «DEMANDA DE ALIMENTOS»; individualización del niño, niña o adolescente y de "
            "quien lo representa; vínculo de filiación y datos del obligado; necesidades del alimentado y "
            "capacidad económica del obligado; fundamentos de derecho con artículos concretos; cuota "
            "provisoria; ofrecimiento de pruebas; petitorio y medidas de garantía; firma y matrícula."
        ),
    },
    {
        "tipo": "plantilla",
        "titulo": "Modelo: contestación de demanda",
        "norma": "Ley N° 1337/88 (Código Procesal Civil)",
        "articulo": "art. 226",
        "estado_vigencia": None,
        "fuente_url": CSJ_LEG,
        "texto": (
            "Estructura: sumilla «CONTESTA DEMANDA», juzgado y carátula; individualización del demandado; "
            "contestación punto por punto con reconocimiento o negación de cada hecho; excepciones previas; "
            "fundamentos de derecho con artículos concretos; ofrecimiento de pruebas; petitorio de rechazo "
            "con costas; firma y matrícula profesional."
        ),
    },
    {
        "tipo": "plantilla",
        "titulo": "Modelo: acción de amparo",
        "norma": "Constitución Nacional",
        "articulo": "art. 134",
        "estado_vigencia": None,
        "fuente_url": "https://www.bacn.gov.py/leyes-paraguayas",
        "texto": (
            "Estructura: sumilla «ACCIÓN DE AMPARO», juzgado y carátula; individualización del amparista y de "
            "la autoridad o particular demandado; derecho constitucional conculcado (art. 134 CN); hechos y "
            "descripción del acto u omisión ilegítima; admisibilidad (inexistencia de otra vía idónea y "
            "urgencia); ofrecimiento de pruebas; petitorio con medida cautelar si corresponde; firma y "
            "matrícula."
        ),
    },
    {
        "tipo": "plantilla",
        "titulo": "Modelo: denuncia penal",
        "norma": "Código Procesal Penal",
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": CSJ_LEG,
        "texto": (
            "Estructura: sumilla «DENUNCIA PENAL» y destinatario (Agente Fiscal o Juzgado Penal); "
            "individualización del denunciante y del sindicado si se conoce; relato circunstanciado del hecho "
            "(tiempo, lugar y modo de ejecución); calificación jurídica provisional; elementos de convicción; "
            "petitorio con diligencias solicitadas; firma y matrícula."
        ),
    },
    {
        "tipo": "glosario",
        "titulo": "Glosario jurídico paraguayo",
        "norma": None,
        "articulo": None,
        "estado_vigencia": None,
        "fuente_url": BACN,
        "texto": (
            "Amparo: acción constitucional frente a un acto u omisión ilegítimo que lesiona derechos, cuando "
            "no existe otra vía idónea y la urgencia es manifiesta (art. 134 CN). Usucapión: modo de adquirir "
            "el dominio por la posesión continuada durante el plazo legal (arts. 1979 y ss. CC). Preaviso: "
            "aviso previo que el empleador debe dar antes del despido (art. 87 CT). Indemnización: "
            "compensación por despido injustificado calculada por año de servicio (art. 91 CT). Aguinaldo: un "
            "doceavo de las remuneraciones devengadas por cada mes trabajado (art. 243 CT). Vacaciones: doce "
            "días hábiles por año de servicio (art. 218 CT). Rebeldía: situación del demandado que no "
            "comparece en plazo. Prescripción: extinción de la acción por el transcurso del tiempo. "
            "Caducidad: pérdida del derecho por no ejercerlo en el plazo perentorio. Tercería: intervención "
            "de un tercero que alega derecho propio sobre bienes discutidos. Sumilla: rótulo breve que "
            "encabeza un escrito judicial. Carátula: identificación del expediente con partes y objeto. "
            "Secreto profesional: deber de reserva del abogado (Ley 1333/98)."
        ),
    },
    {
        "tipo": "jurisprudencia",
        "titulo": "Referencia sin identificación de fallo: admisibilidad del amparo",
        "norma": "Constitución Nacional",
        "articulo": "art. 134",
        "estado_vigencia": None,
        "fuente_url": CSJ_JURIS,
        "nota": ("Referencia temática del material del producto. No identifica tribunal, fecha ni número de "
                 "fallo: NO debe citarse como precedente. El corpus de jurisprudencia está vacío hasta que se "
                 "ingesten fallos oficiales completos."),
        "texto": (
            "Criterio temático sobre urgencia y ausencia de otra vía idónea en la acción de amparo. La "
            "referencia no contiene tribunal, fecha, carátula ni número de acuerdo y sentencia, por lo que no "
            "es citable como precedente."
        ),
    },
]


def seed(conn) -> dict:
    """Carga idempotente del corpus público de referencia."""
    insertadas = 0
    for ficha in FUENTES:
        digest = sha256_text(f"{ficha['titulo']}|{ficha.get('texto', '')}")
        existing = conn.execute(
            "SELECT id, sha256 FROM sources WHERE org_id IS NULL AND titulo = ?", (ficha["titulo"],)
        ).fetchone()
        if existing and existing["sha256"] == digest:
            continue
        if existing:
            source_id = existing["id"]
            conn.execute(
                "UPDATE sources SET tipo=?, norma=?, articulo=?, estado_vigencia=?, vigencia_fecha=?,"
                " fuente_url=?, nota=?, editor=?, version=version+1, sha256=? WHERE id=?",
                (ficha["tipo"], ficha.get("norma"), ficha.get("articulo"),
                 ficha.get("estado_vigencia") or "no_aplica", ficha.get("vigencia_fecha"),
                 ficha.get("fuente_url"), ficha.get("nota"), EDITOR, digest, source_id),
            )
        else:
            cursor = conn.execute(
                "INSERT INTO sources (org_id, tipo, titulo, norma, articulo, jurisdiccion, estado_vigencia,"
                " vigencia_fecha, editor, fuente_url, version, sha256, nota, created_at)"
                " VALUES (NULL,?,?,?,?,'PY',?,?,?,?,1,?,?,?)",
                (ficha["tipo"], ficha["titulo"], ficha.get("norma"), ficha.get("articulo"),
                 ficha.get("estado_vigencia") or "no_aplica", ficha.get("vigencia_fecha"), EDITOR,
                 ficha.get("fuente_url"), digest, ficha.get("nota") or NOTA, now()),
            )
            source_id = cursor.lastrowid
        index_chunks(conn, "corpus", source_id, None, [(None, f"{ficha['titulo']}\n\n{ficha['texto']}")])
        insertadas += 1
    return {"fuentes_indexadas": insertadas, "total_fuentes": len(FUENTES)}
