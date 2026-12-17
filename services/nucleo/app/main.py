"""API del núcleo multiagente jurídico de LEX IA PARAGUAY."""

import hashlib
import json
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import agents, auth, config, corpus, documents, orchestrator, plantillas, plazos
from .db import audit, connect, get_db, init_schema, loads, now
from .rag import corpus_stats, index_chunks, index_document, search

MAX_UPLOAD = 15 * 1024 * 1024


def _sembrar(conn) -> None:
    existing = conn.execute("SELECT id FROM organizations ORDER BY id LIMIT 1").fetchone()
    if existing:
        org_id = existing["id"]
    else:
        org_id = conn.execute(
            "INSERT INTO organizations (nombre, created_at) VALUES (?,?)",
            ("LEX IA Paraguay", now()),
        ).lastrowid
    if not conn.execute("SELECT id FROM users WHERE email = ?", (config.SEED_ADMIN_EMAIL,)).fetchone():
        auth.create_user(conn, org_id, config.SEED_ADMIN_EMAIL, "Administración LEX IA", "ADMIN",
                         config.SEED_ADMIN_PASSWORD)
    if not conn.execute("SELECT id FROM users WHERE email = ?", (config.SEED_ABOGADO_EMAIL,)).fetchone():
        auth.create_user(conn, org_id, config.SEED_ABOGADO_EMAIL, "Abogado de guardia", "ABOGADO",
                         config.SEED_ABOGADO_PASSWORD)
    corpus.seed(conn)
    plazos.seed_holidays(conn)


@asynccontextmanager
async def lifespan(app: FastAPI):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with get_db() as conn:
        init_schema(conn)
        _sembrar(conn)
    yield


