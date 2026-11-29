package com.example.ui.screens

import android.content.Intent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AutoAwesome
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material.icons.filled.CloudDone
import androidx.compose.material.icons.filled.CloudOff
import androidx.compose.material.icons.filled.Description
import androidx.compose.material.icons.filled.FolderCopy
import androidx.compose.material.icons.filled.NotificationsActive
import androidx.compose.material.icons.filled.PictureAsPdf
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.example.data.model.CaseCategory
import com.example.data.model.LegalAlert
import com.example.data.model.LegalCase
import com.example.data.model.SavedCalculation
import com.example.data.model.UserProfile
import com.example.ui.theme.EmeraldAccent
import com.example.ui.theme.InkNavy
import com.example.ui.theme.TealBright
import com.example.ui.viewmodel.DateRangeFilter
import com.example.ui.viewmodel.UiState
import com.example.util.ExportHelper
import java.util.concurrent.TimeUnit

@Composable
fun DashboardScreen(
    userProfileState: UiState<UserProfile?>,
    casesState: UiState<List<LegalCase>>,
    calculationsState: UiState<List<SavedCalculation>>,
    alertsState: UiState<List<LegalAlert>>,
    isOnline: Boolean,
    onNavigateToLexia: () -> Unit,
    onNavigateToCalc: () -> Unit,
    onNavigateToModules: () -> Unit,
    onNavigateToVigilancia: () -> Unit,
    onShowMessage: (String) -> Unit
) {
    val context = LocalContext.current
    val profile = (userProfileState as? UiState.Success)?.data
    val cases = (casesState as? UiState.Success)?.data ?: emptyList()
    val calculations = (calculationsState as? UiState.Success)?.data ?: emptyList()
    val alerts = (alertsState as? UiState.Success)?.data ?: emptyList()

    var selectedRange by remember { mutableStateOf(DateRangeFilter.DAYS_30) }
    var selectedCategory by remember { mutableStateOf<CaseCategory?>(null) }
    var selectedBarCategory by remember { mutableStateOf<CaseCategory?>(null) }

    val nowMs = System.currentTimeMillis()
    val filteredCases = remember(cases, selectedRange, selectedCategory) {
        cases.filter { item ->
            val inRange = selectedRange.days?.let { days ->
                val ts = (item.updatedAt ?: item.createdAt)?.toDate()?.time ?: nowMs
                nowMs - ts <= TimeUnit.DAYS.toMillis(days.toLong())
            } ?: true
            val inCat = selectedCategory == null || item.categoryEnum() == selectedCategory
            inRange && inCat
        }
    }

    val unreadAlertsCount = alerts.count { !it.leida }
    val totalMontoGs = filteredCases.sumOf { it.montoGs }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        // Hero compacto corporativo + estado de sincronización en tiempo real
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.linearGradient(listOf(InkNavy, Color(0xFF0E5A68))),
                    shape = RoundedCornerShape(20.dp)
                )
                .padding(18.dp)
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Surface(
                        color = Color.White.copy(alpha = 0.14f),
                        shape = RoundedCornerShape(999.dp)
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Icon(
                                imageVector = if (isOnline) Icons.Default.CloudDone else Icons.Default.CloudOff,
                                contentDescription = null,
                                tint = TealBright,
                                modifier = Modifier.size(14.dp)
                            )
                            Spacer(modifier = Modifier.width(6.dp))
                            Text(
                                text = if (isOnline) "Nube sincronizada" else "Sin conexión · Caché activo",
                                style = MaterialTheme.typography.labelSmall,
                                color = Color.White
                            )
                        }
                    }
                    Text(
                        text = profile?.roleEnum()?.label ?: "Abogado",
                        style = MaterialTheme.typography.labelSmall,
                        color = TealBright
                    )
                }

                Text(
                    text = "Tecnología justa para el derecho paraguayo.",
                    style = MaterialTheme.typography.headlineSmall,
                    color = Color.White
                )
                Text(
                    text = "Bienvenido, ${profile?.displayName ?: "Profesional"}. Supervisión humana primero con respaldo BACN y CSJ.",
                    style = MaterialTheme.typography.bodySmall,
                    color = Color.White.copy(alpha = 0.86f)
                )

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Button(
                        onClick = onNavigateToLexia,
                        modifier = Modifier
                            .weight(1f)
                            .testTag("hero_open_lexia_button"),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = EmeraldAccent,
                            contentColor = Color.White
                        ),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Icon(Icons.Default.AutoAwesome, contentDescription = null, modifier = Modifier.size(17.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Chat Lexia", maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    OutlinedButton(
                        onClick = onNavigateToCalc,
                        modifier = Modifier
                            .weight(1f)
                            .testTag("hero_calc_button"),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = Color.White),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Icon(Icons.Default.Calculate, contentDescription = null, modifier = Modifier.size(17.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Honorarios", maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                }
            }
        }

        // KPIs en grilla compacta 2x2
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            KpiCard(
                modifier = Modifier.weight(1f).clickable { onNavigateToModules() },
                title = "Módulos LEX IA",
                value = "12",
                subtitle = "+3.000 fallos CSJ",
                icon = Icons.Default.Description
            )
            KpiCard(
                modifier = Modifier.weight(1f).clickable { onNavigateToVigilancia() },
                title = "Expedientes",
                value = "${filteredCases.size}",
                subtitle = ExportHelper.formatGs(totalMontoGs),
                icon = Icons.Default.FolderCopy
            )
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            KpiCard(
                modifier = Modifier.weight(1f).clickable { onNavigateToCalc() },
                title = "Cálculos guardados",
                value = "${calculations.size}",
                subtitle = "Ley 1376/88 y 213/93",
                icon = Icons.Default.Calculate
            )
            KpiCard(
                modifier = Modifier.weight(1f).clickable { onNavigateToVigilancia() },
                title = "Alertas activas",
                value = "$unreadAlertsCount",
                subtitle = "Monitoreo 3× diario",
                icon = Icons.Default.NotificationsActive
            )
        }

        // Tablero de Estadísticas Detalladas con filtros y gráfico interactivo
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(18.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
            elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column {
                        Text(
                            text = "Tablero de Estadísticas",
                            style = MaterialTheme.typography.titleLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        Text(
                            text = "Distribución por fuero y rango de fechas",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }

                // Filtro de rango de fechas
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    DateRangeFilter.entries.forEach { range ->
                        FilterChip(
                            selected = selectedRange == range,
                            onClick = { selectedRange = range },
                            label = { Text(range.label) }
                        )
                    }
                }

                // Filtro de categoría
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip(
                        selected = selectedCategory == null,
                        onClick = {
                            selectedCategory = null
                            selectedBarCategory = null
                        },
                        label = { Text("Todas") }
                    )
                    CaseCategory.entries.forEach { cat ->
                        FilterChip(
                            selected = selectedCategory == cat,
                            onClick = {
                                selectedCategory = if (selectedCategory == cat) null else cat
                                selectedBarCategory = selectedCategory
                            },
                            label = { Text(cat.label) }
                        )
                    }
                }

                // Gráfico de barras en Canvas
                val categoryCounts = remember(filteredCases) {
                    CaseCategory.entries.map { cat ->
                        cat to filteredCases.count { it.categoryEnum() == cat }
                    }
                }
                val maxCount = (categoryCounts.maxOfOrNull { it.second } ?: 0).coerceAtLeast(1)
                val barColor = MaterialTheme.colorScheme.secondary
                val barActiveColor = MaterialTheme.colorScheme.primary
                val trackColor = MaterialTheme.colorScheme.outlineVariant

                if (filteredCases.isEmpty() && calculations.isEmpty()) {
                    Surface(
                        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.6f),
                        shape = RoundedCornerShape(14.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Text(
                                text = "Aún no registraste expedientes ni cálculos en este periodo.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            Spacer(modifier = Modifier.height(6.dp))
                            Text(
                                text = "Registra un expediente en Vigilancia o guarda un cálculo en Honorarios para ver tus métricas en tiempo real.",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                } else {
                    Canvas(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(140.dp)
                            .padding(top = 6.dp)
                    ) {
                        val barCount = categoryCounts.size
                        val slotWidth = size.width / barCount
                        val barWidth = slotWidth * 0.52f
                        val chartHeight = size.height - 16.dp.toPx()

                        categoryCounts.forEachIndexed { idx, (cat, count) ->
                            val x = idx * slotWidth + (slotWidth - barWidth) / 2f
                            drawRoundRect(
                                color = trackColor,
                                topLeft = Offset(x, 8.dp.toPx()),
                                size = Size(barWidth, chartHeight),
                                cornerRadius = CornerRadius(12f, 12f)
                            )
                            val fillRatio = count.toFloat() / maxCount.toFloat()
                            val barH = (chartHeight * fillRatio).coerceAtLeast(if (count > 0) 14f else 0f)
                            if (barH > 0f) {
                                val topY = 8.dp.toPx() + (chartHeight - barH)
                                drawRoundRect(
                                    color = if (selectedBarCategory == cat) barActiveColor else barColor,
                                    topLeft = Offset(x, topY),
                                    size = Size(barWidth, barH),
                                    cornerRadius = CornerRadius(12f, 12f)
                                )
                            }
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        categoryCounts.forEach { (cat, count) ->
                            Column(
                                modifier = Modifier
                                    .weight(1f)
                                    .clickable {
                                        selectedBarCategory = if (selectedBarCategory == cat) null else cat
                                    },
                                horizontalAlignment = Alignment.CenterHorizontally
                            ) {
                                Text(
                                    text = "$count",
                                    style = MaterialTheme.typography.titleSmall,
                                    color = MaterialTheme.colorScheme.primary
                                )
                                Text(
                                    text = cat.name.take(5),
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    maxLines = 1
                                )
                            }
                        }
                    }

                    AnimatedVisibility(visible = selectedBarCategory != null) {
                        selectedBarCategory?.let { cat ->
                            val catCases = filteredCases.filter { it.categoryEnum() == cat }
                            val catSum = catCases.sumOf { it.montoGs }
                            Surface(
                                color = MaterialTheme.colorScheme.primaryContainer,
                                shape = RoundedCornerShape(10.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = "${cat.label}: ${catCases.size} expediente(s) · Cuantía acumulada ${ExportHelper.formatGs(catSum)}",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    modifier = Modifier.padding(10.dp)
                                )
                            }
                        }
                    }
                }

                // Exportación PDF y CSV
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Button(
                        onClick = {
                            ExportHelper.exportReportPdf(
                                context = context,
                                userName = profile?.displayName ?: "Profesional Legal",
                                cases = filteredCases,
                                calculations = calculations,
                                alerts = alerts
                            ).onSuccess { shareIntent ->
                                context.startActivity(Intent.createChooser(shareIntent, "Exportar informe PDF"))
                            }.onFailure { err ->
                                onShowMessage(err.localizedMessage ?: "Error al generar PDF.")
                            }
                        },
                        modifier = Modifier
                            .weight(1f)
                            .testTag("export_pdf_button"),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Icon(Icons.Default.PictureAsPdf, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Exportar PDF")
                    }

                    OutlinedButton(
                        onClick = {
                            ExportHelper.exportReportCsv(
                                context = context,
                                cases = filteredCases,
                                calculations = calculations,
                                alerts = alerts
                            ).onSuccess { shareIntent ->
                                context.startActivity(Intent.createChooser(shareIntent, "Exportar datos CSV"))
                            }.onFailure { err ->
                                onShowMessage(err.localizedMessage ?: "Error al generar CSV.")
                            }
                        },
                        modifier = Modifier
                            .weight(1f)
                            .testTag("export_csv_button"),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Icon(Icons.Default.TableChart, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text("Exportar CSV")
                    }
                }
            }
        }
    }
}

@Composable
private fun KpiCard(
    modifier: Modifier = Modifier,
    title: String,
    value: String,
    subtitle: String,
    icon: ImageVector
) {
    Card(
        modifier = modifier,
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
                    text = title,
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f)
                )
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.secondary,
                    modifier = Modifier.size(18.dp)
                )
            }
            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = value,
                style = MaterialTheme.typography.headlineMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            Text(
                text = subtitle,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }
    }
}
