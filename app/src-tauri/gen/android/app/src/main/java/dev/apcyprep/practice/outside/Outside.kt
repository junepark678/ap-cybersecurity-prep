package dev.apcyprep.practice.outside

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import dev.apcyprep.practice.MainActivity
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Last
import dev.apcyprep.practice.shell.Parts
import java.time.LocalDate

/** The skills that are due at `now`, however long ago the engine ran. */
fun Last.due(now: Long): Int = practice.dates.count { it <= now }

/** When the next skill becomes due after `now`. */
fun Last.nextDue(now: Long): Long? = practice.dates.firstOrNull { it > now }

fun Last.practisedOn(today: LocalDate): Boolean = day == today.toEpochDay() && practice.today.answers > 0

/**
 * What stands under the name of the next skill: "6 due", which counts the skills of every program and so stands
 * without the name of one. With nothing due, the program of that skill. `words` says a number of skills that are due.
 */
fun Last.support(now: Long, words: (Int) -> String): String? = due(now).takeIf { it > 0 }?.let(words) ?: practice.next?.program?.title

fun Last.support(context: Context, now: Long): String? = support(now) { context.resources.getQuantityString(R.plurals.due, it, it) }

/**
 * What stands outside the app's window: the widget, the launcher shortcuts and the reminder (#711). They show the last
 * `practice` part, which `Last` keeps in the app's own storage, so that none of them needs the engine or a web view.
 */
object Outside {
  /** Keeps what the engine has just said, and draws the widget and the shortcuts again where something changed. */
  fun told(context: Context, parts: Parts) {
    if (!Last.keep(context, parts)) return
    NextUpWidget.show(context)
    Shortcuts.show(context, Last.read(context))
  }
}

/** Where a tap outside the window leads. */
sealed interface Entry {
  /** What comes next, as Start on Practice. */
  data object Start : Entry
  data class Program(val id: String) : Entry
  data object Skills : Entry

  fun intent(context: Context): Intent = Intent(context, MainActivity::class.java).apply {
    action = when (this@Entry) { Start -> START; is Program -> PROGRAM; Skills -> SKILLS }
    // Android can replay a picture of the last page on a repeated intent with no extras
    // (ActivityRecord.allowTaskSnapshot). These taps name a destination even on a second Start.
    // Keep reading the action, so older shortcuts and widgets still work.
    when (this@Entry) {
      Start -> putExtra("page", "question")
      Skills -> putExtra("page", "skills")
      is Program -> putExtra(ID, id)
    }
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