app = FastAPI(title="LEX IA Paraguay — Núcleo multiagente", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Usuario = Depends(auth.current_user)


# ------------------------------------------------------------------ modelos


class LoginIn(BaseModel):
    email: str
    password: str


class RegistroIn(BaseModel):
    email: str
    password: str = Field(min_length=8)
    nombre: str = Field(min_length=2)


class ConsultaIn(BaseModel):
    consulta: str = Field(min_length=5)
    materia: str | None = None
    expediente_id: int | None = None


class ExpedienteIn(BaseModel):
    caratula: str = Field(min_length=3)
    numero: str | None = None
    juzgado: str | None = None
    fuero: str = "Civil y Comercial"
    cliente: str | None = None
    estado: str = "En trámite"
    proximo_vencimiento: str | None = None


class BorradorIn(BaseModel):
    plantilla_id: str
    hechos: str = ""
    expediente_id: int | None = None
    materia: str | None = None


class AprobacionIn(BaseModel):
    decision: str
    comentario: str | None = None


class ConsultaDocumentoIn(BaseModel):
    pregunta: str = Field(min_length=3)


class PlazoIn(BaseModel):
    fecha_inicio: str
    dias: int = Field(gt=0, le=400)
    tipo: str = "habiles"
    motivo: str | None = None


class FeriadoIn(BaseModel):
    fecha: str
    nombre: str
    ambito: str = "nacional"
    fuente: str | None = None


# ------------------------------------------------------------------ utilidades


def _acceso_expediente(conn, user: dict, case_id: int) -> dict:
    row = conn.execute(
        "SELECT * FROM cases WHERE id = ? AND org_id = ?", (case_id, user["org_id"])
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Expediente no encontrado en su organización")
    return dict(row)


def _acceso_documento(conn, user: dict, doc_id: int) -> dict:
    row = conn.execute(
        "SELECT * FROM documents WHERE id = ? AND org_id = ?", (doc_id, user["org_id"])
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Documento no encontrado en su organización")
    doc = dict(row)
    if user["rol"] == "CIUDADANO" and doc["created_by"] != user["id"]:
        raise HTTPException(status_code=403, detail="No tiene permiso sobre este documento")
    audit(conn, user["org_id"], user["id"], "documento.accedido", "document", doc_id,
          {"nombre": doc["nombre"]})
    return doc


def _chunks_documento(conn, doc_id: int) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT ord, page, texto, len FROM chunks WHERE kind = 'documento' AND ref_id = ? ORDER BY ord",
        (doc_id,),
    ).fetchall()]


# ------------------------------------------------------------------ público


@app.get("/api/salud")
def salud():
    with get_db() as conn:
        stats = corpus_stats(conn)
        agentes = agents.resumen_registro()
    return {
        "estado": "ok",
        "servicio": "nucleo-multiagente",
        "generacion": config.generation_mode(),
        "corpus": stats,
        "agentes": agentes,
    }


@app.post("/api/auth/login")
def login(payload: LoginIn):
    with get_db() as conn:
        user = auth.authenticate(conn, payload.email, payload.password)
        audit(conn, user["org_id"], user["id"], "sesion.iniciada", "user", user["id"])
    return {"token": auth.create_token(user), "user": user}


@app.post("/api/auth/registro")
def registro(payload: RegistroIn):
    with get_db() as conn:
        if conn.execute("SELECT id FROM users WHERE email = ?", (payload.email.lower(),)).fetchone():
            raise HTTPException(status_code=409, detail="El correo ya está registrado")
        org = conn.execute("SELECT id FROM organizations ORDER BY id LIMIT 1").fetchone()
        user = auth.create_user(conn, org["id"], payload.email, payload.nombre, "CIUDADANO", payload.password)
        audit(conn, org["id"], user["id"], "usuario.registrado", "user", user["id"])
    return {"token": auth.create_token(user), "user": user}


@app.get("/api/auth/me")
def me(user: dict = Usuario):
    return user


# ------------------------------------------------------------------ agentes


@app.get("/api/agentes")
def listar_agentes(user: dict = Usuario):
    return {"resumen": agents.resumen_registro(), "agentes": agents.registro()}


@app.get("/api/agentes/{numero}")
def ver_agente(numero: int, user: dict = Usuario):
    item = next((a for a in agents.registro() if a["n"] == numero), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Agente no registrado")
    return item


# ------------------------------------------------------------------ fuentes


@app.get("/api/fuentes")
def listar_fuentes(user: dict = Usuario, q: str | None = None, tipo: str | None = None, limite: int = 50):
    with get_db() as conn:
        if q:
            pasajes = search(conn, q, kind="corpus", org_id=user["org_id"],
                             tipos=[tipo] if tipo else None, limit=limite)
            return {"modo": "busqueda", "resultados": pasajes}
        sql = "SELECT * FROM sources WHERE (org_id IS NULL OR org_id = ?)"
        params: list = [user["org_id"]]
        if tipo:
            sql += " AND tipo = ?"
            params.append(tipo)
        sql += " ORDER BY tipo, titulo LIMIT ?"
        params.append(limite)
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    return {"modo": "listado", "fuentes": rows, "corpus": corpus_stats(conn)}


@app.get("/api/fuentes/{source_id}/pasajes")
def pasajes_fuente(source_id: int, user: dict = Usuario, q: str | None = None):
    with get_db() as conn:
        source = conn.execute(
            "SELECT * FROM sources WHERE id = ? AND (org_id IS NULL OR org_id = ?)", (source_id, user["org_id"])
        ).fetchone()
        if source is None:
            raise HTTPException(status_code=404, detail="Fuente no encontrada")
        pasajes = [dict(r) for r in conn.execute(
            "SELECT id, ord, page, texto FROM chunks WHERE kind = 'corpus' AND ref_id = ? ORDER BY ord",
            (source_id,),
        ).fetchall()]
        if q:
            ranked = search(conn, q, kind="corpus", org_id=user["org_id"], limit=10)
            ids = {p["chunk_id"] for p in ranked if p["ref_id"] == source_id}
            pasajes = [p for p in pasajes if p["id"] in ids]
    return {"fuente": dict(source), "pasajes": pasajes}


@app.post("/api/fuentes")
def ingestar_fuente(
    archivo: UploadFile = File(...),
    titulo: str = Form(...),
    tipo: str = Form("norma"),
    norma: str = Form(""),
    articulo: str = Form(""),
    estado_vigencia: str = Form("verificar"),
    fuente_url: str = Form(""),
    user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO")),
):
    data = archivo.file.read()
    if len(data) > MAX_UPLOAD:
        raise HTTPException(status_code=413, detail="El archivo supera 15 MB")
    extraido = documents.extraer(archivo.filename or "documento", archivo.content_type, data)
    if extraido["estado"] != "indexado":
        raise HTTPException(status_code=422, detail=extraido["detalle"])
    digest = hashlib.sha256(data).hexdigest()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM sources WHERE org_id = ? AND sha256 = ?", (user["org_id"], digest)
        ).fetchone()
        if existing:
            return {"id": existing["id"], "duplicado": True}
        source_id = conn.execute(
            "INSERT INTO sources (org_id, tipo, titulo, norma, articulo, jurisdiccion, estado_vigencia,"
            " editor, fuente_url, version, sha256, nota, created_by, created_at)"
            " VALUES (?,?,?,?,?,'PY',?,?,?,1,?,?,?,?)",
            (user["org_id"], tipo, titulo, norma or None, articulo or None, estado_vigencia,
             user["org_nombre"], fuente_url or None, digest,
             "Ingesta propia de la organización: verificar contra la fuente oficial.", user["id"], now()),
        ).lastrowid
        total = index_chunks(conn, "corpus", source_id, user["org_id"], extraido["pages"])
        audit(conn, user["org_id"], user["id"], "fuente.ingerida", "source", source_id,
              {"titulo": titulo, "pasajes": total})
    return {"id": source_id, "pasajes": total, "metodo": extraido["metodo"], "detalle": extraido["detalle"]}


# ------------------------------------------------------------------ consultas


@app.post("/api/consultas")
async def crear_consulta(payload: ConsultaIn, user: dict = Usuario):
    with get_db() as conn:
        if payload.expediente_id:
            _acceso_expediente(conn, user, payload.expediente_id)
        resultado = await orchestrator.ejecutar(conn, user, payload.consulta, payload.materia, payload.expediente_id)
    return resultado


@app.get("/api/consultas")
def listar_consultas(user: dict = Usuario, limite: int = 20):
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT r.id, r.consulta, r.materia, r.generacion, r.duration_ms, r.created_at, u.nombre AS usuario,"
            " r.verificacion_json FROM runs r JOIN users u ON u.id = r.user_id"
            " WHERE r.org_id = ? ORDER BY r.id DESC LIMIT ?",
            (user["org_id"], limite),
        ).fetchall()]
    for row in rows:
        verificacion = loads(row.pop("verificacion_json"), {})
        row["nivel_confianza"] = verificacion.get("nivel_confianza")
    return {"consultas": rows}


