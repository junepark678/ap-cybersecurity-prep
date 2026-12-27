package dev.apcyprep.practice.shell

import android.content.Context
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters
import kotlinx.serialization.Serializable

private const val FILE = "outside"
private const val KEY = "last"

/**
 * What the engine last said of Practice, and on which day (counted from 1970): `practice.today` and its week are of
 * that day. It is kept in the app's own storage, in one place for everything that shows Practice with no engine
 * running: the first frame of the app (#706), and the widget, the shortcuts and the reminder (#711), which read it in
 * `outside/Outside.kt`.
 */
@Serializable
data class Last(val practice: PracticePart, val day: Long) {
  /** The part as Practice shows it on `today`, before the engine has spoken: the answers of another day are not today's. */
  fun on(today: LocalDate): PracticePart {
    val then = LocalDate.ofEpochDay(day)
    if (then == today) return practice
    val monday = today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
    val thisWeek = !then.isBefore(monday) && then.isBefore(today)
    return practice.copy(
      today = PracticePart.Today(0, 0), weekday = today.dayOfWeek.value - 1,
      week = if (thisWeek) practice.week else List(practice.week.size) { false },
    )
  }

  companion object {
    /**
     * Keeps what the engine has just said. Nothing is kept before the first run is over, and nothing after a reset.
     * True where that changed what is kept.
     */
    fun keep(context: Context, parts: Parts): Boolean {
      val last = if (parts.onboarding != null) null else Last(parts.practice ?: return false, LocalDate.now().toEpochDay())
      val file = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
      val text = last?.let { wire.encodeToString(serializer(), it) }
      if (file.getString(KEY, null) == text) return false
      file.edit().putString(KEY, text).apply()
      return true
    }

    /** Null while the learner has not begun, and where another version kept what this one cannot read. */
    fun read(context: Context): Last? = context.getSharedPreferences(FILE, Context.MODE_PRIVATE).getString(KEY, null)
      ?.let { runCatching { wire.decodeFromString(serializer(), it) }.getOrNull() }
  }
}
