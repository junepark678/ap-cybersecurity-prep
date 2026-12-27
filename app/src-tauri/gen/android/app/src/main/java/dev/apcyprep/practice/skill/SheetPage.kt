package dev.apcyprep.practice.skill

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.DocumentPage

/**
 * The sheet of a skill, as a page of its own (#708): its title in the bar, and the document under it, which is the
 * whole sheet with its steps, its further examples, its traps and its quick checks (src/shell/phone/Sheet.tsx). It is
 * reached from the skill's page, and from the question's menu, where it opens at the trap of a wrong answer.
 */
@Composable
fun SheetPage(shell: Shell, place: Place.Sheet) {
  val document = shell.parts.document
  // The title stays while the page comes and goes, when the document is another page's.
  var title by remember { mutableStateOf("") }
  if (document?.skill == place.id && document.title != null) title = document.title
  DocumentPage(shell, title)
}
