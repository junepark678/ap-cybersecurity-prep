package dev.apcyprep.practice.question

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.QuestionPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.DocumentPage
import dev.apcyprep.practice.ui.Icons

/**
 * The question: the skill's name in the bar, and the document under it, which holds the question, its answers with
 * Check inside the chosen one, the verdict, the explanation and Next. What is not an answer is in the menu. Reads
 * `parts.question`. The document is src/shell/phone/Question.tsx.
 */
@Composable
fun QuestionPage(shell: Shell) {
  val part = shell.parts.question
  // The name stays while one question gives way to the next, or to the page before.
  var title by remember { mutableStateOf("") }
  if (part != null) title = part.skill.title
  DocumentPage(shell, title, actions = {
    part?.count?.let { Text(stringResource(R.string.count, it.n, it.of), Modifier.padding(start = 8.dp), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant) }
    if (part != null) Menu(shell, part)
  })
}

@Composable
private fun Menu(shell: Shell, part: QuestionPart) {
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
          shell.nav.go(Place.Skill(part.skill.id))
        })
      }
    }
  }
}
