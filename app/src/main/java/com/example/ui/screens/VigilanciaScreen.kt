package com.example.ui.screens

import android.Manifest
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.NotificationsActive
import androidx.compose.material.icons.filled.OpenInNew
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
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
import androidx.compose.ui.unit.dp
import com.example.data.model.AlertCategory
import com.example.data.model.CaseCategory
import com.example.data.model.CaseStatus
import com.example.data.model.LegalAlert
import com.example.data.model.LegalCase
import com.example.ui.viewmodel.UiState
import com.example.util.ExportHelper
import com.example.util.NotificationHelper

@Composable
fun VigilanciaScreen(
    casesState: UiState<List<LegalCase>>,
    alertsState: UiState<List<LegalAlert>>,
    onAddCase: (String, String, String, CaseCategory, Long, String?, String?, Boolean) -> Unit,
    onUpdateCase: (String, CaseStatus, String?, String?, Boolean) -> Unit,
    onDeleteCase: (String) -> Unit,
    onAddAlert: (String, String, String, String, AlertCategory) -> Unit,
    onToggleAlertRead: (String, Boolean) -> Unit
) {
    val context = LocalContext.current
    val uriHandler = LocalUriHandler.current

    var subTab by rememberSaveable { mutableIntStateOf(0) } // 0 = Expedientes, 1 = Alertas
    var search by rememberSaveable { mutableStateOf("") }
    var filterCat by remember { mutableStateOf<CaseCategory?>(null) }

    var showAddCaseDialog by remember { mutableStateOf(false) }
    var editingCase by remember { mutableStateOf<LegalCase?>(null) }
    var showAddAlertDialog by remember { mutableStateOf(false) }

    // Contenido de la alerta pendiente: se muestra cuando el usuario concede el permiso.
    var pendingNotifTitulo by remember { mutableStateOf<String?>(null) }
    var pendingNotifResumen by remember { mutableStateOf<String?>(null) }

    val notifLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { granted ->
        val tituloPendiente = pendingNotifTitulo
        if (granted && tituloPendiente != null) {
            NotificationHelper.showLegalNotification(context, tituloPendiente, pendingNotifResumen.orEmpty())
        }
        pendingNotifTitulo = null
        pendingNotifResumen = null
    }

    val cases = (casesState as? UiState.Success)?.data ?: emptyList()
    val alerts = (alertsState as? UiState.Success)?.data ?: emptyList()

    Scaffold(
        floatingActionButton = {
            FloatingActionButton(
                onClick = {
                    if (subTab == 0) showAddCaseDialog = true else showAddAlertDialog = true
                },
                modifier = Modifier.testTag("vigilancia_fab")
            ) {
                Icon(Icons.Default.Add, contentDescription = "Agregar registro")
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 14.dp, vertical = 10.dp)
        ) {
            SingleChoiceSegmentedButtonRow(modifier = Modifier.fillMaxWidth()) {
                SegmentedButton(
                    selected = subTab == 0,
                    onClick = { subTab = 0 },
                    shape = SegmentedButtonDefaults.itemShape(index = 0, count = 2),
                    modifier = Modifier.testTag("subtab_expedientes")
                ) {
                    Text("Expedientes (${cases.size})")
                }
                SegmentedButton(
                    selected = subTab == 1,
                    onClick = { subTab = 1 },
                    shape = SegmentedButtonDefaults.itemShape(index = 1, count = 2),
                    modifier = Modifier.testTag("subtab_alertas")
                ) {
                    Text("Alertas (${alerts.size})")
                }
            }

            Spacer(modifier = Modifier.height(10.dp))

            if (subTab == 0) {
                OutlinedTextField(
                    value = search,
                    onValueChange = { search = it },
                    placeholder = { Text("Buscar por carátula, N° o juzgado...") },
                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                    singleLine = true,
                    shape = RoundedCornerShape(14.dp),
                    modifier = Modifier.fillMaxWidth()
                )
                Spacer(modifier = Modifier.height(6.dp))
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    FilterChip(
                        selected = filterCat == null,
                        onClick = { filterCat = null },
                        label = { Text("Todos") }
                    )
                    CaseCategory.entries.forEach { cat ->
                        FilterChip(
                            selected = filterCat == cat,
                            onClick = { filterCat = if (filterCat == cat) null else cat },
                            label = { Text(cat.label) }
                        )
                    }
                }
                Spacer(modifier = Modifier.height(8.dp))

                val filteredCases = remember(cases, search, filterCat) {
                    val q = search.trim().lowercase()
                    cases.filter { c ->
                        val catOk = filterCat == null || c.categoryEnum() == filterCat
                        val qOk = q.isEmpty() ||
                            c.caratula.lowercase().contains(q) ||
                            c.numeroExpediente.lowercase().contains(q) ||
                            c.juzgado.lowercase().contains(q)
                        catOk && qOk
                    }
                }

                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (filteredCases.isEmpty()) {
                        item {
                            Surface(
                                color = MaterialTheme.colorScheme.surface,
                                shape = RoundedCornerShape(16.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Column(modifier = Modifier.padding(18.dp)) {
                                    Text(
                                        text = "Sin expedientes registrados",
                                        style = MaterialTheme.typography.titleMedium
                                    )
                                    Spacer(modifier = Modifier.height(4.dp))
                                    Text(
                                        text = "Toca el botón + para registrar un expediente y activar su seguimiento sincronizado.",
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                    Spacer(modifier = Modifier.height(8.dp))
                                    OutlinedButton(onClick = { uriHandler.openUri("https://apps.csj.gov.py/ingresos-judiciales") }) {
                                        Text("Consultar Ingresos Judiciales CSJ ↗")
                                    }
                                }
                            }
                        }
                    }

                    items(filteredCases, key = { it.id }) { item ->
                        Card(
                            shape = RoundedCornerShape(16.dp),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { editingCase = item }
                        ) {
                            Column(modifier = Modifier.padding(14.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Surface(
                                        color = MaterialTheme.colorScheme.primaryContainer,
                                        shape = RoundedCornerShape(999.dp)
                                    ) {
                                        Text(
                                            text = "Exp. ${item.numeroExpediente}",
                                            style = MaterialTheme.typography.labelSmall,
                                            color = MaterialTheme.colorScheme.primary,
                                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp)
                                        )
                                    }
                                    Text(
                                        text = item.statusEnum().label,
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.secondary,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(item.caratula, style = MaterialTheme.typography.titleMedium)
                                Text(
                                    text = "${item.juzgado} · ${item.categoryEnum().label} · ${ExportHelper.formatGs(item.montoGs)}",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                if (!item.ultimaActuacion.isNullOrBlank()) {
                                    Spacer(modifier = Modifier.height(4.dp))
                                    Text(
                                        text = "Última actuación: ${item.ultimaActuacion}",
                                        style = MaterialTheme.typography.bodySmall
                                    )
                                }
                                if (!item.proximoVencimiento.isNullOrBlank()) {
                                    Text(
                                        text = "Vencimiento: ${item.proximoVencimiento}",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.tertiary
                                    )
                                }
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.End
                                ) {
                                    IconButton(onClick = { onDeleteCase(item.id) }) {
                                        Icon(
                                            Icons.Default.DeleteOutline,
                                            contentDescription = "Eliminar expediente",
                                            tint = MaterialTheme.colorScheme.error
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    items(alerts, key = { it.id }) { alert ->
                        Card(
                            shape = RoundedCornerShape(16.dp),
                            colors = CardDefaults.cardColors(
                                containerColor = if (alert.leida) {
                                    MaterialTheme.colorScheme.surface
                                } else {
                                    MaterialTheme.colorScheme.surfaceVariant
                                }
                            ),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(modifier = Modifier.padding(14.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(
                                        text = alert.categoryEnum().label,
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.secondary,
                                        fontWeight = FontWeight.Bold
                                    )
                                    IconButton(
                                        onClick = { onToggleAlertRead(alert.id, !alert.leida) },
                                        modifier = Modifier.size(32.dp)
                                    ) {
                                        Icon(
                                            imageVector = if (alert.leida) Icons.Default.CheckCircle else Icons.Default.NotificationsActive,
                                            contentDescription = "Marcar como leída",
                                            tint = if (alert.leida) MaterialTheme.colorScheme.secondary else MaterialTheme.colorScheme.primary
                                        )
                                    }
                                }
                                Text(alert.titulo, style = MaterialTheme.typography.titleMedium)
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(
                                    text = alert.resumen,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Spacer(modifier = Modifier.height(6.dp))
                                Row(
                                    modifier = Modifier
                                        .clickable { uriHandler.openUri(alert.fuenteUrl) }
                                        .padding(vertical = 4.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        Icons.Default.OpenInNew,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.secondary,
                                        modifier = Modifier.size(15.dp)
                                    )
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = "Verificar en ${alert.fuenteNombre}",
                                        style = MaterialTheme.typography.labelMedium,
                                        color = MaterialTheme.colorScheme.secondary
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (showAddCaseDialog) {
        var caratula by remember { mutableStateOf("") }
        var numero by remember { mutableStateOf("") }
        var juzgado by remember { mutableStateOf("") }
        var monto by remember { mutableStateOf("0") }
        var actuacion by remember { mutableStateOf("") }
        var vencimiento by remember { mutableStateOf("") }
        var categoria by remember { mutableStateOf(CaseCategory.CIVIL) }
        var vigilancia by remember { mutableStateOf(true) }

        AlertDialog(
            onDismissRequest = { showAddCaseDialog = false },
            title = { Text("Nuevo Expediente CSJ") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = caratula,
                        onValueChange = { caratula = it },
                        label = { Text("Carátula") },
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = numero,
                        onValueChange = { numero = it },
                        label = { Text("N° de Expediente / Año") },
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = juzgado,
                        onValueChange = { juzgado = it },
                        label = { Text("Juzgado / Sala") },
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = monto,
                        onValueChange = { monto = it.filter { c -> c.isDigit() } },
                        label = { Text("Cuantía (Gs.)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = actuacion,
                        onValueChange = { actuacion = it },
                        label = { Text("Última actuación (opcional)") },
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = vencimiento,
                        onValueChange = { vencimiento = it },
                        label = { Text("Próximo vencimiento (opcional)") },
                        singleLine = true
                    )
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        CaseCategory.entries.forEach { cat ->
                            FilterChip(
                                selected = categoria == cat,
                                onClick = { categoria = cat },
                                label = { Text(cat.label) }
                            )
                        }
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("Monitoreo 3× diario", style = MaterialTheme.typography.bodySmall)
                        Switch(checked = vigilancia, onCheckedChange = { vigilancia = it })
                    }
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        onAddCase(
                            caratula,
                            numero,
                            juzgado,
                            categoria,
                            monto.toLongOrNull() ?: 0L,
                            actuacion.ifBlank { null },
                            vencimiento.ifBlank { null },
                            vigilancia
                        )
                        showAddCaseDialog = false
                    },
                    enabled = caratula.trim().length >= 2 && numero.trim().length >= 2 && juzgado.trim().length >= 2
                ) {
                    Text("Guardar")
                }
            },
            dismissButton = {
                TextButton(onClick = { showAddCaseDialog = false }) { Text("Cancelar") }
            }
        )
    }

    editingCase?.let { item ->
        var estado by remember(item.id) { mutableStateOf(item.statusEnum()) }
        var actuacion by remember(item.id) { mutableStateOf(item.ultimaActuacion.orEmpty()) }
        var vencimiento by remember(item.id) { mutableStateOf(item.proximoVencimiento.orEmpty()) }
        var vigilancia by remember(item.id) { mutableStateOf(item.vigilanciaActiva) }
        val isLockedArchived = item.statusEnum() == CaseStatus.ARCHIVADO

        AlertDialog(
            onDismissRequest = { editingCase = null },
            title = { Text("Actualizar ${item.numeroExpediente}") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (isLockedArchived) {
                        Text(
                            text = "Este expediente está en estado Archivado (cierre definitivo).",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.error
                        )
                    }
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        CaseStatus.entries.forEach { st ->
                            FilterChip(
                                selected = estado == st,
                                onClick = { if (!isLockedArchived) estado = st },
                                label = { Text(st.label) }
                            )
                        }
                    }
                    OutlinedTextField(
                        value = actuacion,
                        onValueChange = { actuacion = it },
                        enabled = !isLockedArchived,
                        label = { Text("Última actuación") }
                    )
                    OutlinedTextField(
                        value = vencimiento,
                        onValueChange = { vencimiento = it },
                        enabled = !isLockedArchived,
                        label = { Text("Próximo vencimiento") }
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("Vigilancia activa", style = MaterialTheme.typography.bodySmall)
                        Switch(
                            checked = vigilancia,
                            onCheckedChange = { if (!isLockedArchived) vigilancia = it }
                        )
                    }
                }
            },
            confirmButton = {
                if (!isLockedArchived) {
                    Button(
                        onClick = {
                            onUpdateCase(
                                item.id,
                                estado,
                                actuacion.ifBlank { null },
                                vencimiento.ifBlank { null },
                                vigilancia
                            )
                            editingCase = null
                        }
                    ) {
                        Text("Actualizar")
                    }
                }
            },
            dismissButton = {
                TextButton(onClick = { editingCase = null }) { Text("Cerrar") }
            }
        )
    }

    if (showAddAlertDialog) {
        var titulo by remember { mutableStateOf("") }
        var resumen by remember { mutableStateOf("") }
        var categoria by remember { mutableStateOf(AlertCategory.PLAZO) }

        AlertDialog(
            onDismissRequest = { showAddAlertDialog = false },
            title = { Text("Nuevo Recordatorio / Alerta") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = titulo,
                        onValueChange = { titulo = it },
                        label = { Text("Título del recordatorio o plazo") },
                        singleLine = true
                    )
                    OutlinedTextField(
                        value = resumen,
                        onValueChange = { resumen = it },
                        label = { Text("Detalle o actuación a controlar") },
                        minLines = 2
                    )
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        AlertCategory.entries.forEach { cat ->
                            FilterChip(
                                selected = categoria == cat,
                                onClick = { categoria = cat },
                                label = { Text(cat.label) }
                            )
                        }
                    }
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        onAddAlert(
                            titulo,
                            resumen,
                            "CSJ Portal",
                            "https://www.csj.gov.py/portal",
                            categoria
                        )
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                            !NotificationHelper.hasNotificationPermission(context)
                        ) {
                            pendingNotifTitulo = titulo
                            pendingNotifResumen = resumen
                            notifLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                        } else {
                            NotificationHelper.showLegalNotification(context, titulo, resumen)
                        }
                        showAddAlertDialog = false
                    },
                    enabled = titulo.trim().length >= 2 && resumen.trim().length >= 2
                ) {
                    Text("Crear alerta")
                }
            },
            dismissButton = {
                TextButton(onClick = { showAddAlertDialog = false }) { Text("Cancelar") }
            }
        )
    }
}
