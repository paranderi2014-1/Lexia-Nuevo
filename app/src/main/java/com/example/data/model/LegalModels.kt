package com.example.data.model

import androidx.annotation.Keep
import com.google.firebase.Timestamp
import com.google.firebase.firestore.DocumentId
import com.google.firebase.firestore.IgnoreExtraProperties
import com.google.firebase.firestore.ServerTimestamp

enum class UserRole(val label: String, val permissionsSummary: String) {
    ABOGADO("Abogado Litigante", "Gestión de expedientes, cálculos, escritos y Lexia IA"),
    LITIGANTE("Litigante / Parte", "Seguimiento de causas, alertas normativas y consulta Lexia"),
    ESTUDIO("Director de Estudio", "Control integral de cartera, auditorías Compliance y reportes")
}

enum class PlanTier(
    val title: String,
    val priceGs: String,
    val cadence: String,
    val highlight: Boolean,
    val features: List<String>
) {
    FREE(
        title = "Acceso Base",
        priceGs = "Gs. 0",
        cadence = "Cuenta gratuita",
        highlight = false,
        features = listOf(
            "Chat Lexia con fuentes oficiales",
            "Calculadora orientativa Ley 1376/88",
            "Acceso directo a portales BACN y CSJ"
        )
    ),
    HONORARIOS_PRO(
        title = "LEX IA Honorarios Pro",
        priceGs = "Gs. 99.000",
        cadence = "/ mes · IVA incluido",
        highlight = false,
        features = listOf(
            "Calculadora judicial completa",
            "PDF con citas legales y CSV",
            "Liquidación y horas extras Ley 213/93",
            "Historial sincronizado en la nube"
        )
    ),
    JURISPRUDENCIA(
        title = "LEX IA Jurisprudencia",
        priceGs = "Gs. 99.000",
        cadence = "/ mes · Sin contrato anual",
        highlight = true,
        features = listOf(
            "Búsqueda semántica e híbrida +3.000 fallos",
            "Chat Lexia con fuente trazable y Google Search",
            "Razonamiento profundo y voz en vivo",
            "Filtros por sala, año y magistrado"
        )
    ),
    MIEMBRO_FUNDADOR(
        title = "Miembro Fundador",
        priceGs = "Gs. 1.290.000",
        cadence = "Pago único · Acceso vitalicio",
        highlight = false,
        features = listOf(
            "Acceso completo a los 12 módulos LEX IA",
            "Vigilancia 3× diaria (7:01, 9:30, 13:01)",
            "Actualizaciones legislativas BACN/CSJ",
            "Soporte prioritario y exportación integral"
        )
    )
}

enum class CaseCategory(val label: String) {
    CIVIL("Civil y Comercial"),
    LABORAL("Laboral"),
    EJECUTIVO("Juicio Ejecutivo"),
    CONSTITUCIONAL("Constitucional"),
    PENAL("Penal")
}

enum class CaseStatus(val label: String) {
    ACTIVO("Activo"),
    EN_TRAMITE("En trámite"),
    SENTENCIA("Con sentencia"),
    ARCHIVADO("Archivado (cierre)")
}

enum class CalculationType(val label: String) {
    HONORARIOS("Honorarios Ley 1376/88"),
    LABORAL("Liquidación Ley 213/93")
}

enum class AlertCategory(val label: String) {
    LEGISLACION("Legislación BACN"),
    JURISPRUDENCIA("Jurisprudencia CSJ"),
    EXPEDIENTE("Movimiento CSJ"),
    PLAZO("Vencimiento procesal")
}

enum class LexiaAiMode(val label: String, val subtitle: String, val modelName: String) {
    ESTANDAR("Lexia Estándar", "Respuestas jurídicas equilibradas (Gemini 3.8 Flash)", "gemini-3.8-flash"),
    BUSQUEDA("Fuentes Oficiales", "Búsqueda en tiempo real BACN / CSJ / PJ", "gemini-3.8-flash"),
    PROFUNDO("Análisis Profundo", "Razonamiento jurídico complejo (Thinking HIGH)", "gemini-4-argon"),
    RAPIDO("Modo Rápido", "Baja latencia para definiciones y plazos", "gemini-3.5-flash-lite")
}

@Keep
@IgnoreExtraProperties
data class UserProfile(
    @DocumentId val id: String = "",
    val userId: String = "",
    val displayName: String = "",
    val email: String? = null,
    val role: String = UserRole.ABOGADO.name,
    val planTier: String = PlanTier.FREE.name,
    val biometricEnabled: Boolean = false,
    val alertsEnabled: Boolean = true,
    @ServerTimestamp val createdAt: Timestamp? = null,
    @ServerTimestamp val updatedAt: Timestamp? = null
) {
    fun roleEnum(): UserRole =
        enumValues<UserRole>().firstOrNull { it.name == role } ?: UserRole.ABOGADO

    fun planEnum(): PlanTier =
        enumValues<PlanTier>().firstOrNull { it.name == planTier } ?: PlanTier.FREE
}

