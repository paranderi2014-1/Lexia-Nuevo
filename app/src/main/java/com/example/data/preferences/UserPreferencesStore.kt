package com.example.data.preferences

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import java.io.IOException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "lexia_prefs")

enum class ThemePreference {
    SYSTEM,
    LIGHT,
    DARK
}

class UserPreferencesStore(private val context: Context) {

    private object Keys {
        val THEME_MODE = stringPreferencesKey("theme_mode")
        val BIOMETRIC_LOCK = booleanPreferencesKey("biometric_lock")
        val DAILY_REMINDER = booleanPreferencesKey("daily_reminder")
    }

    // DataStore lanza IOException si el archivo está corrupto o no se puede leer.
    // Sin este catch la excepción llegaba a la composición y cerraba la app.
    private val prefs: Flow<Preferences> = context.dataStore.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences()) else throw error
        }

    val themePreference: Flow<ThemePreference> = prefs.map { prefs ->
        val raw = prefs[Keys.THEME_MODE] ?: ThemePreference.SYSTEM.name
        enumValues<ThemePreference>().firstOrNull { it.name == raw } ?: ThemePreference.SYSTEM
    }

    val biometricLockLocal: Flow<Boolean> = prefs.map { prefs ->
        prefs[Keys.BIOMETRIC_LOCK] ?: false
    }

    val dailyReminderLocal: Flow<Boolean> = prefs.map { prefs ->
        prefs[Keys.DAILY_REMINDER] ?: true
    }

    suspend fun setThemePreference(pref: ThemePreference) {
        context.dataStore.edit { it[Keys.THEME_MODE] = pref.name }
    }

    suspend fun setBiometricLock(enabled: Boolean) {
        context.dataStore.edit { it[Keys.BIOMETRIC_LOCK] = enabled }
    }

    suspend fun setDailyReminder(enabled: Boolean) {
        context.dataStore.edit { it[Keys.DAILY_REMINDER] = enabled }
    }
}
