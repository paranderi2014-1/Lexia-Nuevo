package com.example.data.repository

import android.util.Log
import com.example.data.model.ChatMessageRecord
import com.example.data.model.LexiaAiMode
import com.google.firebase.Firebase
import com.google.firebase.ai.LiveGenerativeModel
import com.google.firebase.ai.ai
import com.google.firebase.ai.type.Content
import com.google.firebase.ai.type.LiveSession
import com.google.firebase.ai.type.PublicPreviewAPI
import com.google.firebase.ai.type.ResponseModality
import com.google.firebase.ai.type.ThinkingLevel
import com.google.firebase.ai.type.Tool
import com.google.firebase.ai.type.content
import com.google.firebase.ai.type.generationConfig
import com.google.firebase.ai.type.liveGenerationConfig
import com.google.firebase.ai.type.thinkingConfig
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.withTimeout

data class LexiaStreamChunk(
    val accumulatedText: String,
    val discoveredUrls: List<String>,
    val isComplete: Boolean
)

@OptIn(PublicPreviewAPI::class)
class LexiaAiRepository {

    private val systemPrompt = content {
        text(
            """
            Eres Lexia, el asistente jurídico de LEX IA PARAGUAY (www.lexiapy.com).
            Responde siempre en castellano jurídico paraguayo claro, estructurado y profesional.
            Reglas obligatorias del Protocolo LEX IA:
            1. Fundamenta cada orientación en normativa paraguaya vigente cuando aplique:
               - Constitución Nacional de la República del Paraguay
               - Ley N° 1376/88 (y mod. Ley N° 4590/12) — Arancel de Honorarios Profesionales
               - Ley N° 213/93 — Código del Trabajo
               - Ley N° 1337/88 — Código Procesal Civil (Arts. 439-466 juicio ejecutivo)
               - Ley N° 1183/85 y Ley N° 6380/19 — Marco Civil y Tributario
               - Ley N° 7593/2025 — Protección de Datos Personales
               - Decreto N° 1989/24 y resoluciones del MTESS
            2. Jamás inventes un número de Acuerdo y Sentencia ni un fallo inexistente. Si no tienes certeza de un fallo específico, indícalo expresamente y remite a CSJ Jurisprudencia.
            3. Incluye al final una sección breve de "Verificación en fuentes oficiales:" citando únicamente URLs oficiales pertinentes entre:
               - https://www.bacn.gov.py/leyes-paraguayas
               - https://www.pj.gov.py/
               - https://www.csj.gov.py/gestion/
               - https://www.csj.gov.py/portal
               - https://apps.csj.gov.py/login
               - https://apps.csj.gov.py/ingresos-judiciales
               - https://www.csj.gov.py/jurisprudencia/
               - https://www.csj.gov.py/legislacion/
            4. Recuerda brevemente que la salida requiere supervisión y criterio del profesional abogado.
            """.trimIndent()
        )
    }

    private val standardModel by lazy {
        Firebase.ai.generativeModel(
            modelName = LexiaAiMode.ESTANDAR.modelName,
            systemInstruction = systemPrompt
        )
    }

    private val searchGroundedModel by lazy {
        Firebase.ai.generativeModel(
            modelName = LexiaAiMode.BUSQUEDA.modelName,
            tools = listOf(Tool.googleSearch()),
            systemInstruction = systemPrompt
        )
    }

    private val deepThinkingModel by lazy {
        Firebase.ai.generativeModel(
            modelName = LexiaAiMode.PROFUNDO.modelName,
            generationConfig = generationConfig {
                thinkingConfig = thinkingConfig {
                    thinkingLevel = ThinkingLevel.HIGH
                }
            },
            systemInstruction = systemPrompt
        )
    }

    private val fastModel by lazy {
        Firebase.ai.generativeModel(
            modelName = LexiaAiMode.RAPIDO.modelName,
            systemInstruction = systemPrompt
        )
    }

    private val liveAudioModel: LiveGenerativeModel by lazy {
        Firebase.ai.liveModel(
            modelName = "gemini-3.8-live",
            generationConfig = liveGenerationConfig {
                responseModality = ResponseModality.AUDIO
            },
            systemInstruction = content {
                text(
                    "Eres Lexia, asistente jurídica de LEX IA PARAGUAY. Responde por voz en castellano conciso, claro y orientado al derecho paraguayo, recordando verificar en BACN y CSJ."
                )
            }
        )
    }

