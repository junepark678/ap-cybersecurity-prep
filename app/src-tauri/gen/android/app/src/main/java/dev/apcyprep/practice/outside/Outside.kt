package dev.apcyprep.practice.outside

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import dev.apcyprep.practice.MainActivity
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Parts
import dev.apcyprep.practice.shell.PracticePart
import dev.apcyprep.practice.shell.wire
import java.time.LocalDate
import kotlinx.serialization.Serializable

private const val KEPT = "outside"
private const val LAST = "last"

/** What the engine last said of Practice, and on which day (counted from 1970): `practice.today` is of that day. */
@Serializable
data class Told(val practice: PracticePart, val day: Long) {
  /** The skills that are due at `now`, however long ago the engine ran. */
  fun due(now: Long): Int = practice.dates.count { it <= now }

  /** When the next skill becomes due after `now`. */
  fun nextDue(now: Long): Long? = practice.dates.firstOrNull { it > now }

  fun practisedOn(today: LocalDate): Boolean = day == today.toEpochDay() && practice.today.answers > 0

  /** "6 due · Reading and Writing": what stands under the name of the next skill. */
  fun support(context: Context, now: Long): String = listOfNotNull(dueWords(context, now), practice.next?.program?.title).joinToString(" · ")

  fun dueWords(context: Context, now: Long): String? = due(now).takeIf { it > 0 }?.let { context.resources.getQuantityString(R.plurals.due, it, it) }
}

/**
 * What stands outside the app's window: the widget, the launcher shortcuts and the reminder (#711). They show the last
 * `practice` part, kept in the app's own storage, so that none of them needs the engine or a web view.
 */
object Outside {
  /** Keeps what the engine has just said, and draws the widget and the shortcuts again where something changed. */
  fun told(context: Context, parts: Parts) {
    // Nothing is offered before the first run is over, and nothing after everything was reset.
    val told = if (parts.onboarding != null) null else Told(parts.practice ?: return, LocalDate.now().toEpochDay())
    val kept = context.getSharedPreferences(KEPT, Context.MODE_PRIVATE)
    val text = told?.let { wire.encodeToString(Told.serializer(), it) }
    if (kept.getString(LAST, null) == text) return
    kept.edit().putString(LAST, text).apply()
    NextUpWidget.show(context)
    Shortcuts.show(context, told)
  }

  /** Null while the learner has not begun. */
  fun last(context: Context): Told? = context.getSharedPreferences(KEPT, Context.MODE_PRIVATE).getString(LAST, null)
    ?.let { runCatching { wire.decodeFromString(Told.serializer(), it) }.getOrNull() }
}

/** Where a tap outside the window leads. */
sealed interface Entry {
  /** What comes next, as Start on Practice. */
  data object Start : Entry
  data class Program(val id: String) : Entry
  data object Skills : Entry

  fun intent(context: Context): Intent = Intent(context, MainActivity::class.java).apply {
    action = when (this@Entry) { Start -> START; is Program -> PROGRAM; Skills -> SKILLS }
    if (this@Entry is Program) putExtra(ID, id)
  }

  fun pending(context: Context): PendingIntent = opening(context, intent(context))

  companion object {
    private const val START = "dev.apcyprep.practice.START"
    private const val PROGRAM = "dev.apcyprep.practice.PROGRAM"
    private const val SKILLS = "dev.apcyprep.practice.SKILLS"
    private const val ID = "program"

    /** Null for an intent that only opens the app, also when it is opened again from the recent apps. */
    fun of(intent: Intent): Entry? = when {
      intent.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY != 0 -> null
      intent.action == START -> Start
      intent.action == PROGRAM -> intent.getStringExtra(ID)?.let(::Program)
      intent.action == SKILLS -> Skills
      else -> null
    }

    /** Opens the app as its icon does. */
    fun app(context: Context): PendingIntent =
      opening(context, Intent(context, MainActivity::class.java).setAction(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER))

    private fun opening(context: Context, intent: Intent): PendingIntent =
      PendingIntent.getActivity(context, 0, intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
  }
}