@Keep
@IgnoreExtraProperties
data class LegalCase(
    @DocumentId val id: String = "",
    val userId: String = "",
    val caratula: String = "",
    val numeroExpediente: String = "",
    val juzgado: String = "",
    val categoria: String = CaseCategory.CIVIL.name,
    val estado: String = CaseStatus.ACTIVO.name,
    val montoGs: Long = 0L,
    val ultimaActuacion: String? = null,
    val proximoVencimiento: String? = null,
    val vigilanciaActiva: Boolean = true,
    @ServerTimestamp val createdAt: Timestamp? = null,
    @ServerTimestamp val updatedAt: Timestamp? = null
) {
    fun categoryEnum(): CaseCategory =
        enumValues<CaseCategory>().firstOrNull { it.name == categoria } ?: CaseCategory.CIVIL

    fun statusEnum(): CaseStatus =
        enumValues<CaseStatus>().firstOrNull { it.name == estado } ?: CaseStatus.ACTIVO
}

@Keep
@IgnoreExtraProperties
data class SavedCalculation(
    @DocumentId val id: String = "",
    val userId: String = "",
    val tipo: String = CalculationType.HONORARIOS.name,
    val titulo: String = "",
    val montoBase: Long = 0L,
    val resultadoMin: Long = 0L,
    val resultadoMax: Long = 0L,
    val detalle: String = "",
    val fundamentoLegal: String = "",
    @ServerTimestamp val createdAt: Timestamp? = null,
    @ServerTimestamp val updatedAt: Timestamp? = null
) {
    fun typeEnum(): CalculationType =
        enumValues<CalculationType>().firstOrNull { it.name == tipo } ?: CalculationType.HONORARIOS
}

@Keep
@IgnoreExtraProperties
data class LegalAlert(
    @DocumentId val id: String = "",
    val userId: String = "",
    val titulo: String = "",
    val resumen: String = "",
    val fuenteNombre: String = "",
    val fuenteUrl: String = "",
    val categoria: String = AlertCategory.LEGISLACION.name,
    val leida: Boolean = false,
    @ServerTimestamp val createdAt: Timestamp? = null,
    @ServerTimestamp val updatedAt: Timestamp? = null
) {
    fun categoryEnum(): AlertCategory =
        enumValues<AlertCategory>().firstOrNull { it.name == categoria } ?: AlertCategory.LEGISLACION
}

@Keep
@IgnoreExtraProperties
data class ChatMessageRecord(
    @DocumentId val id: String = "",
    val userId: String = "",
    val role: String = "USER",
    val texto: String = "",
    val modo: String = LexiaAiMode.ESTANDAR.name,
    val fuentes: List<String> = emptyList(),
    @ServerTimestamp val createdAt: Timestamp? = null,
    @ServerTimestamp val updatedAt: Timestamp? = null
) {
    fun modeEnum(): LexiaAiMode =
        enumValues<LexiaAiMode>().firstOrNull { it.name == modo } ?: LexiaAiMode.ESTANDAR
}

data class LexModuleInfo(
    val number: String,
    val title: String,
    val summary: String,
    val legalBasis: String,
    val officialUrl: String,
    val actionHint: String,
    val aiPromptTemplate: String
)

data class OfficialSource(
    val name: String,
    val subtitle: String,
    val url: String
)

object LexParaguayCatalog {
    val officialSources = listOf(
        OfficialSource(
            name = "BACN — Leyes Paraguayas",
            subtitle = "Base oficial de leyes vigentes de la República del Paraguay",
            url = "https://www.bacn.gov.py/leyes-paraguayas"
        ),
        OfficialSource(
            name = "Poder Judicial (PJ)",
            subtitle = "Portal institucional del Poder Judicial del Paraguay",
            url = "https://www.pj.gov.py/"
        ),
        OfficialSource(
            name = "CSJ — Gestión",
            subtitle = "Seguimiento y gestión de despachos judiciales",
            url = "https://www.csj.gov.py/gestion/"
        ),
        OfficialSource(
            name = "CSJ — Portal",
            subtitle = "Acceso principal a servicios y trámites de la Corte Suprema",
            url = "https://www.csj.gov.py/portal"
        ),
        OfficialSource(
            name = "Apps CSJ — Login",
            subtitle = "Autenticación de profesionales en aplicaciones de la CSJ",
            url = "https://apps.csj.gov.py/login"
        ),
        OfficialSource(
            name = "Ingresos Judiciales CSJ",
            subtitle = "Sistema de ingresos de expedientes y actuaciones electrónicas",
            url = "https://apps.csj.gov.py/ingresos-judiciales"
        ),
        OfficialSource(
            name = "CSJ — Jurisprudencia",
            subtitle = "Acuerdos y Sentencias de la Corte Suprema desde 1995",
            url = "https://www.csj.gov.py/jurisprudencia/"
        ),
        OfficialSource(
            name = "CSJ — Legislación",
            subtitle = "Normativa, acordadas y resoluciones de la CSJ",
            url = "https://www.csj.gov.py/legislacion/"
        )
    )

