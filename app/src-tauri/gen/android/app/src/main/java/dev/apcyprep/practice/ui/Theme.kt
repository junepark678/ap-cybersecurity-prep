package dev.apcyprep.practice.ui

import android.content.Context
import android.os.Build
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialExpressiveTheme
import androidx.compose.material3.MotionScheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.toArgb
import androidx.core.graphics.ColorUtils
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin

/** The colours of a right answer, which Material has none for. Wrong is the scheme's error. Never without a tick or a cross. */
data class Verdicts(val right: Color, val rightContainer: Color, val onRightContainer: Color)

/** Everything the phone's look is made of: Material's scheme and ours beside it. */
data class Look(val dark: Boolean, val scheme: ColorScheme, val verdicts: Verdicts)

val LocalVerdicts = staticCompositionLocalOf { Verdicts(Color.Unspecified, Color.Unspecified, Color.Unspecified) }

/** The scheme where the system has none to give, before Android 12: Material's green. */
private val FixedLight = lightColorScheme(
  primary = Color(0xFF4C662B), onPrimary = Color(0xFFFFFFFF), primaryContainer = Color(0xFFCDEDA3), onPrimaryContainer = Color(0xFF354E16),
  secondary = Color(0xFF586249), onSecondary = Color(0xFFFFFFFF), secondaryContainer = Color(0xFFDCE7C8), onSecondaryContainer = Color(0xFF404A33),
  tertiary = Color(0xFF386663), onTertiary = Color(0xFFFFFFFF), tertiaryContainer = Color(0xFFBCECE7), onTertiaryContainer = Color(0xFF1F4E4B),
  error = Color(0xFFBA1A1A), onError = Color(0xFFFFFFFF), errorContainer = Color(0xFFFFDAD6), onErrorContainer = Color(0xFF93000A),
  background = Color(0xFFF9FAEF), onBackground = Color(0xFF1A1C16), surface = Color(0xFFF9FAEF), onSurface = Color(0xFF1A1C16),
  surfaceVariant = Color(0xFFE1E4D5), onSurfaceVariant = Color(0xFF44483D), outline = Color(0xFF75796C), outlineVariant = Color(0xFFC5C8BA),
  inverseSurface = Color(0xFF2F312A), inverseOnSurface = Color(0xFFF1F2E6), inversePrimary = Color(0xFFB1D18A),
  surfaceDim = Color(0xFFDADBD0), surfaceBright = Color(0xFFF9FAEF), surfaceContainerLowest = Color(0xFFFFFFFF), surfaceContainerLow = Color(0xFFF3F4E9),
  surfaceContainer = Color(0xFFEEEFE3), surfaceContainerHigh = Color(0xFFE8E9DE), surfaceContainerHighest = Color(0xFFE2E3D8),
)
private val FixedDark = darkColorScheme(
  primary = Color(0xFFB1D18A), onPrimary = Color(0xFF1F3701), primaryContainer = Color(0xFF354E16), onPrimaryContainer = Color(0xFFCDEDA3),
  secondary = Color(0xFFBFCBAD), onSecondary = Color(0xFF2A331E), secondaryContainer = Color(0xFF404A33), onSecondaryContainer = Color(0xFFDCE7C8),
  tertiary = Color(0xFFA0D0CB), onTertiary = Color(0xFF003735), tertiaryContainer = Color(0xFF1F4E4B), onTertiaryContainer = Color(0xFFBCECE7),
  error = Color(0xFFFFB4AB), onError = Color(0xFF690005), errorContainer = Color(0xFF93000A), onErrorContainer = Color(0xFFFFDAD6),
  background = Color(0xFF12140E), onBackground = Color(0xFFE2E3D8), surface = Color(0xFF12140E), onSurface = Color(0xFFE2E3D8),
  surfaceVariant = Color(0xFF44483D), onSurfaceVariant = Color(0xFFC5C8BA), outline = Color(0xFF8F9285), outlineVariant = Color(0xFF44483D),
  inverseSurface = Color(0xFFE2E3D8), inverseOnSurface = Color(0xFF2F312A), inversePrimary = Color(0xFF4C662B),
  surfaceDim = Color(0xFF12140E), surfaceBright = Color(0xFF383A32), surfaceContainerLowest = Color(0xFF0C0F09), surfaceContainerLow = Color(0xFF1A1C16),
  surfaceContainer = Color(0xFF1E201A), surfaceContainerHigh = Color(0xFF282B24), surfaceContainerHighest = Color(0xFF33362E),
)

