package dev.apcyprep.practice.practice

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonGroupDefaults
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.ToggleButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.LENGTHS
import dev.apcyprep.practice.shell.NEXT_UP
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.PracticePart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.ListRow
import dev.apcyprep.practice.ui.StrengthMark
import dev.apcyprep.practice.ui.TabPage

/** Practice: what comes next with its Start, how long, the week, and the programs with what is due. Reads `parts.practice`. */
@Composable
fun PracticePage(shell: Shell) {
  val part = shell.parts.practice
  TabPage(shell, Place.Practice, stringResource(R.string.practice), actions = {
    IconButton(onClick = { shell.nav.go(Place.Settings) }) { Icon(Icons.Settings, stringResource(R.string.settings)) }
  }) { padding ->
    if (part == null) return@TabPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 24.dp)) {
      Next(part) {
        shell.send(Intent.Start)
        shell.nav.go(Place.Question)
      }
      Lengths(part.length) { shell.send(Intent.Length(it)) }
      Week(part)
      for (program in part.programs) ListRow(program.title, trailing = {
        if (program.due > 0) Text(
          pluralStringResource(R.plurals.due, program.due, program.due),
          style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Medium,
        )
      })
    }
  }
}

/** The skill that comes next, in the one place where the page asks for a tap. */
@Composable
private fun Next(part: PracticePart, onStart: () -> Unit) {
  val colours = MaterialTheme.colorScheme
  val next = part.next
  Row(
    Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(colours.primaryContainer).padding(horizontal = 16.dp, vertical = 20.dp),
    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp),
  ) {
    if (next == null) {
      Text(stringResource(R.string.nothing_to_ask), Modifier.weight(1f), color = colours.onPrimaryContainer, style = MaterialTheme.typography.titleMedium)
      return@Row
    }
    StrengthMark(next.band, size = 40.dp, tint = colours.onPrimaryContainer)
    Column(Modifier.weight(1f)) {
      Text(next.title, color = colours.onPrimaryContainer, style = MaterialTheme.typography.titleMedium, maxLines = 3, overflow = TextOverflow.Ellipsis)
      Text(next.program.title, color = colours.onPrimaryContainer, style = MaterialTheme.typography.bodyMedium)
    }
    Button(onClick = onStart) { Text(stringResource(if (part.open) R.string.resume else R.string.start)) }
  }
}

/** Next up or a set of so many minutes: one group, one of them chosen. */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun Lengths(chosen: Int, onChoose: (Int) -> Unit) {
  Row(Modifier.fillMaxWidth().padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(ButtonGroupDefaults.ConnectedSpaceBetween)) {
    LENGTHS.forEachIndexed { index, length ->
      ToggleButton(
        checked = length == chosen, onCheckedChange = { if (it) onChoose(length) },
        modifier = Modifier.weight(if (length == NEXT_UP) 1.3f else 1f).semantics { role = Role.RadioButton },
        shapes = when (index) {
          0 -> ButtonGroupDefaults.connectedLeadingButtonShapes()
          LENGTHS.lastIndex -> ButtonGroupDefaults.connectedTrailingButtonShapes()
          else -> ButtonGroupDefaults.connectedMiddleButtonShapes()
        },
        // Narrow at the sides, and the words smaller before they are cut: with large type "5 min" still has to fit.
        contentPadding = PaddingValues(horizontal = 6.dp),
      ) {
        Text(
          if (length == NEXT_UP) stringResource(R.string.next_up) else stringResource(R.string.minutes, length), maxLines = 1, softWrap = false,
          autoSize = TextAutoSize.StepBased(minFontSize = 9.sp, maxFontSize = MaterialTheme.typography.labelLarge.fontSize, stepSize = 1.sp),
        )
      }
    }
  }
}

/** The seven days of this week, the only streak there is. Today holds the number of its answers. */
@Composable
private fun Week(part: PracticePart) {
  val colours = MaterialTheme.colorScheme
  val days = stringResource(R.string.weekdays).split(' ')
  val names = stringResource(R.string.weekday_names).split(' ')
  Row(Modifier.fillMaxWidth().padding(start = 4.dp, end = 4.dp, top = 28.dp, bottom = 20.dp), horizontalArrangement = Arrangement.SpaceBetween) {
    part.week.forEachIndexed { index, answered ->
      val today = index == part.weekday
      val said = if (today) pluralStringResource(R.plurals.today, part.today.answers, part.today.answers, part.today.right)
      else stringResource(if (answered) R.string.day_done else R.string.day_none, names.getOrElse(index) { "" })
      Column(Modifier.clearAndSetSemantics { contentDescription = said }, horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Box(
          Modifier.size(32.dp).clip(if (today) RoundedCornerShape(12.dp) else CircleShape).background(if (answered) colours.primary else colours.surfaceContainerHigh),
          contentAlignment = Alignment.Center,
        ) {
          if (today && part.today.answers > 0) Text(part.today.answers.toString(), color = colours.onPrimary, style = MaterialTheme.typography.labelLarge)
          else if (answered) Icon(Icons.Check, null, Modifier.size(16.dp), tint = colours.onPrimary)
        }
        Text(
          days.getOrElse(index) { "" }, style = MaterialTheme.typography.labelMedium,
          color = if (today) colours.onSurface else colours.onSurfaceVariant, fontWeight = if (today) FontWeight.Medium else null,
        )
      }
    }
  }
}