@app.get("/api/consultas/{run_id}")
def ver_consulta(run_id: int, user: dict = Usuario):
    with get_db() as conn:
        run = orchestrator.obtener_run(conn, user["org_id"], run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")
    return run


# ------------------------------------------------------------------ expedientes


@app.get("/api/expedientes")
def listar_expedientes(user: dict = Usuario):
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT c.*, (SELECT COUNT(*) FROM documents d WHERE d.case_id = c.id) AS documentos"
            " FROM cases c WHERE c.org_id = ? ORDER BY c.id DESC",
            (user["org_id"],),
        ).fetchall()]
    return {"expedientes": rows}


@app.post("/api/expedientes")
def crear_expediente(payload: ExpedienteIn, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    with get_db() as conn:
        case_id = conn.execute(
            "INSERT INTO cases (org_id, caratula, numero, juzgado, fuero, cliente, estado,"
            " proximo_vencimiento, created_by, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (user["org_id"], payload.caratula, payload.numero, payload.juzgado, payload.fuero,
             payload.cliente, payload.estado, payload.proximo_vencimiento, user["id"], now()),
        ).lastrowid
        audit(conn, user["org_id"], user["id"], "expediente.creado", "case", case_id,
              {"caratula": payload.caratula})
    return {"id": case_id}


