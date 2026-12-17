"""Pruebas del núcleo multiagente (unidad + API)."""

import io
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import agents, auth, config, documents, plazos, rag  # noqa: E402
from app.db import get_db, init_schema, now  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402


@pytest.fixture()
def entorno(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(config, "UPLOAD_DIR", tmp_path / "uploads")
    monkeypatch.setattr(config, "TOKEN_SECRET", "clave-de-prueba")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    with get_db() as conn:
        init_schema(conn)
    return tmp_path


@pytest.fixture()
def client(entorno):
    with TestClient(fastapi_app) as test_client:
        yield test_client


def login(client, email=None, password=None):
    response = client.post("/api/auth/login", json={
        "email": email or config.SEED_ADMIN_EMAIL,
        "password": password or config.SEED_ADMIN_PASSWORD,
    })
    assert response.status_code == 200, response.text
    token = response.json()["token"]
    return {"Authorization": f"Bearer {token}"}, response.json()["user"]


# --------------------------------------------------------------- plazos


def test_plazos_habiles_con_feriados(client):
    headers, _ = login(client)
    response = client.post("/api/plazos/calcular", json={
        "fecha_inicio": "2026-12-07", "dias": 5, "tipo": "habiles", "motivo": "traslado",
    }, headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["fecha_vencimiento"] == "2026-12-15"
    assert any(d["fecha"] == "2026-12-08" for d in data["dias_descartados"])
    assert any("18:00" in s for s in data["supuestos"])


def test_plazos_corridos(client):
    headers, _ = login(client)
    response = client.post("/api/plazos/calcular", json={
        "fecha_inicio": "2026-12-07", "dias": 10, "tipo": "corridos",
    }, headers=headers)
    assert response.json()["fecha_vencimiento"] == "2026-12-17"


# --------------------------------------------------------------- recuperación


def test_recuperacion_normativa(client):
    headers, _ = login(client)
    response = client.get("/api/fuentes", params={"q": "indemnización por despido injustificado"}, headers=headers)
    assert response.status_code == 200
    resultados = response.json()["resultados"]
    assert resultados, "el corpus debe recuperar pasajes"
    assert any("art. 91" in (r.get("articulo") or "") for r in resultados)


def test_jurisprudencia_sin_inventar(client):
    headers, _ = login(client)
    response = client.get("/api/fuentes", params={"q": "amparo urgencia precedente"}, headers=headers)
    assert response.status_code == 200
    with get_db() as conn:
        resultado = agents.buscar_jurisprudencia(conn, 1, "amparo urgencia")
    assert resultado["corpus_vacio"] is True
    assert "no se citan acuerdos y sentencias" in resultado["mensaje"].lower()


def test_interpretacion_separa_texto_e_inferencia():
    vacio = agents.interpretar([], None)
    assert vacio["vacios"] and vacio["texto_expreso"] == []


# --------------------------------------------------------------- verificación


def test_citas_detecta_referencias():
    citas = agents.extraer_citas("Conforme la Ley 213/93 y el art. 91 del Código del Trabajo.")
    valores = {c["valor"] for c in citas}
    assert "Ley 213/93" in valores
    assert "art. 91" in valores


def test_verificacion_de_citas_contra_corpus(client):
    headers, _ = login(client)
    with get_db() as conn:
        verificadas = agents.verificar_citas(
            conn, agents.extraer_citas("Ley 213/93, art. 91 y Acuerdo y Sentencia N° 1234/2020")
        )
    por_valor = {v["valor"]: v for v in verificadas}
    assert por_valor["Ley 213/93"]["verificada"] is True
    assert por_valor["art. 91"]["verificada"] is True
    assert por_valor["Acuerdo y Sentencia 1234/2020"]["verificada"] is False


def test_deteccion_alucinaciones():
    citas = [{"tipo": "fallo", "valor": "Acuerdo y Sentencia 9/2020", "verificada": False}]
    resultado = agents.detectar_alucinaciones("La jurisprudencia pacífica siempre ampara al trabajador.", citas)
    assert resultado["nivel"] == "alto"
    assert len(resultado["hallazgos"]) >= 2


def test_verificacion_dominios_oficiales():
    resultado = agents.verificar_fuentes([
        {"titulo": "Ficha oficial", "fuente_url": "https://www.bacn.gov.py/leyes-paraguayas", "estado_vigencia": "vigente"},
        {"titulo": "Blog", "fuente_url": "https://ejemplo.com/ley", "estado_vigencia": "vigente"},
    ])
    assert resultado["fuentes_oficiales"] == 1
    assert any("no oficial" in h["detalle"] for h in resultado["hallazgos"])


# --------------------------------------------------------------- redacción


def test_validador_detecta_secciones_faltantes():
    from app import plantillas

    plantilla = plantillas.buscar("p1")
    resultado = agents.validar_documento("DEMANDA LABORAL", plantilla)
    assert resultado["secciones_faltantes"]
    assert resultado["apto_para_revision"] is False


def test_borrador_con_campos_pendientes(client):
    headers, _ = login(client)
    response = client.post("/api/borradores", json={"plantilla_id": "p1", "hechos": ""}, headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["estado"] == "PENDIENTE_REVISION"
    assert data["campos_pendientes"], "debe declarar campos pendientes"
    assert "PENDIENTE" in data["contenido"]
    assert data["validacion"]["citas_detectadas"] or data["fuentes"]


def test_aprobacion_humana_obligatoria(client):
    headers, _ = login(client)
    borrador = client.post("/api/borradores", json={"plantilla_id": "p5", "hechos": "Relato de prueba"},
                           headers=headers).json()

    ciudadano = client.post("/api/auth/registro", json={
        "email": "ciudadano@ejemplo.com", "password": "clave-segura-123", "nombre": "Ciudadano",
    }).json()
    headers_ciudadano = {"Authorization": f"Bearer {ciudadano['token']}"}
    negado = client.post(f"/api/borradores/{borrador['id']}/aprobar",
                         json={"decision": "APROBADO"}, headers=headers_ciudadano)
    assert negado.status_code == 403

    aprobado = client.post(f"/api/borradores/{borrador['id']}/aprobar",
                           json={"decision": "APROBADO", "comentario": "Revisado"}, headers=headers)
    assert aprobado.status_code == 200
    assert aprobado.json()["estado"] == "APROBADO"

    presentar = client.post(f"/api/borradores/{borrador['id']}/presentar", headers=headers)
    assert presentar.status_code == 409


# --------------------------------------------------------------- documentos


def test_extraccion_docx_y_txt():
    from docx import Document

    buffer = io.BytesIO()
    doc = Document()
    doc.add_paragraph("Escrito de prueba con fecha 12/03/2026 y monto Gs. 5.000.000.")
    doc.save(buffer)
    extraido = documents.extraer("prueba.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", buffer.getvalue())
    assert extraido["estado"] == "indexado"
    assert "12/03/2026" in extraido["pages"][0][1]

    texto = documents.extraer("nota.txt", "text/plain", b"Contenido simple")
    assert texto["metodo"] == "texto_plano"


def test_pdf_invalido_declara_error():
    extraido = documents.extraer("roto.pdf", "application/pdf", b"no soy un pdf")
    assert extraido["estado"] in {"error_lectura", "requiere_ocr"}


def test_carga_documental_y_analisis(client):
    headers, _ = login(client)
    expediente = client.post("/api/expedientes", json={
        "caratula": "Prueba interna c/ Prueba s/ Cobro", "fuero": "Civil y Comercial",
    }, headers=headers).json()

    contenido = (
        "ACTA DE AUDIENCIA\n\n"
        "En Asunción, a 12 de marzo de 2026, se deja constancia de la audiencia.\n\n"
        "El actor reclama la suma de Gs. 5.000.000 y la demandada ofrece Gs. 3.000.000.\n\n"
        "Expediente N° 1234/2026.\n"
    )
    subida = client.post(
        f"/api/expedientes/{expediente['id']}/documentos",
        files={"archivo": ("acta.txt", contenido.encode(), "text/plain")},
        headers=headers,
    )
    assert subida.status_code == 200, subida.text
    doc_id = subida.json()["id"]
    assert subida.json()["pasajes"] > 0

    analisis = client.post(f"/api/documentos/{doc_id}/analisis", headers=headers)
    assert analisis.status_code == 200, analisis.text
    data = analisis.json()
    assert any(e["fecha"] == "2026-03-12" for e in data["cronologia"])
    assert data["datos_clave"]["montos"]
    assert data["vacios"] is not None

    consulta = client.post(f"/api/documentos/{doc_id}/consulta",
                           json={"pregunta": "audiencia"}, headers=headers)
    assert consulta.status_code == 200
    assert consulta.json()["pasajes"]
    assert consulta.json()["pasajes"][0]["pagina"] is not None

    assert client.delete(f"/api/expedientes/{expediente['id']}", headers=headers).status_code == 200


# --------------------------------------------------------------- orquestación


def test_orquestador_plan_y_trazabilidad(client):
    headers, _ = login(client)
    respuesta = client.post("/api/consultas", json={
        "consulta": "¿Qué indemnización corresponde por despido injustificado?",
    }, headers=headers)
    assert respuesta.status_code == 200, respuesta.text
    data = respuesta.json()
    assert data["clasificacion"]["materia"] == "laboral"
    assert len(data["plan"]) >= 6
    assert data["requiere_revision"] is True
    assert data["generacion"] == "recuperacion_documental"
    assert data["verificacion"]["nivel_confianza"] in {"media", "baja", "insuficiente"}
    assert data["respuesta"]["fuentes"]

    traza = client.get(f"/api/consultas/{data['id']}", headers=headers)
    assert traza.status_code == 200
    assert traza.json()["plan"][0]["agente"] == "orquestador"


def test_clasificacion_materia_y_tipo():
    from app import orchestrator

    clasificacion = orchestrator.clasificar("Necesito calcular el plazo para contestar la demanda")
    assert clasificacion["tipo"] == "plazos"
    assert clasificacion["jurisdiccion"] == "PY"


def test_consulta_sin_respaldo_declara_vacio(client):
    headers, _ = login(client)
    respuesta = client.post("/api/consultas", json={
        "consulta": "Régimen de patentes de embarcaciones deportivas en el lago Ypacaraí",
    }, headers=headers)
    assert respuesta.status_code == 200
    data = respuesta.json()
    if not data["respuesta"]["fuentes"]:
        assert data["verificacion"]["nivel_confianza"] == "insuficiente"
        assert "No hay pasajes suficientes" in data["respuesta"]["resumen"]


# --------------------------------------------------------------- seguridad


def test_aislamiento_entre_organizaciones(client):
    headers, admin = login(client)
    expediente = client.post("/api/expedientes", json={
        "caratula": "Confidencial c/ Tercero s/ Daños", "fuero": "Civil y Comercial",
    }, headers=headers).json()
    subida = client.post(
        f"/api/expedientes/{expediente['id']}/documentos",
        files={"archivo": ("secreto.txt", b"Documento reservado del cliente", "text/plain")},
        headers=headers,
    ).json()

    with get_db() as conn:
        org_id = conn.execute(
            "INSERT INTO organizations (nombre, created_at) VALUES ('Otro estudio', ?)", (now(),)
        ).lastrowid
        auth.create_user(conn, org_id, "otro@estudio.com", "Otro abogado", "ABOGADO", "clave-otro-123")

    otro = client.post("/api/auth/login", json={"email": "otro@estudio.com", "password": "clave-otro-123"}).json()
    headers_otro = {"Authorization": f"Bearer {otro['token']}"}

    assert client.get(f"/api/documentos/{subida['id']}", headers=headers_otro).status_code == 404
    assert client.get(f"/api/expedientes/{expediente['id']}/documentos", headers=headers_otro).status_code == 404
    visibles = client.get("/api/expedientes", headers=headers_otro).json()["expedientes"]
    assert visibles == []


def test_requiere_autenticacion(client):
    assert client.get("/api/agentes").status_code == 401
    assert client.get("/api/agentes", headers={"Authorization": "Bearer invalido"}).status_code == 401


def test_auditoria_registra_operaciones(client):
    headers, _ = login(client)
    eventos = client.get("/api/auditoria", headers=headers).json()["eventos"]
    assert any(e["accion"] == "sesion.iniciada" for e in eventos)


def test_registro_agentes_trazabilidad(client):
    headers, _ = login(client)
    data = client.get("/api/agentes", headers=headers).json()
    assert data["resumen"]["total"] == 54
    for agente in data["agentes"]:
        assert agente["estado"] in agents.ESTADOS
        if agente["estado"] in {"implementado", "parcial"}:
            assert agente["componente"] and agente["prueba"]
        else:
            assert agente["justificacion"]


def test_metricas(client):
    headers, _ = login(client)
    data = client.get("/api/metricas", headers=headers).json()
    assert data["corpus"]["fuentes"] > 0
    assert data["generacion"] in {"recuperacion_documental", "gemini"}
