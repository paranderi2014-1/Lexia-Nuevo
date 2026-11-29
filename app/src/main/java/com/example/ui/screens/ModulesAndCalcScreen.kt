package com.example.ui.screens

import android.content.Intent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AutoAwesome
import androidx.compose.material.icons.filled.BookmarkAdd
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.OpenInNew
import androidx.compose.material.icons.filled.PictureAsPdf
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.example.data.model.CalculationType
import com.example.data.model.LegalAlert
import com.example.data.model.LegalCase
import com.example.data.model.LexModuleInfo
import com.example.data.model.LexParaguayCatalog
import com.example.data.model.SavedCalculation
import com.example.ui.viewmodel.HonorariosInstancia
import com.example.ui.viewmodel.HonorariosModalidad
import com.example.ui.viewmodel.HonorariosResult
import com.example.ui.viewmodel.LaboralResult
import com.example.ui.viewmodel.UiState
import com.example.util.ExportHelper

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ModulesAndCalcScreen(
    initialSubTab: Int,
    calculationsState: UiState<List<SavedCalculation>>,
    casesState: UiState<List<LegalCase>>,
    alertsState: UiState<List<LegalAlert>>,
    onCalculateHonorarios: (Long, HonorariosInstancia, HonorariosModalidad) -> HonorariosResult,
    onCalculateLaboral: (Long, Int, Int, Boolean, Int) -> LaboralResult,
    onSaveCalculation: (CalculationType, String, Long, Long, Long, String, String) -> Unit,
    onSendToLexia: (String) -> Unit,
    onGoToVigilancia: () -> Unit,
    onShowMessage: (String) -> Unit
) {
    var activeSubTab by rememberSaveable(initialSubTab) { mutableIntStateOf(initialSubTab) }
    var searchQuery by rememberSaveable { mutableStateOf("") }
    var selectedModule by remember { mutableStateOf<LexModuleInfo?>(null) }

    val uriHandler = LocalUriHandler.current

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) {
        SingleChoiceSegmentedButtonRow(modifier = Modifier.fillMaxWidth()) {
            SegmentedButton(
                selected = activeSubTab == 0,
                onClick = { activeSubTab = 0 },
                shape = SegmentedButtonDefaults.itemShape(index = 0, count = 2),
                modifier = Modifier.testTag("subtab_modules")
            ) {
                Text("12 Módulos LEX IA")
            }
            SegmentedButton(
                selected = activeSubTab == 1,
                onClick = { activeSubTab = 1 },
                shape = SegmentedButtonDefaults.itemShape(index = 1, count = 2),
                modifier = Modifier.testTag("subtab_calculators")
            ) {
                Text("Calculadoras")
            }
        }

        Spacer(modifier = Modifier.height(10.dp))

        if (activeSubTab == 0) {
            OutlinedTextField(
                value = searchQuery,
                onValueChange = { searchQuery = it },
                placeholder = { Text("Buscar módulo, ley (1376, 213, 7593) o CPC...") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                trailingIcon = {
                    if (searchQuery.isNotEmpty()) {
                        IconButton(onClick = { searchQuery = "" }) {
                            Icon(Icons.Default.Close, contentDescription = "Limpiar búsqueda")
                        }
                    }
                },
                singleLine = true,
                shape = RoundedCornerShape(14.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .testTag("modules_search_input")
            )

            Spacer(modifier = Modifier.height(10.dp))

            val filteredModules = remember(searchQuery) {
                val q = searchQuery.trim().lowercase()
                if (q.isEmpty()) LexParaguayCatalog.modules
                else LexParaguayCatalog.modules.filter {
                    it.title.lowercase().contains(q) ||
                        it.summary.lowercase().contains(q) ||
                        it.legalBasis.lowercase().contains(q) ||
                        it.number.lowercase().contains(q)
                }
            }

            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                items(filteredModules, key = { it.number }) { mod ->
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { selectedModule = mod },
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
                    ) {
                        Column(modifier = Modifier.padding(14.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    text = mod.number,
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.secondary,
                                    fontWeight = FontWeight.Bold
                                )
                                Text(
                                    text = mod.actionHint,
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(
                                text = mod.title,
                                style = MaterialTheme.typography.titleMedium,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(
                                text = mod.summary,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Spacer(modifier = Modifier.height(8.dp))
                            HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                            Spacer(modifier = Modifier.height(6.dp))
                            Text(
                                text = mod.legalBasis,
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
            }
        } else {
            CalculatorsPane(
                calculationsState = calculationsState,
                casesState = casesState,
                alertsState = alertsState,
                onCalculateHonorarios = onCalculateHonorarios,
                onCalculateLaboral = onCalculateLaboral,
                onSaveCalculation = onSaveCalculation,
                onShowMessage = onShowMessage
            )
        }
    }

    // Hoja de detalle e interacción real del módulo seleccionado
    selectedModule?.let { mod ->
        var rawPrivacyInput by remember(mod.number) { mutableStateOf("") }
        var anonymizedPreview by remember(mod.number) { mutableStateOf("") }

        ModalBottomSheet(onDismissRequest = { selectedModule = null }) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Text(
                    text = "${mod.number} · ${mod.title}",
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.primary
                )
                Text(
                    text = mod.summary,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                Surface(
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    shape = RoundedCornerShape(10.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = "Fundamento: ${mod.legalBasis}",
                        style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.padding(10.dp)
                    )
                }

                // Herramienta local interactiva para MÓDULO 12 Privacidad (Ley 7593/2025)
                if (mod.number == "MÓDULO 12") {
                    OutlinedTextField(
                        value = rawPrivacyInput,
                        onValueChange = { rawPrivacyInput = it },
                        label = { Text("Pega texto con C.I., RUC, correo o teléfono") },
                        modifier = Modifier.fillMaxWidth(),
                        minLines = 2,
                        maxLines = 4
                    )
                    Button(
                        onClick = {
                            anonymizedPreview = anonymizeParaguayanPii(rawPrivacyInput)
                        },
                        enabled = rawPrivacyInput.isNotBlank(),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Icon(Icons.Default.Shield, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Anonimizar localmente (Ley 7593/2025)")
                    }
                    if (anonymizedPreview.isNotEmpty()) {
                        Surface(
                            color = MaterialTheme.colorScheme.primaryContainer,
                            shape = RoundedCornerShape(10.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                text = anonymizedPreview,
                                style = MaterialTheme.typography.bodySmall,
                                modifier = Modifier.padding(10.dp)
                            )
                        }
                    }
                }

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Button(
                        onClick = {
                            selectedModule = null
                            when (mod.number) {
                                "MÓDULO 01" -> activeSubTab = 1
                                "MÓDULO 03", "MÓDULO 09" -> onGoToVigilancia()
                                else -> onSendToLexia(mod.aiPromptTemplate)
                            }
                        },
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(Icons.Default.AutoAwesome, contentDescription = null, modifier = Modifier.size(17.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(mod.actionHint, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    OutlinedButton(
                        onClick = { uriHandler.openUri(mod.officialUrl) }
                    ) {
                        Icon(Icons.Default.OpenInNew, contentDescription = null, modifier = Modifier.size(17.dp))
                        Spacer(modifier = Modifier.width(4.dp))
                        Text("Fuente")
                    }
                }
                Spacer(modifier = Modifier.height(14.dp))
            }
        }
    }
}

@Composable
private fun CalculatorsPane(
    calculationsState: UiState<List<SavedCalculation>>,
    casesState: UiState<List<LegalCase>>,
    alertsState: UiState<List<LegalAlert>>,
    onCalculateHonorarios: (Long, HonorariosInstancia, HonorariosModalidad) -> HonorariosResult,
    onCalculateLaboral: (Long, Int, Int, Boolean, Int) -> LaboralResult,
    onSaveCalculation: (CalculationType, String, Long, Long, Long, String, String) -> Unit,
    onShowMessage: (String) -> Unit
) {
    val context = LocalContext.current
    val uriHandler = LocalUriHandler.current

    var calcMode by rememberSaveable { mutableIntStateOf(0) } // 0 = Honorarios, 1 = Laboral
    var montoText by rememberSaveable { mutableStateOf("50000000") }
    var instancia by rememberSaveable { mutableStateOf(HonorariosInstancia.PRIMERA) }
    var modalidad by rememberSaveable { mutableStateOf(HonorariosModalidad.PORCENTAJE) }
    var tituloHonorarios by rememberSaveable { mutableStateOf("Regulación de Honorarios") }

    var salarioText by rememberSaveable { mutableStateOf("3500000") }
    var aniosText by rememberSaveable { mutableStateOf("3") }
    var mesesAnioText by rememberSaveable { mutableStateOf("8") }
    var horasExtrasText by rememberSaveable { mutableStateOf("10") }
    var esDespido by rememberSaveable { mutableStateOf(true) }

    val savedList = (calculationsState as? UiState.Success)?.data ?: emptyList()
    val cases = (casesState as? UiState.Success)?.data ?: emptyList()
    val alerts = (alertsState as? UiState.Success)?.data ?: emptyList()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(
                selected = calcMode == 0,
                onClick = { calcMode = 0 },
                label = { Text("Honorarios Ley 1376/88") },
                leadingIcon = { Icon(Icons.Default.Calculate, contentDescription = null, modifier = Modifier.size(16.dp)) }
            )
            FilterChip(
                selected = calcMode == 1,
                onClick = { calcMode = 1 },
                label = { Text("Liquidación Ley 213/93") }
            )
        }

        if (calcMode == 0) {
            val monto = montoText.toLongOrNull() ?: 0L
            val res = remember(monto, instancia, modalidad) {
                onCalculateHonorarios(monto, instancia, modalidad)
            }

            Card(
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
            ) {
                Column(
                    modifier = Modifier.padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedTextField(
                        value = tituloHonorarios,
                        onValueChange = { tituloHonorarios = it },
                        label = { Text("Referencia del cálculo") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = montoText,
                        onValueChange = { montoText = it.filter { ch -> ch.isDigit() } },
                        label = { Text("Monto del juicio (Gs.)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true,
                        modifier = Modifier
                            .fillMaxWidth()
                            .testTag("honorarios_monto_input")
                    )

                    Text("Instancia procesal", style = MaterialTheme.typography.labelMedium)
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        HonorariosInstancia.entries.forEach { item ->
                            FilterChip(
                                selected = instancia == item,
                                onClick = { instancia = item },
                                label = { Text(item.label) }
                            )
                        }
                    }

                    Text("Modalidad de cálculo", style = MaterialTheme.typography.labelMedium)
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        HonorariosModalidad.entries.forEach { mod ->
                            FilterChip(
                                selected = modalidad == mod,
                                onClick = { modalidad = mod },
                                label = { Text(mod.label) }
                            )
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Surface(
                            color = MaterialTheme.colorScheme.surfaceVariant,
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier.weight(1f)
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                Text("Mínimo estimado", style = MaterialTheme.typography.labelSmall)
                                Text(
                                    text = ExportHelper.formatGs(res.minGs),
                                    style = MaterialTheme.typography.titleMedium,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                        }
                        Surface(
                            color = MaterialTheme.colorScheme.primary,
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier.weight(1f)
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                Text(
                                    "Máximo estimado",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onPrimary
                                )
                                Text(
                                    text = ExportHelper.formatGs(res.maxGs),
                                    style = MaterialTheme.typography.titleMedium,
                                    color = MaterialTheme.colorScheme.onPrimary
                                )
                            }
                        }
                    }

                    Text(
                        text = "Fundamento: ${res.fundamento} · Jornal MTESS ref.: Gs. 117.077",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Button(
                            onClick = {
                                onSaveCalculation(
                                    CalculationType.HONORARIOS,
                                    tituloHonorarios.ifBlank { "Honorarios ${instancia.label}" },
                                    monto,
                                    res.minGs,
                                    res.maxGs,
                                    "${instancia.label} · ${modalidad.label}",
                                    res.fundamento
                                )
                            },
                            modifier = Modifier
                                .weight(1f)
                                .testTag("save_honorarios_button")
                        ) {
                            Icon(Icons.Default.BookmarkAdd, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text("Guardar en la nube")
                        }
                        TextButton(onClick = { uriHandler.openUri("https://www.bacn.gov.py/leyes-paraguayas") }) {
                            Text("BACN ↗")
                        }
                    }
                }
            }
        } else {
            val salario = salarioText.toLongOrNull() ?: 0L
            val anios = aniosText.toIntOrNull() ?: 0
            val meses = (mesesAnioText.toIntOrNull() ?: 1).coerceIn(1, 12)
            val hex = horasExtrasText.toIntOrNull() ?: 0
            val labRes = remember(salario, anios, meses, esDespido, hex) {
                onCalculateLaboral(salario, anios, meses, esDespido, hex)
            }

            Card(
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
            ) {
                Column(
                    modifier = Modifier.padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedTextField(
                        value = salarioText,
                        onValueChange = { salarioText = it.filter { c -> c.isDigit() } },
                        label = { Text("Salario mensual (Gs.)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(
                            value = aniosText,
                            onValueChange = { aniosText = it.filter { c -> c.isDigit() } },
                            label = { Text("Años antigüedad") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                        OutlinedTextField(
                            value = mesesAnioText,
                            onValueChange = { mesesAnioText = it.filter { c -> c.isDigit() } },
                            label = { Text("Meses año actual") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                        OutlinedTextField(
                            value = horasExtrasText,
                            onValueChange = { horasExtrasText = it.filter { c -> c.isDigit() } },
                            label = { Text("H. extras") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = if (esDespido) "Motivo: Despido injustificado" else "Motivo: Renuncia voluntaria",
                            style = MaterialTheme.typography.bodyMedium
                        )
                        Switch(checked = esDespido, onCheckedChange = { esDespido = it })
                    }

                    Surface(
                        color = MaterialTheme.colorScheme.primaryContainer,
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Text("Preaviso: ${ExportHelper.formatGs(labRes.preavisoGs)}", style = MaterialTheme.typography.bodySmall)
                            Text("Indemnización: ${ExportHelper.formatGs(labRes.indemnizacionGs)}", style = MaterialTheme.typography.bodySmall)
                            Text("Vacaciones prop.: ${ExportHelper.formatGs(labRes.vacacionesGs)}", style = MaterialTheme.typography.bodySmall)
                            Text("Aguinaldo prop.: ${ExportHelper.formatGs(labRes.aguinaldoGs)}", style = MaterialTheme.typography.bodySmall)
                            Text("Horas extras (+50%): ${ExportHelper.formatGs(labRes.horasExtrasGs)}", style = MaterialTheme.typography.bodySmall)
                            HorizontalDivider(modifier = Modifier.padding(vertical = 4.dp))
                            Text(
                                text = "Total estimado: ${ExportHelper.formatGs(labRes.totalGs)}",
                                style = MaterialTheme.typography.titleMedium,
                                color = MaterialTheme.colorScheme.primary
                            )
                        }
                    }

                    Button(
                        onClick = {
                            onSaveCalculation(
                                CalculationType.LABORAL,
                                if (esDespido) "Liquidación por Despido" else "Liquidación por Renuncia",
                                salario,
                                labRes.totalGs,
                                labRes.totalGs,
                                "Antigüedad: $anios años · Meses: $meses · H. extras: $hex",
                                labRes.fundamento
                            )
                        },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Icon(Icons.Default.BookmarkAdd, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Guardar liquidación en la nube")
                    }
                }
            }
        }

        // Historial sincronizado + Exportación PDF / CSV
        if (savedList.isNotEmpty()) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Historial guardado (${savedList.size})",
                    style = MaterialTheme.typography.titleMedium
                )
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    IconButton(
                        onClick = {
                            ExportHelper.exportReportPdf(
                                context = context,
                                userName = "Profesional LEX IA",
                                cases = cases,
                                calculations = savedList,
                                alerts = alerts
                            ).onSuccess { context.startActivity(Intent.createChooser(it, "Compartir PDF")) }
                                .onFailure { onShowMessage(it.localizedMessage ?: "Error PDF") }
                        }
                    ) {
                        Icon(Icons.Default.PictureAsPdf, contentDescription = "Exportar PDF")
                    }
                    IconButton(
                        onClick = {
                            ExportHelper.exportReportCsv(
                                context = context,
                                cases = cases,
                                calculations = savedList,
                                alerts = alerts
                            ).onSuccess { context.startActivity(Intent.createChooser(it, "Compartir CSV")) }
                                .onFailure { onShowMessage(it.localizedMessage ?: "Error CSV") }
                        }
                    ) {
                        Icon(Icons.Default.TableChart, contentDescription = "Exportar CSV")
                    }
                }
            }

            savedList.take(8).forEach { calc ->
                Card(
                    shape = RoundedCornerShape(14.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text(calc.titulo, style = MaterialTheme.typography.titleSmall)
                        Text(
                            text = "${ExportHelper.formatGs(calc.resultadoMin)} – ${ExportHelper.formatGs(calc.resultadoMax)}",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.secondary,
                            fontWeight = FontWeight.Bold
                        )
                        Text(
                            text = "${calc.detalle} · ${calc.fundamentoLegal}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}

private fun anonymizeParaguayanPii(input: String): String {
    var out = input
    out = out.replace(Regex("[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}"), "[EMAIL_ANONIMIZADO]")
    out = out.replace(Regex("\\b\\d{1,2}\\.?\\d{3}\\.?\\d{3}(?:-\\d)?\\b"), "[CI_RUC_ANONIMIZADO]")
    out = out.replace(Regex("(?:\\+?595|0)?\\s?9\\d{2}[\\s-]?\\d{3}[\\s-]?\\d{3}"), "[TELEFONO_ANONIMIZADO]")
    return out
}
