package com.example.ui.screens

import android.Manifest
import android.content.Intent
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Logout
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Fingerprint
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.OpenInNew
import androidx.compose.material.icons.filled.PictureAsPdf
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material.icons.filled.Verified
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.fragment.app.FragmentActivity
import com.example.data.model.LegalAlert
import com.example.data.model.LegalCase
import com.example.data.model.LexParaguayCatalog
import com.example.data.model.PlanTier
import com.example.data.model.SavedCalculation
import com.example.data.model.UserProfile
import com.example.data.model.UserRole
import com.example.security.BiometricHelper
import com.example.ui.theme.EmeraldAccent
import com.example.ui.theme.InkNavy
import com.example.ui.viewmodel.UiState
import com.example.util.ExportHelper
import com.example.util.NotificationHelper

@Composable
fun AccountAndSourcesScreen(
    initialSubTab: Int,
    userProfileState: UiState<UserProfile?>,
    casesState: UiState<List<LegalCase>>,
    calculationsState: UiState<List<SavedCalculation>>,
    alertsState: UiState<List<LegalAlert>>,
    localBiometricEnabled: Boolean,
    localDailyReminder: Boolean,
    onToggleBiometric: (Boolean) -> Unit,
    onToggleReminder: (Boolean) -> Unit,
    onSaveProfileSettings: (String, UserRole, Boolean, Boolean) -> Unit,
    onSelectPlan: (PlanTier) -> Unit,
    onSignOut: () -> Unit,
    onShowMessage: (String) -> Unit
) {
    val context = LocalContext.current
    val uriHandler = LocalUriHandler.current
    var subTab by rememberSaveable(initialSubTab) { mutableIntStateOf(initialSubTab) }

    val profile = (userProfileState as? UiState.Success)?.data
    val cases = (casesState as? UiState.Success)?.data ?: emptyList()
    val calculations = (calculationsState as? UiState.Success)?.data ?: emptyList()
    val alerts = (alertsState as? UiState.Success)?.data ?: emptyList()

    val notifPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            NotificationHelper.showLegalNotification(
                context,
                "Recordatorios LEX IA activos",
                "Recibirás avisos diarios sobre vencimientos procesales y novedades BACN/CSJ."
            )
            onShowMessage("Permiso de notificaciones concedido.")
        } else {
            onShowMessage("Permiso de notificaciones denegado por el sistema.")
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) {
        SingleChoiceSegmentedButtonRow(modifier = Modifier.fillMaxWidth()) {
            SegmentedButton(
                selected = subTab == 0,
                onClick = { subTab = 0 },
                shape = SegmentedButtonDefaults.itemShape(index = 0, count = 3)
            ) {
                Text("Fuentes", maxLines = 1)
            }
            SegmentedButton(
                selected = subTab == 1,
                onClick = { subTab = 1 },
                shape = SegmentedButtonDefaults.itemShape(index = 1, count = 3)
            ) {
                Text("Planes", maxLines = 1)
            }
            SegmentedButton(
                selected = subTab == 2,
                onClick = { subTab = 2 },
                shape = SegmentedButtonDefaults.itemShape(index = 2, count = 3)
            ) {
                Text("Cuenta", maxLines = 1)
            }
        }

        Spacer(modifier = Modifier.height(10.dp))

        when (subTab) {
            0 -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    item {
                        Text(
                            text = "Fuentes oficiales del Estado paraguayo",
                            style = MaterialTheme.typography.titleLarge,
                            color = MaterialTheme.colorScheme.primary
                        )
                        Text(
                            text = "LEX IA PARAGUAY orienta y resume. La fuente oficial manda. Toca cualquier portal para verificar.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                    items(LexParaguayCatalog.officialSources, key = { it.url }) { src ->
                        Card(
                            shape = RoundedCornerShape(14.dp),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { uriHandler.openUri(src.url) }
                        ) {
                            Row(
                                modifier = Modifier.padding(14.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(src.name, style = MaterialTheme.typography.titleSmall)
                                    Text(
                                        text = src.subtitle,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                    Text(
                                        text = src.url,
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.secondary
                                    )
                                }
                                Icon(
                                    Icons.Default.OpenInNew,
                                    contentDescription = "Abrir ${src.name}",
                                    tint = MaterialTheme.colorScheme.secondary
                                )
                            }
                        }
                    }
                }
            }

            1 -> {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Text(
                        text = "Planes en Guaraníes (IVA incluido)",
                        style = MaterialTheme.typography.titleLarge,
                        color = MaterialTheme.colorScheme.primary
                    )

                    PlanTier.entries.filter { it != PlanTier.FREE }.forEach { plan ->
                        val isSelected = profile?.planEnum() == plan
                        val isFounder = plan == PlanTier.MIEMBRO_FUNDADOR
                        Card(
                            shape = RoundedCornerShape(16.dp),
                            colors = CardDefaults.cardColors(
                                containerColor = if (isFounder) InkNavy else MaterialTheme.colorScheme.surface
                            ),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(modifier = Modifier.padding(16.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(
                                        text = plan.title,
                                        style = MaterialTheme.typography.titleMedium,
                                        color = if (isFounder) Color.White else MaterialTheme.colorScheme.onSurface
                                    )
                                    if (plan.highlight) {
                                        Surface(
                                            color = EmeraldAccent,
                                            shape = RoundedCornerShape(999.dp)
                                        ) {
                                            Text(
                                                "Más elegido",
                                                style = MaterialTheme.typography.labelSmall,
                                                color = Color.White,
                                                modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp)
                                            )
                                        }
                                    }
                                }
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(
                                    text = "${plan.priceGs} · ${plan.cadence}",
                                    style = MaterialTheme.typography.titleLarge,
                                    color = if (isFounder) Color(0xFF14B8A6) else MaterialTheme.colorScheme.primary
                                )
                                Spacer(modifier = Modifier.height(8.dp))
                                plan.features.forEach { feat ->
                                    Row(
                                        modifier = Modifier.padding(vertical = 2.dp),
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Icon(
                                            Icons.Default.Check,
                                            contentDescription = null,
                                            tint = if (isFounder) Color(0xFF14B8A6) else EmeraldAccent,
                                            modifier = Modifier.size(16.dp)
                                        )
                                        Spacer(modifier = Modifier.width(6.dp))
                                        Text(
                                            text = feat,
                                            style = MaterialTheme.typography.bodySmall,
                                            color = if (isFounder) Color.White.copy(alpha = 0.9f) else MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                                Spacer(modifier = Modifier.height(10.dp))
                                Button(
                                    onClick = { onSelectPlan(plan) },
                                    modifier = Modifier.fillMaxWidth(),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = if (isSelected) MaterialTheme.colorScheme.secondary else EmeraldAccent
                                    )
                                ) {
                                    Text(if (isSelected) "Plan Activo en Perfil" else "Seleccionar ${plan.title}")
                                }
                            }
                        }
                    }

                    // Protocolo LEX IA + Normativa de referencia
                    Card(
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                    ) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            Text("Protocolo LEX IA", style = MaterialTheme.typography.titleMedium)
                            LexParaguayCatalog.protocolRules.forEach { rule ->
                                Text("✓ $rule", style = MaterialTheme.typography.bodySmall)
                            }
                            HorizontalDivider(modifier = Modifier.padding(vertical = 6.dp))
                            Text("Normativa de referencia", style = MaterialTheme.typography.titleMedium)
                            LexParaguayCatalog.referenceNorms.forEach { norm ->
                                Text("• $norm", style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                }
            }

            else -> {
                var nameDraft by remember(profile?.displayName) {
                    mutableStateOf(profile?.displayName ?: "Profesional Legal")
                }
                var roleDraft by remember(profile?.role) {
                    mutableStateOf(profile?.roleEnum() ?: UserRole.ABOGADO)
                }

                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Card(
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                    ) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Default.Verified, contentDescription = null, tint = EmeraldAccent)
                                Spacer(modifier = Modifier.width(8.dp))
                                Column {
                                    Text(profile?.displayName ?: "Cuenta Google", style = MaterialTheme.typography.titleMedium)
                                    Text(
                                        text = profile?.email ?: "Autenticado con Google",
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }

                            OutlinedTextField(
                                value = nameDraft,
                                onValueChange = { nameDraft = it },
                                label = { Text("Nombre profesional") },
                                singleLine = true,
                                modifier = Modifier.fillMaxWidth()
                            )

                            Text("Rol en el estudio / plataforma", style = MaterialTheme.typography.labelMedium)
                            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                UserRole.entries.forEach { r ->
                                    FilterChip(
                                        selected = roleDraft == r,
                                        onClick = { roleDraft = r },
                                        label = { Text(r.name) }
                                    )
                                }
                            }
                            Text(
                                text = roleDraft.permissionsSummary,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )

                            Button(
                                onClick = {
                                    onSaveProfileSettings(
                                        nameDraft,
                                        roleDraft,
                                        localBiometricEnabled,
                                        localDailyReminder
                                    )
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text("Guardar rol y perfil")
                            }
                        }
                    }

                    Card(
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                    ) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Text("Seguridad Biométrica y Alertas", style = MaterialTheme.typography.titleMedium)

                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Row(
                                    modifier = Modifier.weight(1f),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(Icons.Default.Fingerprint, contentDescription = null, tint = MaterialTheme.colorScheme.secondary)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Column {
                                        Text("Bloqueo biométrico", style = MaterialTheme.typography.bodyMedium)
                                        Text(
                                            "Solicita huella o PIN al abrir la app",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                                Switch(
                                    checked = localBiometricEnabled,
                                    onCheckedChange = { enable ->
                                        val activity = context as? FragmentActivity
                                        if (enable) {
                                            if (activity != null && BiometricHelper.isBiometricOrDeviceCredentialAvailable(activity)) {
                                                BiometricHelper.authenticate(
                                                    activity = activity,
                                                    title = "Activar Protección Biométrica",
                                                    subtitle = "Verifica tu huella o PIN para activar el bloqueo",
                                                    onSuccess = {
                                                        onToggleBiometric(true)
                                                        onSaveProfileSettings(nameDraft, roleDraft, true, localDailyReminder)
                                                    },
                                                    onError = { msg -> onShowMessage(msg) }
                                                )
                                            } else {
                                                // Sin huella ni PIN disponible el bloqueo no podría pedirse nunca.
                                                onShowMessage("Este dispositivo no tiene huella ni PIN configurado para el bloqueo.")
                                                onToggleBiometric(false)
                                            }
                                        } else {
                                            onToggleBiometric(false)
                                            onSaveProfileSettings(nameDraft, roleDraft, false, localDailyReminder)
                                        }
                                    }
                                )
                            }

                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Row(
                                    modifier = Modifier.weight(1f),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(Icons.Default.Notifications, contentDescription = null, tint = MaterialTheme.colorScheme.secondary)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Column {
                                        Text("Recordatorios diarios", style = MaterialTheme.typography.bodyMedium)
                                        Text(
                                            "Avisos de plazos y cambios legales",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                                Switch(
                                    checked = localDailyReminder,
                                    onCheckedChange = { enable ->
                                        onToggleReminder(enable)
                                        onSaveProfileSettings(nameDraft, roleDraft, localBiometricEnabled, enable)
                                        if (enable && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                                            !NotificationHelper.hasNotificationPermission(context)
                                        ) {
                                            notifPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                                        }
                                    }
                                )
                            }

                            OutlinedButton(
                                onClick = {
                                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                                        !NotificationHelper.hasNotificationPermission(context)
                                    ) {
                                        notifPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                                    } else {
                                        NotificationHelper.showLegalNotification(
                                            context,
                                            "Recordatorio LEX IA PARAGUAY",
                                            "Control de actuaciones CSJ (7:01, 9:30, 13:01) activo."
                                        )
                                        onShowMessage("Notificación de prueba enviada.")
                                    }
                                },
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text("Probar notificación de recordatorio")
                            }
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        OutlinedButton(
                            onClick = {
                                ExportHelper.exportReportPdf(
                                    context,
                                    profile?.displayName ?: "Profesional",
                                    cases,
                                    calculations,
                                    alerts
                                ).onSuccess { context.startActivity(Intent.createChooser(it, "Exportar PDF")) }
                                    .onFailure { onShowMessage(it.localizedMessage ?: "Error PDF") }
                            },
                            modifier = Modifier.weight(1f)
                        ) {
                            Icon(Icons.Default.PictureAsPdf, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text("PDF Total")
                        }
                        OutlinedButton(
                            onClick = {
                                ExportHelper.exportReportCsv(context, cases, calculations, alerts)
                                    .onSuccess { context.startActivity(Intent.createChooser(it, "Exportar CSV")) }
                                    .onFailure { onShowMessage(it.localizedMessage ?: "Error CSV") }
                            },
                            modifier = Modifier.weight(1f)
                        ) {
                            Icon(Icons.Default.TableChart, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text("CSV Total")
                        }
                    }

                    Button(
                        onClick = onSignOut,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = MaterialTheme.colorScheme.error,
                            contentColor = MaterialTheme.colorScheme.onError
                        ),
                        modifier = Modifier
                            .fillMaxWidth()
                            .testTag("sign_out_button")
                    ) {
                        Icon(Icons.AutoMirrored.Filled.Logout, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(8.dp))
                        Text("Cerrar sesión")
                    }
                }
            }
        }
    }
}