@app.delete("/api/expedientes/{case_id}")
def borrar_expediente(case_id: int, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    with get_db() as conn:
        _acceso_expediente(conn, user, case_id)
        docs = [r["id"] for r in conn.execute("SELECT id FROM documents WHERE case_id = ?", (case_id,))]
        for doc_id in docs:
            conn.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE kind='documento' AND ref_id=?)", (doc_id,))
            conn.execute("DELETE FROM chunks WHERE kind='documento' AND ref_id=?", (doc_id,))
        conn.execute("DELETE FROM documents WHERE case_id = ?", (case_id,))
        conn.execute("DELETE FROM cases WHERE id = ?", (case_id,))
        audit(conn, user["org_id"], user["id"], "expediente.eliminado", "case", case_id,
              {"documentos": len(docs)})
    return {"eliminado": True, "documentos": len(docs)}


@app.post("/api/expedientes/{case_id}/documentos")
def subir_documento(case_id: int, archivo: UploadFile = File(...), user: dict = Usuario):
    data = archivo.file.read()
    if not data:
        raise HTTPException(status_code=422, detail="El archivo está vacío")
    if len(data) > MAX_UPLOAD:
        raise HTTPException(status_code=413, detail="El archivo supera 15 MB")
    extraido = documents.extraer(archivo.filename or "documento", archivo.content_type, data)
    digest = hashlib.sha256(data).hexdigest()
    with get_db() as conn:
        _acceso_expediente(conn, user, case_id)
        existente = conn.execute(
            "SELECT id FROM documents WHERE org_id = ? AND sha256 = ?", (user["org_id"], digest)
        ).fetchone()
        if existente:
            return {"id": existente["id"], "duplicado": True, "estado": "indexado"}
        doc_id = conn.execute(
            "INSERT INTO documents (org_id, case_id, nombre, mime, sha256, size, pages, metodo_extraccion,"
            " estado, detalle, created_by, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (user["org_id"], case_id, archivo.filename or "documento", archivo.content_type, digest, len(data),
             len(extraido["pages"]), extraido["metodo"], extraido["estado"], extraido["detalle"],
             user["id"], now()),
        ).lastrowid
        destino = config.UPLOAD_DIR / str(user["org_id"])
        destino.mkdir(parents=True, exist_ok=True)
        (destino / f"{doc_id}-{digest[:12]}").write_bytes(data)
        pasajes = 0
        if extraido["estado"] == "indexado":
            pasajes = index_document(conn, doc_id, user["org_id"], extraido["pages"])
        audit(conn, user["org_id"], user["id"], "documento.subido", "document", doc_id,
              {"nombre": archivo.filename, "estado": extraido["estado"], "pasajes": pasajes})
    return {"id": doc_id, "estado": extraido["estado"], "detalle": extraido["detalle"],
            "metodo": extraido["metodo"], "pasajes": pasajes}


@app.get("/api/expedientes/{case_id}/documentos")
def documentos_expediente(case_id: int, user: dict = Usuario):
    with get_db() as conn:
        _acceso_expediente(conn, user, case_id)
        rows = [dict(r) for r in conn.execute(
            "SELECT id, nombre, mime, size, pages, metodo_extraccion, estado, detalle, created_at"
            " FROM documents WHERE case_id = ? AND org_id = ? ORDER BY id DESC",
            (case_id, user["org_id"]),
        ).fetchall()]
    return {"documentos": rows}