    fun streamLegalReply(
        prompt: String,
        history: List<ChatMessageRecord>,
        mode: LexiaAiMode
    ): Flow<LexiaStreamChunk> = flow {
        val model = when (mode) {
            LexiaAiMode.ESTANDAR -> standardModel
            LexiaAiMode.BUSQUEDA -> searchGroundedModel
            LexiaAiMode.PROFUNDO -> deepThinkingModel
            LexiaAiMode.RAPIDO -> fastModel
        }

        val chatHistory: List<Content> = history
            .takeLast(10)
            .filter { it.texto.isNotBlank() }
            .map { rec ->
                content(role = if (rec.role == "MODEL") "model" else "user") {
                    text(rec.texto)
                }
            }

        val chat = model.startChat(history = chatHistory)
        val accumulated = StringBuilder()
        val foundUrls = linkedSetOf<String>()

        try {
            withTimeout(60_000L) {
                chat.sendMessageStream(prompt).collect { chunk ->
                    val piece = chunk.text.orEmpty()
                    if (piece.isNotEmpty()) {
                        accumulated.append(piece)
                    }
                    chunk.candidates.firstOrNull()
                        ?.groundingMetadata
                        ?.groundingChunks
                        ?.forEach { gChunk ->
                            gChunk.web?.uri?.takeIf { it.startsWith("http") }?.let {
                                foundUrls.add(it)
                            }
                        }
                    emit(
                        LexiaStreamChunk(
                            accumulatedText = accumulated.toString(),
                            discoveredUrls = foundUrls.toList(),
                            isComplete = false
                        )
                    )
                }
            }

            if (accumulated.isBlank()) {
                throw IllegalStateException("El modelo devolvió una respuesta vacía.")
            }

            val finalUrls = (foundUrls + inferParaguayanSources(prompt, accumulated.toString())).distinct().take(6)
            emit(
                LexiaStreamChunk(
                    accumulatedText = accumulated.toString(),
                    discoveredUrls = finalUrls,
                    isComplete = true
                )
            )
        } catch (e: TimeoutCancellationException) {
            Log.e(TAG, "Timeout al consultar Lexia AI ($mode)", e)
            throw IllegalStateException("La consulta superó el límite de 60 segundos. Intenta nuevamente.")
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.e(TAG, "Error en Firebase AI Logic ($mode)", e)
            throw e
        }
    }

    suspend fun connectLiveVoiceSession(): LiveSession {
        return try {
            withTimeout(30_000L) {
                liveAudioModel.connect()
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.e(TAG, "Error al conectar sesión de voz Gemini Live", e)
            throw e
        }
    }

    private fun inferParaguayanSources(prompt: String, answer: String): List<String> {
        val text = (prompt + " " + answer).lowercase()
        val urls = mutableListOf<String>()
        if (text.contains("ley") || text.contains("1376") || text.contains("213") || text.contains("7593") || text.contains("contrato") || text.contains("mtess")) {
            urls.add("https://www.bacn.gov.py/leyes-paraguayas")
        }
        if (text.contains("jurisprudencia") || text.contains("fallo") || text.contains("acuerdo") || text.contains("sentencia") || text.contains("csj")) {
            urls.add("https://www.csj.gov.py/jurisprudencia/")
        }
        if (text.contains("ejecutivo") || text.contains("cpc") || text.contains("acordada") || text.contains("legislacion")) {
            urls.add("https://www.csj.gov.py/legislacion/")
        }
        if (text.contains("expediente") || text.contains("vigilancia") || text.contains("ingreso") || text.contains("portal")) {
            urls.add("https://www.csj.gov.py/portal")
            urls.add("https://apps.csj.gov.py/ingresos-judiciales")
        }
        if (urls.isEmpty()) {
            urls.add("https://www.bacn.gov.py/leyes-paraguayas")
            urls.add("https://www.csj.gov.py/jurisprudencia/")
            urls.add("https://www.pj.gov.py/")
        }
        return urls
    }

    private companion object {
        const val TAG = "LexiaAiRepository"
    }
}