/** A colour with its hue turned towards `to` by half of what lies between them, and by 15 degrees at most, as Material tunes a fixed colour to a scheme. */
private fun tuned(colour: Int, to: Color): Color {
  val lab = DoubleArray(3)
  val goal = DoubleArray(3)
  ColorUtils.colorToLAB(colour, lab)
  ColorUtils.colorToLAB(to.toArgb(), goal)
  val hue = atan2(lab[2], lab[1])
  var turn = atan2(goal[2], goal[1]) - hue
  if (turn > Math.PI) turn -= 2 * Math.PI
  if (turn < -Math.PI) turn += 2 * Math.PI
  val by = (turn / 2).coerceIn(-Math.PI / 12, Math.PI / 12)
  val chroma = hypot(lab[1], lab[2])
  return Color(ColorUtils.LABToColor(lab[0], chroma * cos(hue + by), chroma * sin(hue + by)))
}

/** The phone's look: its own colours from Android 12 on, ours below. Not composable, so that the window has it before anything is drawn. */
fun lookOf(context: Context, dark: Boolean): Look {
  val scheme = when {
    // Ours too where Settings turned the wallpaper's colours off.
    Build.VERSION.SDK_INT >= 31 && Appearance.wallpaper -> if (dark) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
    dark -> FixedDark
    else -> FixedLight
  }
  val verdicts = if (dark) Verdicts(tuned(0xFF8FD6A8.toInt(), scheme.primary), tuned(0xFF1C4A31.toInt(), scheme.primary), tuned(0xFFBFEFCF.toInt(), scheme.primary))
  else Verdicts(tuned(0xFF1B6B41.toInt(), scheme.primary), tuned(0xFFC2EFCF.toInt(), scheme.primary), tuned(0xFF0B5130.toInt(), scheme.primary))
  return Look(dark, scheme, verdicts)
}

private fun Color.hex(): String = String.format("#%06x", toArgb() and 0xFFFFFF)

/** The colours by role, as the document takes them: `--md-<role>` in its stylesheet. */
fun Look.colors(): Map<String, String> = with(scheme) {
  linkedMapOf(
    "primary" to primary, "on-primary" to onPrimary, "primary-container" to primaryContainer, "on-primary-container" to onPrimaryContainer,
    "secondary-container" to secondaryContainer, "on-secondary-container" to onSecondaryContainer, "tertiary" to tertiary,
    "error" to error, "on-error" to onError, "error-container" to errorContainer, "on-error-container" to onErrorContainer,
    "surface" to surface, "on-surface" to onSurface, "on-surface-variant" to onSurfaceVariant, "outline" to outline, "outline-variant" to outlineVariant,
    "surface-container-low" to surfaceContainerLow, "surface-container" to surfaceContainer, "surface-container-high" to surfaceContainerHigh,
    "surface-container-highest" to surfaceContainerHighest, "inverse-surface" to inverseSurface, "inverse-on-surface" to inverseOnSurface,
    "right" to verdicts.right, "right-container" to verdicts.rightContainer, "on-right-container" to verdicts.onRightContainer,
  ).mapValues { it.value.hex() }
}

/** Material 3 with the expressive shapes and motion, in the phone's colours. Type is Material's own, in the system's font and size. */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
fun TrainerTheme(look: Look, content: @Composable () -> Unit) {
  MaterialExpressiveTheme(colorScheme = look.scheme, motionScheme = MotionScheme.expressive()) {
    CompositionLocalProvider(LocalVerdicts provides look.verdicts, content = content)
  }
}
