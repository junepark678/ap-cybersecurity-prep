package dev.apcyprep.practice.practice

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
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
import androidx.compose.material3.InputChip
import androidx.compose.material3.InputChipDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.ToggleButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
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

/**
 * Practice: what comes next with its Start, how long, the week, and the programs with what is due, each of which a tap
 * practises. Reads `parts.practice`.
 */
@Composable
fun PracticePage(shell: Shell) {
  val part = shell.parts.practice
  TabPage(shell, Place.Practice, stringResource(R.string.practice), actions = {
    IconButton(onClick = { shell.nav.go(Place.Settings) }) { Icon(Icons.Settings, stringResource(R.string.settings)) }
  }) { padding ->
    if (part == null) return@TabPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(top = 4.dp, bottom = 24.dp)) {
      Column(Modifier.padding(horizontal = 16.dp)) {
        Next(part) {
          shell.send(Intent.Start)
          shell.nav.go(Place.Question)
        }
        Lengths(part.length) { shell.send(Intent.Length(it)) }
        part.choice?.let { Chosen(it) { shell.send(Intent.Practise(null, emptyList())) } }
        Week(part)
      }
      // A program's row practises that program: as wide as the window, so that the touch shows from edge to edge.
      for (program in part.programs) ListRow(program.title, edge = 16.dp, onClick = {
        shell.send(Intent.StartIn(program.id))
        shell.nav.go(Place.Question)
      }, trailing = {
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
  // With large type the button stands under the name, which then has the width of the card and is not cut.
  val under = LocalConfiguration.current.fontScale > 1.3f
  val start: @Composable () -> Unit = { Button(onClick = onStart) { Text(stringResource(if (part.open) R.string.resume else R.string.start)) } }
  // The room of a name of two lines and the program under it, at the size of type that is set, also for a name of one
  // line: what stands under the card does not move from one skill to the next. A longer name ends in an ellipsis, and
  // the bar of its question has it in full.
  val type = MaterialTheme.typography
  val room = with(LocalDensity.current) { type.titleMedium.lineHeight.toDp() * 2 + type.bodyMedium.lineHeight.toDp() }
  Column(
    Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(colours.primaryContainer).padding(horizontal = 16.dp, vertical = 20.dp),
    verticalArrangement = Arrangement.spacedBy(12.dp), horizontalAlignment = Alignment.End,
  ) {
    Row(Modifier.fillMaxWidth().heightIn(min = room), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
      if (next == null) {
        Text(stringResource(R.string.nothing_to_ask), Modifier.weight(1f), color = colours.onPrimaryContainer, style = MaterialTheme.typography.titleMedium)
        return@Row
      }
      StrengthMark(next.band, size = 40.dp, tint = colours.onPrimaryContainer)
      Column(Modifier.weight(1f)) {
        Text(next.title, color = colours.onPrimaryContainer, style = MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
        Text(next.program.title, color = colours.onPrimaryContainer, style = MaterialTheme.typography.bodyMedium)
      }
      if (!under) start()
    }
    if (under && next != null) start()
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

/** What is practised, while that is not everything: one chip, whose cross goes back to everything. */
@Composable
private fun Chosen(choice: PracticePart.Choice, onRemove: () -> Unit) {
  val name = choice.program?.title ?: pluralStringResource(R.plurals.skills_chosen, choice.skills, choice.skills)
  val remove = stringResource(R.string.practise_everything)
  InputChip(
    selected = true, onClick = onRemove, label = { Text(name) },
    trailingIcon = { Icon(Icons.Close, null, Modifier.size(InputChipDefaults.IconSize)) },
    modifier = Modifier.padding(top = 4.dp).semantics { onClick(label = remove, action = null) },
  )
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
          // Smaller before it is cut: three figures at the largest type still say how many. The line is as high as its
          // figures, so that the height of the box does not make them small.
          if (today && part.today.answers > 0) Text(
            part.today.answers.toString(), Modifier.padding(horizontal = 2.dp), color = colours.onPrimary,
            style = MaterialTheme.typography.labelLarge.copy(lineHeight = 1.em), maxLines = 1, softWrap = false,
            autoSize = TextAutoSize.StepBased(minFontSize = 5.sp, maxFontSize = MaterialTheme.typography.labelLarge.fontSize, stepSize = 1.sp),
          )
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