    val modules = listOf(
        LexModuleInfo(
            number = "MÓDULO 01",
            title = "LEX IA Honorarios",
            summary = "Calculadora de honorarios (Ley 1376/88), liquidaciones laborales y horas extras (Ley 213/93) con exportación PDF y CSV.",
            legalBasis = "Ley N° 1376/88 · mod. Ley N° 4590/12 · Ley N° 213/93",
            officialUrl = "https://www.bacn.gov.py/leyes-paraguayas",
            actionHint = "Abrir Calculadora",
            aiPromptTemplate = "Explícame cómo regular honorarios profesionales en Paraguay según la Ley N° 1376/88 en primera y segunda instancia."
        ),
        LexModuleInfo(
            number = "MÓDULO 02",
            title = "LEX IA Jurisprudencia",
            summary = "Búsqueda semántica e híbrida sobre +3.000 Acuerdos y Sentencias con fuente trazable en el portal de la CSJ.",
            legalBasis = "CSJ Jurisprudencia · Acuerdos y Sentencias",
            officialUrl = "https://www.csj.gov.py/jurisprudencia/",
            actionHint = "Consultar Fallos con Lexia",
            aiPromptTemplate = "Resume criterios recientes de la Corte Suprema de Justicia de Paraguay en materia de nulidad procesal y recurso de apelación."
        ),
        LexModuleInfo(
            number = "MÓDULO 03",
            title = "LEX IA Vigilancia",
            summary = "Monitoreo de expedientes CSJ (7:01, 9:30 y 13:01), detección de actuaciones y alertas inmediatas de vencimientos.",
            legalBasis = "CSJ Portal · Apps CSJ · Ingresos Judiciales",
            officialUrl = "https://www.csj.gov.py/portal",
            actionHint = "Ir a Vigilancia",
            aiPromptTemplate = "¿Cómo verificar actuaciones diarias y notificaciones electrónicas en el portal de la CSJ Paraguay?"
        ),
        LexModuleInfo(
            number = "MÓDULO 04",
            title = "LEX IA Contratos",
            summary = "Asistente para contratos laborales (7 pasos) y civiles/servicios (5 pasos) con 92 cláusulas validadas.",
            legalBasis = "Ley N° 213/93 · Ley N° 6380/19 · Código Civil",
            officialUrl = "https://www.bacn.gov.py/leyes-paraguayas",
            actionHint = "Generar Borrador",
            aiPromptTemplate = "Genera una estructura de contrato de prestación de servicios profesionales conforme al Código Civil Paraguayo, indicando cláusulas esenciales."
        ),
        LexModuleInfo(
            number = "MÓDULO 05",
            title = "LEX IA Ejecutivos",
            summary = "Guía del juicio ejecutivo: título hábil, excepciones (Art. 448 CPC), embargo (Art. 451), remate y liquidación (Arts. 459–466).",
            legalBasis = "Código Procesal Civil · Arts. 439–466 CPC",
            officialUrl = "https://www.csj.gov.py/legislacion/",
            actionHint = "Analizar Etapas CPC",
            aiPromptTemplate = "Detalla las etapas procesales, plazos y excepciones admisibles del juicio ejecutivo en el Código Procesal Civil del Paraguay (Arts. 439–466)."
        ),
        LexModuleInfo(
            number = "MÓDULO 06",
            title = "LEX IA Compliance",
            summary = "Auditorías laborales alineadas a protocolos MTESS, checklists normativos y estimación de multas (Decreto N° 1989/24).",
            legalBasis = "Decreto N° 1989/24 · Normativa MTESS",
            officialUrl = "https://www.bacn.gov.py/leyes-paraguayas",
            actionHint = "Revisar Checklist MTESS",
            aiPromptTemplate = "Elabora un checklist de cumplimiento laboral ante inspecciones del MTESS en Paraguay según el Decreto N° 1989/24."
        ),
        LexModuleInfo(
            number = "MÓDULO 07",
            title = "LEX IA Litigios Laborales",
            summary = "Gestión de reclamos laborales bajo el Código del Trabajo: despidos injustificados, preaviso, indemnizaciones y prueba.",
            legalBasis = "Ley N° 213/93 · Código Procesal Laboral",
            officialUrl = "https://www.csj.gov.py/jurisprudencia/",
            actionHint = "Calcular Liquidación",
            aiPromptTemplate = "¿Qué rubros integran la liquidación por despido injustificado y estabilidad laboral según el Código del Trabajo paraguayo (Ley N° 213/93)?"
        ),
        LexModuleInfo(
            number = "MÓDULO 08",
            title = "LEX IA Predicción",
            summary = "Análisis orientativo de viabilidad y riesgos a partir de criterios reiterados de salas y tribunales paraguayos.",
            legalBasis = "CSJ Jurisprudencia · Criterios Reiterados",
            officialUrl = "https://www.csj.gov.py/jurisprudencia/",
            actionHint = "Evaluar Riesgo Jurídico",
            aiPromptTemplate = "Analiza factores de riesgo procesal y precedentes típicos en acciones de inconstitucionalidad ante la CSJ de Paraguay."
        ),
        LexModuleInfo(
            number = "MÓDULO 09",
            title = "LEX IA Gestión",
            summary = "CRM legal del estudio: cartera de clientes, expedientes sincronizados, roles del equipo y trazabilidad en la nube.",
            legalBasis = "CSJ Gestión · Ingresos Judiciales",
            officialUrl = "https://www.csj.gov.py/gestion/",
            actionHint = "Gestionar Cartera",
            aiPromptTemplate = "Propón buenas prácticas de organización de plazos perentorios y control de expedientes para estudios jurídicos en Paraguay."
        ),
        LexModuleInfo(
            number = "MÓDULO 10",
            title = "LEX IA Escritos",
            summary = "Borradores asistidos de demandas, contestaciones y recursos con fundamento legal para revisión humana obligatoria.",
            legalBasis = "CPC · Código del Trabajo · BACN",
            officialUrl = "https://www.bacn.gov.py/leyes-paraguayas",
            actionHint = "Redactar Borrador",
            aiPromptTemplate = "Redacta un modelo orientativo de escrito de pronto despacho judicial conforme al Código Procesal Civil de Paraguay, dejando campos entre corchetes para revisión del abogado."
        ),
        LexModuleInfo(
            number = "MÓDULO 11",
            title = "LEX IA Revisión",
            summary = "E-Discovery jurídico: clasificación y extracción de puntos clave de documentos procesales o probatorios.",
            legalBasis = "Protocolo LEX IA · Uso interno del estudio",
            officialUrl = "https://www.pj.gov.py/",
            actionHint = "Analizar Texto con Lexia",
            aiPromptTemplate = "¿Qué criterios debo aplicar para auditar un expediente judicial paraguayo y detectar vicios de notificación o caducidad de instancia?"
        ),
        LexModuleInfo(
            number = "MÓDULO 12",
            title = "LEX IA Privacidad",
            summary = "Anonimización local de textos conforme a la Ley N° 7593/2025 de Protección de Datos Personales antes de consultar IA.",
            legalBasis = "Ley N° 7593/2025 · Protección de Datos",
            officialUrl = "https://www.bacn.gov.py/leyes-paraguayas",
            actionHint = "Anonimizar Texto",
            aiPromptTemplate = "Resume las obligaciones principales de la Ley N° 7593/2025 de Protección de Datos Personales en Paraguay para estudios jurídicos."
        )
    )

    val protocolRules = listOf(
        "Supervisión humana primero: ninguna salida sustituye el criterio ni la firma del abogado.",
        "Fuentes verificables: cada respuesta muestra base legal y enlace oficial a BACN, CSJ o PJ.",
        "Privacidad estricta: datos del cliente nunca se usan para entrenar modelos.",
        "Aislamiento por usuario en Firebase Firestore con reglas Zero-Trust.",
        "Cumplimiento de la Ley N° 7593/2025 de Protección de Datos Personales."
    )

    val referenceNorms = listOf(
        "Constitución Nacional de la República del Paraguay",
        "Ley N° 1376/88 y mod. Ley N° 4590/12 (Arancel de Honorarios)",
        "Ley N° 213/93 — Código del Trabajo",
        "Ley N° 1337/88 — Código Procesal Civil (Arts. 439–466)",
        "Ley N° 1183/85 y Ley N° 6380/19 — Marco Civil y Tributario",
        "Ley N° 7593/2025 — Protección de Datos Personales",
        "Decreto N° 1989/24 y Res. MTESS (Jornal mínimo vigente)"
    )
}
