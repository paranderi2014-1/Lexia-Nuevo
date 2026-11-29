package com.example.ui.theme

import android.app.Activity
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.unit.dp
import androidx.core.view.WindowCompat

private val LightColorScheme = lightColorScheme(
    primary = InkNavy,
    onPrimary = Color.White,
    primaryContainer = SoftMintSurface,
    onPrimaryContainer = InkNavy,
    secondary = EmeraldAccent,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFD6F0EC),
    onSecondaryContainer = Color(0xFF08423D),
    tertiary = AmberGold,
    onTertiary = Color.White,
    tertiaryContainer = AmberSoftBg,
    onTertiaryContainer = Color(0xFF5C3404),
    background = PaperCream,
    onBackground = InkNavy,
    surface = SurfaceWhite,
    onSurface = InkNavy,
    surfaceVariant = SoftMintSurface,
    onSurfaceVariant = SlateMuted,
    outline = ParchmentLine,
    outlineVariant = Color(0xFFE7E2D8),
    error = ErrorCrimson,
    onError = Color.White
)

private val DarkColorScheme = darkColorScheme(
    primary = TealBright,
    onPrimary = DarkBackground,
    primaryContainer = DarkTealContainer,
    onPrimaryContainer = Color(0xFFB8F5EC),
    secondary = Color(0xFF38BDF8),
    onSecondary = DarkBackground,
    secondaryContainer = InkNavy,
    onSecondaryContainer = Color(0xFFD9EEFA),
    tertiary = Color(0xFFFBBF24),
    onTertiary = DarkBackground,
    tertiaryContainer = Color(0xFF422F0B),
    onTertiaryContainer = Color(0xFFFDE68A),
    background = DarkBackground,
    onBackground = DarkOnSurface,
    surface = DarkSurface,
    onSurface = DarkOnSurface,
    surfaceVariant = DarkSurfaceElevated,
    onSurfaceVariant = DarkOnSurfaceMuted,
    outline = DarkOutline,
    outlineVariant = Color(0xFF1A3347),
    error = Color(0xFFF87171),
    onError = DarkBackground
)

val LexIaShapes = Shapes(
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(14.dp),
    large = RoundedCornerShape(18.dp),
    extraLarge = RoundedCornerShape(24.dp)
)

@Composable
fun LexIaTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as? Activity)?.window
            if (window != null) {
                WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = !darkTheme
            }
        }
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = LexIaTypography,
        shapes = LexIaShapes,
        content = content
    )
}
