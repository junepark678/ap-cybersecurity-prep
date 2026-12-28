package dev.apcyprep.practice.question

import androidx.activity.compose.BackHandler
import androidx.activity.compose.PredictiveBackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.QuestionPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.skill.FocusClock
import dev.apcyprep.practice.ui.DocumentPage
import dev.apcyprep.practice.ui.Icons
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.dropWhile
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch

/**
 * The question: the skill's name in the bar, and the document under it, which holds the question, its answers with
 * Check inside the chosen one, the verdict, the explanation and Next. What is not an answer is in the menu. A flag is
 * confirmed by a snackbar that takes it back. Reads `parts.question`. The document is src/shell/phone/Question.tsx.
 * A set that ends here gives way to `SummaryPage`.
 */
@Composable
fun QuestionPage(shell: Shell) {
  // A shortcut can change the set even on this very page. Its name and menu wait for its document too.
  val waiting = shell.nav.top == Place.Question && shell.nav.awaited == null && shell.nav.documentOwner(shell.parts.document?.serial) != Place.Question
  val part = if (waiting) null else shell.parts.question
  var title by remember { mutableStateOf("") }
  if (waiting) title = "" else if (part != null) title = part.skill.title
  // Back from an answer that is not saved asks first: the arrow, the button and the gesture alike.
  val unsaved = part?.unsaved == true
  var asking by remember { mutableStateOf(false) }
  BackHandler(enabled = unsaved) { asking = true }
  // What lies over the question in the document goes first, one at a time: the calculator, the whole question read
  // from the paper, the paper. It follows the gesture as a page does, and the arrow in the bar does the same.
  val layers = part?.layers ?: 0
  PredictiveBackHandler(enabled = layers > 0) { progress ->
    try {
      progress.collect { shell.send(Intent.Back("pull", it.progress.coerceIn(0f, 1f))) }
      shell.send(Intent.Back("done", 1f))
    } catch (stopped: CancellationException) {
      shell.send(Intent.Back("stop", 0f))
      throw stopped
    }
  }
  // The reason of a flag that was just set, while the snackbar says so and offers to take it back.
  var confirming by remember { mutableStateOf<String?>(null) }
  val flagged = stringResource(R.string.flagged)
  val undo = stringResource(R.string.undo)
  LaunchedEffect(confirming) {
    val reason = confirming ?: return@LaunchedEffect
    try {
      coroutineScope {
        val shown = async { shell.snackbars.showSnackbar(flagged, undo, duration = SnackbarDuration.Short) }
        // It goes with its question: Undo would be about another one.
        val gone = launch {
          snapshotFlow { shell.parts.question?.flagged == true }.dropWhile { !it }.first { !it }
          shown.cancel()
        }
        val result = try { shown.await() } catch (_: CancellationException) { null }
        gone.cancel()
        if (result == SnackbarResult.ActionPerformed) shell.send(Intent.Flag(reason, false))
      }
    } finally {
      if (confirming == reason) confirming = null
    }
  }
  val count = part?.count
  // The time of a focus session (#708) or of a set of so many minutes, while the learner wants to see it.
  val clock = part?.clock
  val note: (@Composable RowScope.(Boolean) -> Unit)? = if (count == null && clock?.shown != true) null else { under ->
    if (count != null) Text(
      stringResource(R.string.count, count.n, count.of), if (under) Modifier.padding(vertical = 4.dp) else Modifier.padding(horizontal = 8.dp),
      style = MaterialTheme.typography.labelLarge.copy(fontFeatureSettings = "tnum"),
    )
    // Under the name, its words begin where the name does.
    if (clock?.shown == true) FocusClock(shell, clock, if (under) Modifier.offset(x = (-12).dp) else Modifier)
  }
  DocumentPage(shell, title, onBack = { if (layers > 0) shell.send(Intent.Back("done", 1f)) else if (unsaved) asking = true else shell.nav.back() }, note = note, actions = {
    // Put away, the clock is an icon that brings it back.
    if (clock?.shown == false) FocusClock(shell, clock)
    if (part != null) Menu(shell, part) { confirming = it }
  })
  if (asking) AlertDialog(
    onDismissRequest = { asking = false },
    title = { Text(stringResource(R.string.leave_unsaved)) },
    text = { Text(stringResource(R.string.unsaved)) },
    confirmButton = { TextButton(onClick = { asking = false }) { Text(stringResource(R.string.stay)) } },
    dismissButton = {
      TextButton(onClick = {
        asking = false
        shell.nav.back()
      }) { Text(stringResource(R.string.leave)) }
    },
  )
}

@Composable
private fun Menu(shell: Shell, part: QuestionPart, onFlagged: (reason: String) -> Unit) {
  var open by remember { mutableStateOf(false) }
  var flagging by remember { mutableStateOf(false) }
  fun close() {
    open = false
    flagging = false
  }
  Box {
    IconButton(onClick = { open = true }) { Icon(Icons.More, stringResource(R.string.more)) }
    DropdownMenu(expanded = open, onDismissRequest = ::close) {
      if (flagging) {
        for ((reason, words) in listOf("wrong" to R.string.flag_wrong, "unclear" to R.string.flag_unclear, "hide" to R.string.flag_hide)) {
          DropdownMenuItem(text = { Text(stringResource(words)) }, onClick = {
            shell.send(Intent.Flag(reason, true))
            onFlagged(reason)
            close()
          })
        }
      } else {
        DropdownMenuItem(text = { Text(stringResource(R.string.dont_know)) }, enabled = part.canPass, onClick = {
          shell.send(Intent.Pass)
          close()
        })
        if (part.flagged) DropdownMenuItem(text = { Text(stringResource(R.string.unflag)) }, onClick = {
          shell.send(Intent.Flag("hide", false))
          close()
        }) else DropdownMenuItem(text = { Text(stringResource(R.string.flag)) }, enabled = part.canFlag, onClick = { flagging = true })
        DropdownMenuItem(text = { Text(stringResource(R.string.read_about)) }, enabled = part.sheet, onClick = {
          close()
          shell.nav.go(Place.Sheet(part.skill.id, part.trap))
        })
        // Only where there are choices to strike out (#714).
        part.strikeout?.let { on ->
          StrikeoutItem(on) {
            shell.send(Intent.Strikeout(it))
            close()
          }
        }
      }
    }
  }
}