@app.get("/api/documentos/{doc_id}")
def ver_documento(doc_id: int, user: dict = Usuario):
    with get_db() as conn:
        doc = _acceso_documento(conn, user, doc_id)
        chunks = _chunks_documento(conn, doc_id)
    return {"documento": doc, "pasajes": len(chunks), "paginas": sorted({c["page"] for c in chunks if c["page"]})}


@app.delete("/api/documentos/{doc_id}")
def borrar_documento(doc_id: int, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    with get_db() as conn:
        _acceso_documento(conn, user, doc_id)
        conn.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE kind='documento' AND ref_id=?)", (doc_id,))
        conn.execute("DELETE FROM chunks WHERE kind='documento' AND ref_id=?", (doc_id,))
        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        audit(conn, user["org_id"], user["id"], "documento.eliminado", "document", doc_id)
    return {"eliminado": True}


@app.post("/api/documentos/{doc_id}/analisis")
def analizar_documento(doc_id: int, user: dict = Usuario):
    with get_db() as conn:
        doc = _acceso_documento(conn, user, doc_id)
        chunks = _chunks_documento(conn, doc_id)
        if not chunks:
            raise HTTPException(status_code=409, detail=(
                f"El documento no tiene texto indexado (estado: {doc['estado']}). "
                f"{doc.get('detalle') or ''}"))
        resultado = documents.analizar(chunks)
        audit(conn, user["org_id"], user["id"], "documento.analizado", "document", doc_id,
              {"pasajes": resultado["pasajes_analizados"]})
    return {"documento": {"id": doc["id"], "nombre": doc["nombre"], "pages": doc["pages"]}, **resultado}


@app.post("/api/documentos/{doc_id}/consulta")
def consultar_documento(doc_id: int, payload: ConsultaDocumentoIn, user: dict = Usuario):
    with get_db() as conn:
        doc = _acceso_documento(conn, user, doc_id)
        pasajes = agents.consultar_documento(conn, user["org_id"], doc_id, payload.pregunta, limit=5)
        audit(conn, user["org_id"], user["id"], "documento.consultado", "document", doc_id,
              {"pregunta": payload.pregunta[:200], "pasajes": len(pasajes)})
    if not pasajes:
        return {
            "respuesta": ("No se encontraron pasajes del documento relacionados con la consulta. No se responde "
                          "con texto que no esté en el expediente."),
            "pasajes": [],
            "nivel": "insuficiente",
        }
    return {
        "respuesta": "Pasajes del documento relacionados con la consulta:",
        "pasajes": [{"pagina": p["page"], "texto": p["texto"], "score": p["score"]} for p in pasajes],
        "nivel": "recuperado",
        "documento": doc["nombre"],
    }


# ------------------------------------------------------------------ redacción


@app.get("/api/plantillas")
def listar_plantillas(user: dict = Usuario):
    return {"plantillas": plantillas.PLANTILLAS}


@app.post("/api/borradores")
def crear_borrador(payload: BorradorIn, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    plantilla = plantillas.buscar(payload.plantilla_id)
    if plantilla is None:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada")
    with get_db() as conn:
        if payload.expediente_id:
            _acceso_expediente(conn, user, payload.expediente_id)
        redaccion = agents.redactar(conn, user["org_id"], plantilla, payload.hechos, payload.materia)
        validacion = agents.validar_documento(redaccion["contenido"], plantilla)
        draft_id = conn.execute(
            "INSERT INTO drafts (org_id, case_id, plantilla, titulo, contenido, estado, validacion_json,"
            " fuentes_json, created_by, created_at) VALUES (?,?,?,?,?,'PENDIENTE_REVISION',?,?,?,?)",
            (user["org_id"], payload.expediente_id, plantilla["nombre"], plantilla["sumilla"],
             redaccion["contenido"], json.dumps(validacion, ensure_ascii=False),
             json.dumps(redaccion["fuentes"], ensure_ascii=False), user["id"], now()),
        ).lastrowid
        audit(conn, user["org_id"], user["id"], "borrador.creado", "draft", draft_id,
              {"plantilla": plantilla["nombre"]})
    return {"id": draft_id, "estado": "PENDIENTE_REVISION", "contenido": redaccion["contenido"],
            "validacion": validacion, "campos_pendientes": redaccion["campos_pendientes"],
            "fuentes": redaccion["fuentes"]}


@app.get("/api/borradores")
def listar_borradores(user: dict = Usuario):
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT d.id, d.titulo, d.plantilla, d.estado, d.created_at, d.approved_at, d.case_id,"
            " u.nombre AS creado_por, a.nombre AS aprobado_por"
            " FROM drafts d JOIN users u ON u.id = d.created_by LEFT JOIN users a ON a.id = d.approved_by"
            " WHERE d.org_id = ? ORDER BY d.id DESC",
            (user["org_id"],),
        ).fetchall()]
    return {"borradores": rows}


