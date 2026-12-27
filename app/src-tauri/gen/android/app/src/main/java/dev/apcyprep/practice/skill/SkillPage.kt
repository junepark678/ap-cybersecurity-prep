package dev.apcyprep.practice.skill

import android.text.format.DateUtils
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconToggleButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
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
import dev.apcyprep.practice.shell.SkillPart
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.LocalVerdicts
import dev.apcyprep.practice.ui.StrengthMark
import dev.apcyprep.practice.ui.SubPage
import dev.apcyprep.practice.ui.words

/**
 * One skill (#708): its whole name, its strength as a shape, the latest answers as ticks and crosses, when it is due,
 * and what can be done with it: practise it, begin a focus session of a length, read its sheet. The star is in the bar.
 * Reads `parts.skill`, which the engine sends for the skill of this place.
 */
@Composable
fun SkillPage(shell: Shell, place: Place.Skill) {
  val part = shell.parts.skill?.takeIf { it.id == place.id }
  SubPage(shell, "", actions = { if (part != null) Star(shell, part) }) { padding ->
    if (part == null) return@SubPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(start = 16.dp, end = 16.dp, bottom = 24.dp)) {
      Text(part.title, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleLarge)
      Text(
        "${part.unit} · ${part.program.title}", Modifier.padding(top = 4.dp),
        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
      )
      Strength(part)
      if (part.last.isNotEmpty()) Last(part.last)
      Actions(shell, part)
    }
  }
}

/** The star, which stands at once and is the engine's again with its next word. */
@Composable
private fun Star(shell: Shell, part: SkillPart) {
  var on by remember(part.star) { mutableStateOf(part.star) }
  IconToggleButton(checked = on, onCheckedChange = {
    on = it
    shell.send(Intent.Star(part.id, it))
  }) { Icon(if (on) Icons.Star else Icons.StarOutline, stringResource(R.string.star)) }
}

/** How strong it is, how many answers that rests on, and when it is due. */
@Composable
private fun Strength(part: SkillPart) {
  val context = LocalContext.current
  val band = part.band.words()
  val about = listOfNotNull(
    if (part.answers > 0) stringResource(R.string.right_of, part.right, part.answers) else null,
    if (part.due) stringResource(R.string.due_now)
    else part.dueAt?.let { stringResource(R.string.due_on, DateUtils.formatDateTime(context, it, DateUtils.FORMAT_SHOW_DATE or DateUtils.FORMAT_ABBREV_MONTH or DateUtils.FORMAT_NO_YEAR)) },
  ).joinToString(" · ")
  Row(
    Modifier.padding(top = 24.dp).clearAndSetSemantics { contentDescription = listOf(band, about).filter { it.isNotEmpty() }.joinToString(", ") },
    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp),
  ) {
    StrengthMark(part.band, size = 40.dp)
    Column {
      Text(band, style = MaterialTheme.typography.titleMedium)
      if (about.isNotEmpty()) Text(about, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
  }
}

/** The latest answers, oldest first: a tick or a cross each, in the colours of right and wrong. */
@Composable
private fun Last(answers: List<Boolean>) {
  val colours = MaterialTheme.colorScheme
  val right = LocalVerdicts.current.right
  val said = stringResource(R.string.last_answers, answers.size, answers.count { it })
  Row(Modifier.padding(top = 20.dp).clearAndSetSemantics { contentDescription = said }, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
    for (ok in answers) Box(Modifier.size(24.dp).background(if (ok) right else colours.error, CircleShape), contentAlignment = Alignment.Center) {
      Icon(if (ok) Icons.Check else Icons.Close, null, Modifier.size(14.dp), tint = colours.surface)
    }
  }
}

/** What can be done with the skill. What it has nothing for is not offered. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Actions(shell: Shell, part: SkillPart) {
  FlowRow(Modifier.padding(top = 28.dp), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
    if (part.askable) Button(onClick = {
      shell.send(Intent.Drill(part.id))
      shell.nav.go(Place.Question)
    }) { Text(stringResource(R.string.practise)) }
    // A session that was left open is gone on with. Its clock says which of the buttons that is.
    if (part.open) FilledTonalButton(onClick = {
      shell.send(Intent.Focus(part.id, null))
      shell.nav.go(Place.Question)
    }, contentPadding = ButtonDefaults.ButtonWithIconContentPadding) {
      Icon(Icons.Clock, null, Modifier.size(ButtonDefaults.IconSize))
      Spacer(Modifier.width(ButtonDefaults.IconSpacing))
      Text(stringResource(R.string.resume))
    } else if (part.focus.isNotEmpty()) Box {
      // The length is chosen as the session begins.
      var open by remember { mutableStateOf(false) }
      FilledTonalButton(onClick = { open = true }) { Text(stringResource(R.string.focus)) }
      DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
        for (minutes in part.focus) DropdownMenuItem(text = { Text(stringResource(R.string.minutes, minutes)) }, onClick = {
          open = false
          shell.send(Intent.Focus(part.id, minutes))
          shell.nav.go(Place.Question)
        })
      }
    }
    if (part.sheet) FilledTonalButton(onClick = { shell.nav.go(Place.Sheet(part.id)) }) { Text(stringResource(R.string.read)) }
  }
}
