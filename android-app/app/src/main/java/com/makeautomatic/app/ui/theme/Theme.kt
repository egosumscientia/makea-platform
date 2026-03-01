package com.makeautomatic.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Coral = Color(0xFFFF6F61)
private val Slate = Color(0xFF2D333B)
private val Fog = Color(0xFFF5F6F8)

private val LightColors = lightColorScheme(
    primary = Coral,
    onPrimary = Color.White,
    secondary = Slate,
    background = Fog,
    surface = Color.White,
    onSurface = Slate,
)

private val DarkColors = darkColorScheme(
    primary = Coral,
    secondary = Color(0xFFB0B8C1),
    surface = Color(0xFF1E2329),
)

@Composable
fun MakeAutomaticTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        content = content,
    )
}