@app.get("/api/borradores/{draft_id}")
def ver_borrador(draft_id: int, user: dict = Usuario):
    with get_db() as conn:
        row = conn.execute(
            "SELECT d.*, u.nombre AS creado_por, a.nombre AS aprobado_por FROM drafts d"
            " JOIN users u ON u.id = d.created_by LEFT JOIN users a ON a.id = d.approved_by"
            " WHERE d.id = ? AND d.org_id = ?",
            (draft_id, user["org_id"]),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Borrador no encontrado")
    borrador = dict(row)
    borrador["validacion"] = loads(borrador.pop("validacion_json"), {})
    borrador["fuentes"] = loads(borrador.pop("fuentes_json"), [])
    return borrador


@app.delete("/api/borradores/{draft_id}")
def borrar_borrador(draft_id: int, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    with get_db() as conn:
        row = conn.execute(
            "SELECT id FROM drafts WHERE id = ? AND org_id = ?", (draft_id, user["org_id"])
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Borrador no encontrado")
        conn.execute("DELETE FROM drafts WHERE id = ?", (draft_id,))
        audit(conn, user["org_id"], user["id"], "borrador.eliminado", "draft", draft_id)
    return {"eliminado": True}


@app.post("/api/borradores/{draft_id}/validar")
def validar_borrador(draft_id: int, user: dict = Usuario):
    plantilla = None
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM drafts WHERE id = ? AND org_id = ?", (draft_id, user["org_id"])
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Borrador no encontrado")
        plantilla = next((p for p in plantillas.PLANTILLAS if p["nombre"] == row["plantilla"]), None)
        validacion = agents.validar_documento(row["contenido"], plantilla or {"estructura": []})
        citas = agents.verificar_citas(conn, agents.extraer_citas(row["contenido"]))
        conn.execute("UPDATE drafts SET validacion_json = ? WHERE id = ?",
                     (json.dumps(validacion, ensure_ascii=False), draft_id))
        audit(conn, user["org_id"], user["id"], "borrador.validado", "draft", draft_id)
    return {"validacion": validacion, "citas": citas}


@app.post("/api/borradores/{draft_id}/aprobar")
def aprobar_borrador(draft_id: int, payload: AprobacionIn, user: dict = Depends(auth.require_roles("ADMIN", "ABOGADO"))):
    decision = (payload.decision or "").upper()
    if decision not in {"APROBADO", "RECHAZADO"}:
        raise HTTPException(status_code=422, detail="La decisión debe ser APROBADO o RECHAZADO")
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM drafts WHERE id = ? AND org_id = ?", (draft_id, user["org_id"])
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Borrador no encontrado")
        conn.execute(
            "UPDATE drafts SET estado = ?, approved_by = ?, approved_at = ?, comentario = ? WHERE id = ?",
            (decision, user["id"], now(), payload.comentario, draft_id),
        )
        audit(conn, user["org_id"], user["id"], f"borrador.{decision.lower()}", "draft", draft_id,
              {"comentario": payload.comentario})
    return {"id": draft_id, "estado": decision, "aprobado_por": user["nombre"],
            "nota": "La aprobación queda registrada con identidad, fecha y comentario."}


@app.post("/api/borradores/{draft_id}/presentar")
def presentar_borrador(draft_id: int, user: dict = Usuario):
    raise HTTPException(status_code=409, detail=(
        "La presentación ante el juzgado no se ejecuta desde el sistema: requiere revisión, firma y "
        "presentación del abogado responsable en la mesa de entrada correspondiente."))


# ------------------------------------------------------------------ plazos


@app.post("/api/plazos/calcular")
def calcular_plazo(payload: PlazoIn, user: dict = Usuario):
    try:
        with get_db() as conn:
            resultado = plazos.calcular(conn, payload.fecha_inicio, payload.dias, payload.tipo, payload.motivo)
            audit(conn, user["org_id"], user["id"], "plazo.calculado", "plazo", None,
                  {"inicio": payload.fecha_inicio, "dias": payload.dias, "tipo": payload.tipo})
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return resultado


@app.get("/api/plazos/feriados")
def listar_feriados(user: dict = Usuario):
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute("SELECT * FROM holidays ORDER BY fecha").fetchall()]
    return {"feriados": rows}


@app.post("/api/plazos/feriados")
def agregar_feriado(payload: FeriadoIn, user: dict = Depends(auth.require_roles("ADMIN"))):
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO holidays (fecha, nombre, ambito, fuente) VALUES (?,?,?,?)",
            (payload.fecha, payload.nombre, payload.ambito, payload.fuente),
        )
        audit(conn, user["org_id"], user["id"], "feriado.agregado", "holiday", None, payload.model_dump())
    return {"ok": True}


# ------------------------------------------------------------------ control


@app.get("/api/auditoria")
def auditoria(user: dict = Usuario, limite: int = 100):
    with get_db() as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT a.*, u.nombre AS usuario FROM audit_log a LEFT JOIN users u ON u.id = a.user_id"
            " WHERE a.org_id = ? ORDER BY a.id DESC LIMIT ?",
            (user["org_id"], limite),
        ).fetchall()]
    for row in rows:
        row["detalle"] = loads(row.pop("detalle_json"), {})
    return {"eventos": rows}


