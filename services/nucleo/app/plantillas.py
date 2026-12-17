"""Plantillas aprobadas del redactor judicial (material del producto)."""

PLANTILLAS = [
    {
        "id": "p1",
        "nombre": "Demanda laboral",
        "fuero": "Laboral",
        "sumilla": "DEMANDA LABORAL",
        "estructura": [
            "Encabezamiento: sumilla «DEMANDA LABORAL», juzgado y carátula",
            "Individualización del trabajador y del empleador",
            "Relación laboral: fecha de ingreso, cargo, salario, jornada y modalidad",
            "Hechos: despido o incumplimiento, con fechas",
            "Fundamentos de derecho (Código del Trabajo, arts. 87, 91, 218 y 243)",
            "Liquidación detallada: preaviso, indemnización, vacaciones, aguinaldo y salarios adeudados",
            "Ofrecimiento de pruebas: documental, confesional, testifical, pericial e informativa",
            "Petitorio numerado",
            "Firma, nombre y matrícula profesional",
        ],
    },
    {
        "id": "p2",
        "nombre": "Demanda de alimentos",
        "fuero": "Niñez y Adolescencia",
        "sumilla": "DEMANDA DE ALIMENTOS",
        "estructura": [
            "Encabezamiento: sumilla «DEMANDA DE ALIMENTOS», juzgado y carátula",
            "Individualización del niño, niña o adolescente y de quien lo representa",
            "Vínculo de filiación y datos del obligado",
            "Necesidades del alimentado y capacidad económica del obligado",
            "Fundamentos de derecho con artículos concretos",
            "Cuota provisoria (arts. 94 y ss. de la Ley 1680/01)",
            "Ofrecimiento de pruebas: documental, confesional, testifical e informativa",
            "Petitorio y medidas de garantía",
            "Firma, nombre y matrícula profesional",
        ],
    },
    {
        "id": "p3",
        "nombre": "Denuncia penal",
        "fuero": "Penal",
        "sumilla": "DENUNCIA PENAL",
        "estructura": [
            "Encabezamiento: sumilla «DENUNCIA PENAL» y destinatario (Agente Fiscal o Juzgado Penal)",
            "Individualización del denunciante y del sindicado, si se conoce",
            "Relato circunstanciado del hecho: tiempo, lugar y modo de ejecución",
            "Calificación jurídica provisional",
            "Elementos de convicción ofrecidos",
            "Petitorio: inicio de la investigación y diligencias solicitadas",
            "Firma, nombre y matrícula profesional",
        ],
    },
    {
        "id": "p4",
        "nombre": "Contestación de demanda",
        "fuero": "Civil y Comercial",
        "sumilla": "CONTESTA DEMANDA",
        "estructura": [
            "Encabezamiento: sumilla «CONTESTA DEMANDA», juzgado y carátula",
            "Individualización del demandado",
            "Contestación punto por punto: reconocimiento o negación de cada hecho",
            "Excepciones previas que correspondan (art. 226 CPC)",
            "Fundamentos de derecho con artículos concretos del Código Civil y del Código Procesal Civil",
            "Ofrecimiento de pruebas: documental, confesional, testifical, pericial e informativa",
            "Petitorio: rechazo de la demanda con costas",
            "Firma, nombre y matrícula profesional",
        ],
    },
    {
        "id": "p5",
        "nombre": "Acción de amparo",
        "fuero": "Constitucional",
        "sumilla": "ACCIÓN DE AMPARO",
        "estructura": [
            "Encabezamiento: sumilla «ACCIÓN DE AMPARO», juzgado y carátula",
            "Individualización del amparista y de la autoridad o particular demandado",
            "Derecho constitucional conculcado (art. 134 CN)",
            "Hechos y descripción del acto u omisión ilegítima",
            "Admisibilidad: inexistencia de otra vía idónea y urgencia",
            "Ofrecimiento de pruebas",
            "Petitorio: amparo urgente y medida cautelar si corresponde",
            "Firma, nombre y matrícula profesional",
        ],
    },
]


def buscar(plantilla_id: str) -> dict | None:
    return next((p for p in PLANTILLAS if p["id"] == plantilla_id), None)
