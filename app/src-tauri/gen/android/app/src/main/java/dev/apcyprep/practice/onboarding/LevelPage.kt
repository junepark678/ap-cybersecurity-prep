package dev.apcyprep.practice.onboarding

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.ListRow
import dev.apcyprep.practice.ui.LocalVerdicts
import dev.apcyprep.practice.ui.SectionTitle
import dev.apcyprep.practice.ui.SubPage

/** What the set that finds the level found: each unit that was asked, with its answers. Reads `parts.level`. */
@Composable
fun LevelPage(shell: Shell) {
  SubPage(shell, stringResource(R.string.level)) { padding ->
    val part = shell.parts.level ?: return@SubPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(start = 16.dp, end = 16.dp, bottom = 24.dp)) {
      for (program in part.programs) {
        SectionTitle(program.title)
        for (unit in program.units) ListRow(unit.title, trailing = { Answers(unit.answers) })
      }
      Button(modifier = Modifier.align(Alignment.End).padding(top = 20.dp), onClick = {
        shell.send(Intent.Start)
        shell.nav.replace(Place.Question)
      }) { Text(stringResource(R.string.start)) }
    }
  }
}

/** A tick or a cross for each answer, in the order given. */
@Composable
private fun Answers(answers: List<Boolean>) {
  val said = stringResource(R.string.level_right, answers.count { it }, answers.size)
  Row(Modifier.clearAndSetSemantics { contentDescription = said }, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
    for (right in answers) Icon(
      if (right) Icons.Check else Icons.Close, null, Modifier.size(20.dp),
      tint = if (right) LocalVerdicts.current.right else MaterialTheme.colorScheme.error,
    )
  }
}
