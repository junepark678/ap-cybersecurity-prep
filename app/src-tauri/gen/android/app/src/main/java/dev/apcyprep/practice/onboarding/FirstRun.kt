package dev.apcyprep.practice.onboarding

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit
import java.time.LocalDate

/**
 * Where the learner is in the first run and what they have chosen in it, on this device alone, until the engine writes it
 * down at the end. Kept at every change, so that it is there again however the app was closed.
 */
class FirstRun(context: Context) {
  private val kept = context.getSharedPreferences("first-run", Context.MODE_PRIVATE)

  private var stepNow by mutableIntStateOf(kept.getInt("step", 0))
  var step: Int
    get() = stepNow
    set(value) {
      stepNow = value
      kept.edit { putInt("step", value) }
    }

  /** The programs chosen, by id. */
  var chosen by mutableStateOf(kept.getStringSet("chosen", null).orEmpty().toSet())
    private set

  /** The exam dates, by program. One may be of a program that is no longer chosen: it is there again if that is. */
  var exams by mutableStateOf(
    kept.all.mapNotNull { (key, value) -> if (key.startsWith(EXAM)) key.removePrefix(EXAM) to LocalDate.parse(value as String) else null }
      // A day that has passed meanwhile is no exam to come.
      .filter { (_, date) -> !date.isBefore(LocalDate.now()) }.toMap(),
  )
    private set

  fun choose(program: String, on: Boolean) {
    chosen = if (on) chosen + program else chosen - program
    kept.edit { putStringSet("chosen", chosen) }
  }

  fun date(program: String, date: LocalDate?) {
    exams = if (date == null) exams - program else exams + (program to date)
    kept.edit { if (date == null) remove(EXAM + program) else putString(EXAM + program, date.toString()) }
  }

  private companion object {
    const val EXAM = "exam "
  }
}
