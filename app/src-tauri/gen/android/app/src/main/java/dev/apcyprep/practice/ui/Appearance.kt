package dev.apcyprep.practice.ui

import android.app.UiModeManager
import android.content.Context
import android.os.Build
import androidx.appcompat.app.AppCompatDelegate
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

private const val KEPT = "appearance"
private const val MODE = "mode"
private const val WALLPAPER = "wallpaper"

/**
 * The look that Settings chooses (#710): light and dark with the system, or one of them always, and whether the
 * colours are the wallpaper's. It is kept on this device and is nobody's progress, so the engine never hears of it:
 * the document follows through the colours of the `look` intent.
 */
object Appearance {
  enum class Mode { SYSTEM, LIGHT, DARK }

  var mode by mutableStateOf(Mode.SYSTEM)
    private set

  /** The wallpaper's colours, where the system has them to give: from Android 12 on. */
  var wallpaper by mutableStateOf(true)
    private set

  val hasWallpaperColours: Boolean get() = Build.VERSION.SDK_INT >= 31

  /** Whether the app is dark, where the system is as `systemDark` says. */
  fun dark(systemDark: Boolean): Boolean = when (mode) {
    Mode.SYSTEM -> systemDark
    Mode.LIGHT -> false
    Mode.DARK -> true
  }

  /** Reads what was chosen. Before the window is made, so that it has the right colour from the start. */
  fun restore(context: Context) {
    val kept = context.getSharedPreferences(KEPT, Context.MODE_PRIVATE)
    mode = Mode.entries.getOrElse(kept.getInt(MODE, 0)) { Mode.SYSTEM }
    wallpaper = kept.getBoolean(WALLPAPER, true)
    AppCompatDelegate.setDefaultNightMode(night(mode))
  }

  fun choose(context: Context, chosen: Mode) {
    if (chosen == mode) return
    mode = chosen
    context.getSharedPreferences(KEPT, Context.MODE_PRIVATE).edit().putInt(MODE, chosen.ordinal).apply()
    AppCompatDelegate.setDefaultNightMode(night(chosen))
    // The system keeps it too, and shows the window in it before the app has started.
    if (Build.VERSION.SDK_INT >= 31) {
      context.getSystemService(UiModeManager::class.java)?.setApplicationNightMode(
        when (chosen) {
          Mode.SYSTEM -> UiModeManager.MODE_NIGHT_AUTO
          Mode.LIGHT -> UiModeManager.MODE_NIGHT_NO
          Mode.DARK -> UiModeManager.MODE_NIGHT_YES
        },
      )
    }
  }

  fun useWallpaper(context: Context, on: Boolean) {
    wallpaper = on
    context.getSharedPreferences(KEPT, Context.MODE_PRIVATE).edit().putBoolean(WALLPAPER, on).apply()
  }

  private fun night(mode: Mode): Int = when (mode) {
    Mode.SYSTEM -> AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM
    Mode.LIGHT -> AppCompatDelegate.MODE_NIGHT_NO
    Mode.DARK -> AppCompatDelegate.MODE_NIGHT_YES
  }
}
