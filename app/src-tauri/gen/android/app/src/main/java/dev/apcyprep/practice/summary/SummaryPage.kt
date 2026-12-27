package dev.apcyprep.practice.summary

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.SummaryPart
import dev.apcyprep.practice.ui.ListRow
import dev.apcyprep.practice.ui.StrengthMark
import dev.apcyprep.practice.ui.SubPage
import kotlinx.coroutines.delay

private val EDGE = 16.dp

/** The page has come before the marks turn: its move takes this long (`Nav.kt`), and a moment more. */
private const val TURN_MS = 500L

/**
 * What the set that has just ended came to (#706): how many were right, and the skills that were asked, each with its
 * strength and how many of its answers were right. A tap on a skill opens it, and Back comes back here. It takes the
 * place of the question, as `onboarding/LevelPage.kt` does at the end of a placement, and is laid out as that page is.
 * Reads `parts.summary`.
 */
@Composable
fun SummaryPage(shell: Shell) {
  // What it came to stays on the page while Again begins the next set, which takes the part away.
  var part by remember { mutableStateOf(shell.parts.summary) }
  shell.parts.summary?.let { part = it }
  // The system closed the app here and has opened it again: that set is long over.
  LaunchedEffect(shell.parts.heard, part == null) { if (shell.parts.heard && part == null) shell.nav.back() }
  SubPage(shell, stringResource(R.string.summary)) { padding ->
    val told = part ?: return@SubPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(bottom = 24.dp)) {
      val said = stringResource(R.string.summary_right, told.right, told.answers)
      Column(Modifier.padding(start = EDGE, end = EDGE, top = 8.dp, bottom = 12.dp).clearAndSetSemantics {
        contentDescription = said
        heading()
      }) {
        Text(stringResource(R.string.summary_count, told.right, told.answers), style = MaterialTheme.typography.displayMedium)
        Text(stringResource(R.string.right), style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
      }
      // As wide as the window, so that the touch shows from edge to edge. The one skill of a set has the count of the
      // set, which stands above it: it is said once.
      val alone = told.skills.size == 1
      for (skill in told.skills) {
        val right = stringResource(R.string.summary_right, skill.right, skill.answers)
        ListRow(skill.title, edge = EDGE, onClick = { shell.nav.go(Place.Skill(skill.id)) }, leading = { Turned(skill) }, trailing = if (alone) null else ({
          Text(
            stringResource(R.string.summary_count, skill.right, skill.answers), Modifier.clearAndSetSemantics { contentDescription = right },
            style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
          )
        }))
      }
      Row(Modifier.align(Alignment.End).padding(top = 20.dp, end = EDGE), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        TextButton(onClick = {
          shell.send(Intent.Start)
          shell.nav.replace(Place.Question)
        }) { Text(stringResource(R.string.again)) }
        Button(onClick = { shell.nav.back() }) { Text(stringResource(R.string.done)) }
      }
    }
  }
}

/** The mark of a skill, which turns from the strength it had before the set into the one it has now. */
@Composable
private fun Turned(skill: SummaryPart.Skill) {
  var band by remember(skill.id) { mutableStateOf(skill.before) }
  LaunchedEffect(skill.id, skill.band) {
    delay(TURN_MS)
    band = skill.band
  }
  StrengthMark(band)
}
