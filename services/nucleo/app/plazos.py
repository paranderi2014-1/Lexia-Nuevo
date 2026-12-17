"""Agente de plazos procesales: cálculo explícito y auditable.

No adivina: cada día descartado queda listado con su motivo, y el resultado
declara sus supuestos para que el profesional los confirme.
"""

from datetime import date, timedelta

# Feriados nacionales de referencia usados por el producto (material existente
# de la app). Se pueden ampliar por API con acordadas y ferias judiciales.
FERIADOS_NACIONALES = [
    ("2026-01-01", "Año Nuevo"),
    ("2026-03-01", "Día de los Héroes"),
    ("2026-04-02", "Jueves Santo"),
    ("2026-04-03", "Viernes Santo"),
    ("2026-05-01", "Día del Trabajador"),
    ("2026-05-14", "Independencia Nacional"),
    ("2026-05-15", "Independencia Nacional"),
    ("2026-06-12", "Paz del Chaco"),
    ("2026-08-15", "Fundación de Asunción"),
    ("2026-09-29", "Batalla de Boquerón"),
    ("2026-12-08", "Virgen de Caacupé"),
    ("2026-12-25", "Navidad"),
]

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def seed_holidays(conn) -> int:
    total = 0
    for fecha, nombre in FERIADOS_NACIONALES:
        conn.execute(
            "INSERT OR IGNORE INTO holidays (fecha, nombre, ambito, fuente) VALUES (?,?,?,?)",
            (fecha, nombre, "nacional", "Calendario de referencia del producto (verificar acordada CSJ)"),
        )
        total += 1
    return total


def _parse(value: str) -> date:
    return date.fromisoformat(value)


def calcular(conn, fecha_inicio: str, dias: int, tipo: str = "habiles", motivo: str | None = None) -> dict:
    if dias <= 0:
        raise ValueError("La cantidad de días debe ser mayor a cero")
    if tipo not in {"habiles", "corridos"}:
        raise ValueError("El tipo de días debe ser 'habiles' o 'corridos'")
    inicio = _parse(fecha_inicio)
    feriados = {row["fecha"]: row["nombre"] for row in conn.execute("SELECT fecha, nombre FROM holidays")}
    descartados: list[dict] = []
    contados = 0
    cursor = inicio
    if tipo == "corridos":
        vencimiento = inicio + timedelta(days=dias)
        return {
            "fecha_inicio": inicio.isoformat(),
            "dias": dias,
            "tipo": tipo,
            "fecha_vencimiento": vencimiento.isoformat(),
            "dia_semana": DIAS[vencimiento.weekday()],
            "dias_descartados": [],
            "supuestos": [
                "Cómputo en días corridos: se suman días calendario sin excluir inhábiles.",
                "Verificar si la norma procesal aplicable ordena días hábiles.",
            ],
            "motivo": motivo,
        }
    while contados < dias:
        cursor += timedelta(days=1)
        iso = cursor.isoformat()
        if cursor.weekday() >= 5:
            descartados.append({"fecha": iso, "motivo": "fin de semana", "dia": DIAS[cursor.weekday()]})
            continue
        if iso in feriados:
            descartados.append({"fecha": iso, "motivo": f"feriado: {feriados[iso]}", "dia": DIAS[cursor.weekday()]})
            continue
        contados += 1
    return {
        "fecha_inicio": inicio.isoformat(),
        "dias": dias,
        "tipo": tipo,
        "fecha_vencimiento": cursor.isoformat(),
        "dia_semana": DIAS[cursor.weekday()],
        "dias_descartados": descartados,
        "supuestos": [
            "Cómputo en días hábiles administrativos/judiciales: se excluyen sábados, domingos y feriados cargados.",
            "El vencimiento se entiende a las 18:00 hs de Paraguay (criterio configurado en el producto).",
            "No se aplican ferias judiciales ni suspensiones por acordada salvo que se carguen como feriados.",
            "La fecha de inicio no se cuenta; el primer día hábil siguiente es el día 1.",
        ],
        "motivo": motivo,
    }
