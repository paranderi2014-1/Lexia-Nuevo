package com.example.ui

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.AutoAwesome
import androidx.compose.material.icons.filled.DarkMode
import androidx.compose.material.icons.filled.Dashboard
import androidx.compose.material.icons.filled.FolderShared
import androidx.compose.material.icons.filled.GridView
import androidx.compose.material.icons.filled.LightMode
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationRail
import androidx.compose.material3.NavigationRailItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.credentials.CredentialManager
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.R
import com.example.data.preferences.ThemePreference
import com.example.data.preferences.UserPreferencesStore
import com.example.data.repository.LegalRepository
import com.example.data.repository.LexiaAiRepository
import com.example.ui.auth.signOut
import com.example.ui.screens.AccountAndSourcesScreen
import com.example.ui.screens.DashboardScreen
import com.example.ui.screens.LexiaChatScreen
import com.example.ui.screens.ModulesAndCalcScreen
import com.example.ui.screens.VigilanciaScreen
import com.example.ui.viewmodel.LexIaViewModel
import com.example.util.ConnectivityObserver
import kotlinx.coroutines.launch

enum class MainTab(val label: String, val icon: ImageVector) {
    PANEL("Panel", Icons.Default.Dashboard),
    LEXIA("Lexia IA", Icons.Default.AutoAwesome),
    MODULOS("Módulos", Icons.Default.GridView),
    VIGILANCIA("Vigilancia", Icons.Default.FolderShared),
    CUENTA("Cuenta", Icons.Default.AccountCircle)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LexIaMainShell(
    currentUserId: String,
    isDarkMode: Boolean,
    prefsStore: UserPreferencesStore,
    onToggleTheme: (ThemePreference) -> Unit
) {
    val context = LocalContext.current
    val uriHandler = LocalUriHandler.current
    val scope = rememberCoroutineScope()
    val credentialManager = remember(context) { CredentialManager.create(context) }

    val viewModel: LexIaViewModel = viewModel(
        key = currentUserId,
        factory = viewModelFactory {
            initializer {
                val app = checkNotNull(this[APPLICATION_KEY])
                val repo = LegalRepository(app)
                val aiRepo = LexiaAiRepository()
                LexIaViewModel(repo, aiRepo, currentUserId)
            }
        }
    )

    val connectivityObserver = remember(context) { ConnectivityObserver(context) }
    val isOnline by connectivityObserver.observeIsOnline().collectAsStateWithLifecycle(initialValue = true)
    val localBiometric by prefsStore.biometricLockLocal.collectAsStateWithLifecycle(initialValue = false)
    val localReminder by prefsStore.dailyReminderLocal.collectAsStateWithLifecycle(initialValue = true)

    val userProfileState by viewModel.userProfile.collectAsStateWithLifecycle()
    val casesState by viewModel.casesState.collectAsStateWithLifecycle()
    val calculationsState by viewModel.calculationsState.collectAsStateWithLifecycle()
    val alertsState by viewModel.alertsState.collectAsStateWithLifecycle()
    val chatMessagesState by viewModel.chatMessagesState.collectAsStateWithLifecycle()
    val selectedAiMode by viewModel.selectedAiMode.collectAsStateWithLifecycle()
    val streamState by viewModel.streamState.collectAsStateWithLifecycle()
    val liveVoiceActive by viewModel.liveVoiceActive.collectAsStateWithLifecycle()
    val liveVoiceStatus by viewModel.liveVoiceStatus.collectAsStateWithLifecycle()
    val feedbackMessage by viewModel.feedbackMessage.collectAsStateWithLifecycle()

    var activeTab by rememberSaveable { mutableStateOf(MainTab.PANEL) }
    var modulesSubTab by rememberSaveable { mutableIntStateOf(0) }
    var accountSubTab by rememberSaveable { mutableIntStateOf(0) }
    var menuExpanded by remember { mutableStateOf(false) }

    val snackbarHostState = remember { SnackbarHostState() }

    LaunchedEffect(feedbackMessage) {
        feedbackMessage?.let { msg ->
            snackbarHostState.showSnackbar(msg)
            viewModel.clearFeedback()
        }
    }

    BackHandler(enabled = activeTab != MainTab.PANEL) {
        activeTab = MainTab.PANEL
    }

    Scaffold(
        snackbarHost = { SnackbarHost(hostState = snackbarHostState) },
        contentWindowInsets = WindowInsets.navigationBars,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.surface,
                    titleContentColor = MaterialTheme.colorScheme.onSurface
                ),
                title = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Image(
                            painter = painterResource(id = R.drawable.lex_ia_icon_foreground_1795986328392),
                            contentDescription = "LEX IA",
                            modifier = Modifier
                                .size(30.dp)
                                .clip(CircleShape)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Column {
                            Text(
                                text = "LEX IA PARAGUAY",
                                style = MaterialTheme.typography.titleMedium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = "www.lexiapy.com · ${activeTab.label}",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.secondary
                            )
                        }
                    }
                },
                actions = {
                    IconButton(
                        onClick = {
                            onToggleTheme(if (isDarkMode) ThemePreference.LIGHT else ThemePreference.DARK)
                        },
                        modifier = Modifier.testTag("theme_toggle_button")
                    ) {
                        Icon(
                            imageVector = if (isDarkMode) Icons.Default.LightMode else Icons.Default.DarkMode,
                            contentDescription = if (isDarkMode) "Cambiar a modo claro" else "Cambiar a modo oscuro"
                        )
                    }

                    Box {
                        IconButton(
                            onClick = { menuExpanded = true },
                            modifier = Modifier.testTag("services_dropdown_button")
                        ) {
                            Icon(Icons.Default.Menu, contentDescription = "Menú de servicios y secciones")
                        }
                        DropdownMenu(
                            expanded = menuExpanded,
                            onDismissRequest = { menuExpanded = false }
                        ) {
                            DropdownMenuItem(
                                text = { Text("Panel y Estadísticas") },
                                onClick = {
                                    menuExpanded = false
                                    activeTab = MainTab.PANEL
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Chat Lexia IA") },
                                onClick = {
                                    menuExpanded = false
                                    activeTab = MainTab.LEXIA
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Los 12 Módulos LEX IA") },
                                onClick = {
                                    menuExpanded = false
                                    modulesSubTab = 0
                                    activeTab = MainTab.MODULOS
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Calculadora Honorarios / Laboral") },
                                onClick = {
                                    menuExpanded = false
                                    modulesSubTab = 1
                                    activeTab = MainTab.MODULOS
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Vigilancia y Alertas CSJ") },
                                onClick = {
                                    menuExpanded = false
                                    activeTab = MainTab.VIGILANCIA
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Planes y Protocolo LEX IA") },
                                onClick = {
                                    menuExpanded = false
                                    accountSubTab = 1
                                    activeTab = MainTab.CUENTA
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Fuentes Oficiales (8 Portales)") },
                                onClick = {
                                    menuExpanded = false
                                    accountSubTab = 0
                                    activeTab = MainTab.CUENTA
                                }
                            )
                            HorizontalDivider()
                            DropdownMenuItem(
                                text = { Text("BACN Leyes Paraguayas ↗") },
                                onClick = {
                                    menuExpanded = false
                                    uriHandler.openUri("https://www.bacn.gov.py/leyes-paraguayas")
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("CSJ Jurisprudencia ↗") },
                                onClick = {
                                    menuExpanded = false
                                    uriHandler.openUri("https://www.csj.gov.py/jurisprudencia/")
                                }
                            )
                        }
                    }
                }
            )
        },
        bottomBar = {
            // La barra inferior se muestra en pantallas compactas (< 600dp)
        }
    ) { innerPadding ->
        BoxWithConstraints(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            val useRail = maxWidth >= 600.dp

            if (useRail) {
                Row(modifier = Modifier.fillMaxSize()) {
                    NavigationRail {
                        MainTab.entries.forEach { tab ->
                            NavigationRailItem(
                                selected = activeTab == tab,
                                onClick = { activeTab = tab },
                                icon = { Icon(tab.icon, contentDescription = tab.label) },
                                label = { Text(tab.label) }
                            )
                        }
                    }
                    Box(modifier = Modifier.weight(1f)) {
                        MainTabContent(
                            activeTab = activeTab,
                            modulesSubTab = modulesSubTab,
                            accountSubTab = accountSubTab,
                            viewModel = viewModel,
                            userProfileState = userProfileState,
                            casesState = casesState,
                            calculationsState = calculationsState,
                            alertsState = alertsState,
                            chatMessagesState = chatMessagesState,
                            selectedAiMode = selectedAiMode,
                            streamState = streamState,
                            liveVoiceActive = liveVoiceActive,
                            liveVoiceStatus = liveVoiceStatus,
                            isOnline = isOnline,
                            localBiometric = localBiometric,
                            localReminder = localReminder,
                            onNavigateTab = { activeTab = it },
                            onOpenCalculators = {
                                modulesSubTab = 1
                                activeTab = MainTab.MODULOS
                            },
                            onOpenModules = {
                                modulesSubTab = 0
                                activeTab = MainTab.MODULOS
                            },
                            onToggleBiometric = { scope.launch { prefsStore.setBiometricLock(it) } },
                            onToggleReminder = { scope.launch { prefsStore.setDailyReminder(it) } },
                            onSignOut = { signOut(credentialManager, scope) },
                            onShowMessage = { msg -> scope.launch { snackbarHostState.showSnackbar(msg) } }
                        )
                    }
                }
            } else {
                Column(modifier = Modifier.fillMaxSize()) {
                    Box(modifier = Modifier.weight(1f)) {
                        MainTabContent(
                            activeTab = activeTab,
                            modulesSubTab = modulesSubTab,
                            accountSubTab = accountSubTab,
                            viewModel = viewModel,
                            userProfileState = userProfileState,
                            casesState = casesState,
                            calculationsState = calculationsState,
                            alertsState = alertsState,
                            chatMessagesState = chatMessagesState,
                            selectedAiMode = selectedAiMode,
                            streamState = streamState,
                            liveVoiceActive = liveVoiceActive,
                            liveVoiceStatus = liveVoiceStatus,
                            isOnline = isOnline,
                            localBiometric = localBiometric,
                            localReminder = localReminder,
                            onNavigateTab = { activeTab = it },
                            onOpenCalculators = {
                                modulesSubTab = 1
                                activeTab = MainTab.MODULOS
                            },
                            onOpenModules = {
                                modulesSubTab = 0
                                activeTab = MainTab.MODULOS
                            },
                            onToggleBiometric = { scope.launch { prefsStore.setBiometricLock(it) } },
                            onToggleReminder = { scope.launch { prefsStore.setDailyReminder(it) } },
                            onSignOut = { signOut(credentialManager, scope) },
                            onShowMessage = { msg -> scope.launch { snackbarHostState.showSnackbar(msg) } }
                        )
                    }
                    NavigationBar {
                        MainTab.entries.forEach { tab ->
                            NavigationBarItem(
                                selected = activeTab == tab,
                                onClick = { activeTab = tab },
                                icon = { Icon(tab.icon, contentDescription = tab.label) },
                                label = { Text(tab.label, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                                modifier = Modifier.testTag("nav_${tab.name.lowercase()}")
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MainTabContent(
    activeTab: MainTab,
    modulesSubTab: Int,
    accountSubTab: Int,
    viewModel: LexIaViewModel,
    userProfileState: com.example.ui.viewmodel.UiState<com.example.data.model.UserProfile?>,
    casesState: com.example.ui.viewmodel.UiState<List<com.example.data.model.LegalCase>>,
    calculationsState: com.example.ui.viewmodel.UiState<List<com.example.data.model.SavedCalculation>>,
    alertsState: com.example.ui.viewmodel.UiState<List<com.example.data.model.LegalAlert>>,
    chatMessagesState: com.example.ui.viewmodel.UiState<List<com.example.data.model.ChatMessageRecord>>,
    selectedAiMode: com.example.data.model.LexiaAiMode,
    streamState: com.example.ui.viewmodel.LexiaStreamState,
    liveVoiceActive: Boolean,
    liveVoiceStatus: String?,
    isOnline: Boolean,
    localBiometric: Boolean,
    localReminder: Boolean,
    onNavigateTab: (MainTab) -> Unit,
    onOpenCalculators: () -> Unit,
    onOpenModules: () -> Unit,
    onToggleBiometric: (Boolean) -> Unit,
    onToggleReminder: (Boolean) -> Unit,
    onSignOut: () -> Unit,
    onShowMessage: (String) -> Unit
) {
    AnimatedContent(
        targetState = activeTab,
        transitionSpec = { fadeIn() togetherWith fadeOut() },
        label = "screen_transition"
    ) { tab ->
        when (tab) {
            MainTab.PANEL -> DashboardScreen(
                userProfileState = userProfileState,
                casesState = casesState,
                calculationsState = calculationsState,
                alertsState = alertsState,
                isOnline = isOnline,
                onNavigateToLexia = { onNavigateTab(MainTab.LEXIA) },
                onNavigateToCalc = onOpenCalculators,
                onNavigateToModules = onOpenModules,
                onNavigateToVigilancia = { onNavigateTab(MainTab.VIGILANCIA) },
                onShowMessage = onShowMessage
            )

            MainTab.LEXIA -> LexiaChatScreen(
                messagesState = chatMessagesState,
                selectedMode = selectedAiMode,
                streamState = streamState,
                liveVoiceActive = liveVoiceActive,
                liveVoiceStatus = liveVoiceStatus,
                onSelectMode = viewModel::setAiMode,
                onSendPrompt = viewModel::sendLexiaPrompt,
                onClearHistory = viewModel::clearChatHistory,
                onStartLiveVoice = viewModel::startLiveVoice,
                onStopLiveVoice = viewModel::stopLiveVoice
            )

            MainTab.MODULOS -> ModulesAndCalcScreen(
                initialSubTab = modulesSubTab,
                calculationsState = calculationsState,
                casesState = casesState,
                alertsState = alertsState,
                onCalculateHonorarios = viewModel::calculateHonorarios,
                onCalculateLaboral = viewModel::calculateLaboral,
                onSaveCalculation = viewModel::saveCalculationToCloud,
                onSendToLexia = { prompt ->
                    onNavigateTab(MainTab.LEXIA)
                    viewModel.sendLexiaPrompt(prompt)
                },
                onGoToVigilancia = { onNavigateTab(MainTab.VIGILANCIA) },
                onShowMessage = onShowMessage
            )

            MainTab.VIGILANCIA -> VigilanciaScreen(
                casesState = casesState,
                alertsState = alertsState,
                onAddCase = viewModel::addCase,
                onUpdateCase = viewModel::updateCaseProgress,
                onDeleteCase = viewModel::deleteCase,
                onAddAlert = viewModel::addAlert,
                onToggleAlertRead = viewModel::toggleAlertRead
            )

            MainTab.CUENTA -> AccountAndSourcesScreen(
                initialSubTab = accountSubTab,
                userProfileState = userProfileState,
                casesState = casesState,
                calculationsState = calculationsState,
                alertsState = alertsState,
                localBiometricEnabled = localBiometric,
                localDailyReminder = localReminder,
                onToggleBiometric = onToggleBiometric,
                onToggleReminder = onToggleReminder,
                onSaveProfileSettings = viewModel::updateUserSettings,
                onSelectPlan = viewModel::selectPlan,
                onSignOut = onSignOut,
                onShowMessage = onShowMessage
            )
        }
    }
}