@app.get("/api/metricas")
def metricas(user: dict = Usuario):
    with get_db() as conn:
        runs = [dict(r) for r in conn.execute(
            "SELECT verificacion_json, duration_ms FROM runs WHERE org_id = ?", (user["org_id"],)
        ).fetchall()]
        niveles = {}
        for run in runs:
            nivel = loads(run["verificacion_json"], {}).get("nivel_confianza", "sin_dato")
            niveles[nivel] = niveles.get(nivel, 0) + 1
        documentos_total = conn.execute(
            "SELECT COUNT(*) AS n FROM documents WHERE org_id = ?", (user["org_id"],)
        ).fetchone()["n"]
        borradores = {
            row["estado"]: row["n"]
            for row in conn.execute(
                "SELECT estado, COUNT(*) AS n FROM drafts WHERE org_id = ? GROUP BY estado", (user["org_id"],)
            ).fetchall()
        }
        eventos = conn.execute(
            "SELECT COUNT(*) AS n FROM audit_log WHERE org_id = ?", (user["org_id"],)
        ).fetchone()["n"]
        corpus = corpus_stats(conn)
    return {
        "consultas": len(runs),
        "duracion_promedio_ms": int(sum(r["duration_ms"] for r in runs) / len(runs)) if runs else 0,
        "niveles_confianza": niveles,
        "documentos": documentos_total,
        "borradores": borradores,
        "eventos_auditoria": eventos,
        "agentes": agents.resumen_registro(),
        "corpus": corpus,
        "generacion": config.generation_mode(),
    }
