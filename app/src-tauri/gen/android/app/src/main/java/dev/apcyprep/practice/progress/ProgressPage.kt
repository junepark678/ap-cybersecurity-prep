package dev.apcyprep.practice.progress

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.collapse
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.expand
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.ProgressPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.ListRow
import dev.apcyprep.practice.ui.SectionTitle
import dev.apcyprep.practice.ui.StrengthMark
import dev.apcyprep.practice.ui.TabPage

/** The edge of the page. Rows that can be tapped go to the edge of the window. */
private val EDGE = 16.dp

/**
 * Progress in numbers and charts (#709). Reads `parts.progress`: the engine works out every number and says which of
 * them there are too few answers for (src/shell/phone/progress.ts). The page draws them, and a count in their place.
 */
@Composable
fun ProgressPage(shell: Shell) {
  val part = shell.parts.progress
  var program by rememberSaveable { mutableStateOf<String?>(null) }
  TabPage(shell, Place.Progress, stringResource(R.string.progress)) { padding ->
    val view = part?.views?.run { firstOrNull { it.program == program } ?: firstOrNull() } ?: return@TabPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(bottom = 24.dp)) {
      if (part.programs.size > 1) Programs(part, view.program) { program = it }
      Weeks(view, part.enough, Modifier.padding(horizontal = EDGE)) { shell.haptic("choose") }
      view.change?.let { Change(it) }
      Weakest(shell, view)
      Pace(shell, view, part.enough)
      Mistakes(shell, view)
      Days(part.days, Modifier.padding(horizontal = EDGE)) { shell.haptic("choose") }
    }
  }
}

@Composable
private fun Programs(part: ProgressPart, chosen: String?, onChoose: (String?) -> Unit) {
  Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = EDGE), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
    FilterChip(selected = chosen == null, onClick = { onChoose(null) }, label = { Text(stringResource(R.string.all)) })
    for ((id, title) in part.programs) FilterChip(selected = chosen == id, onClick = { onChoose(id) }, label = { Text(title) })
  }
}

/** Whether more is right than before, by questions of the same kind. Not there while chance alone could say it. */
@Composable
private fun Change(change: ProgressPart.Change) {
  val (words, icon) = when (change.verdict) {
    ProgressPart.Verdict.MORE -> R.string.change_more to Icons.Rising
    ProgressPart.Verdict.FEWER -> R.string.change_fewer to Icons.Falling
    ProgressPart.Verdict.SAME -> R.string.change_same to Icons.Level
  }
  val title = stringResource(words)
  val said = stringResource(R.string.said_change, title, change.before, change.now, change.days)
  ListRow(
    title, Modifier.padding(top = 8.dp).clearAndSetSemantics { contentDescription = said }, edge = EDGE,
    support = stringResource(R.string.change_numbers, change.before, change.now),
    leading = { Icon(icon, null, tint = MaterialTheme.colorScheme.onSurfaceVariant) },
  )
}

@Composable
private fun Weakest(shell: Shell, view: ProgressPart.View) {
  val ready = view.weakest.orEmpty().filter { it.askable }.map { it.id }
  Row(Modifier.fillMaxWidth().padding(start = EDGE, end = 4.dp)) {
    SectionTitle(stringResource(R.string.weakest), Modifier.weight(1f).alignByBaseline())
    if (ready.isNotEmpty()) TextButton(
      onClick = {
        shell.send(Intent.Practise(program = null, skills = ready))
        shell.send(Intent.Start)
        shell.nav.go(Place.Question)
      },
      modifier = Modifier.alignByBaseline(),
    ) { Text(stringResource(R.string.practise)) }
  }
  if (view.weakest.isNullOrEmpty()) Quiet(stringResource(if (view.weakest == null) R.string.none_yet else R.string.none))
  for (skill in view.weakest.orEmpty()) {
    val said = stringResource(R.string.said_right, skill.right, skill.answers)
    ListRow(
      skill.title, onClick = { shell.nav.go(Place.Skill(skill.id)) }, edge = EDGE,
      leading = { StrengthMark(skill.band) },
      trailing = { Value(stringResource(R.string.right_of, skill.right, skill.answers), said) },
    )
  }
}

/** The middle time of a question beside the exam's pace. A tap opens the numbers behind a bar and the skills that take longest. */
@Composable
private fun Pace(shell: Shell, view: ProgressPart.View, enough: Int) {
  if (view.pace.isEmpty()) return
  SectionTitle(stringResource(R.string.time_per_question), Modifier.padding(horizontal = EDGE))
  // One scale for all of them, with a little room behind the longest.
  val most = 1.1f * view.pace.maxOf { maxOf(it.exam, it.seconds ?: 0) }
  for (pace in view.pace) ProgramPace(shell, pace, most, enough)
  PaceKey(Modifier.padding(horizontal = EDGE, vertical = 4.dp))
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun ProgramPace(shell: Shell, pace: ProgressPart.Pace, most: Float, enough: Int) {
  var open by rememberSaveable(pace.id) { mutableStateOf(false) }
  val motion = MaterialTheme.motionScheme
  val turn by animateFloatAsState(if (open) 180f else 0f, motion.defaultSpatialSpec(), label = "turn")
  val value = pace.seconds?.let { pluralStringResource(R.plurals.said_seconds, it, it) } ?: stringResource(R.string.too_few, pace.answers, enough)
  val exam = stringResource(R.string.said_exam, pluralStringResource(R.plurals.said_seconds, pace.exam, pace.exam))
  Column(
    Modifier.fillMaxWidth().clickable { open = !open }
      .semantics { if (open) collapse { open = false; true } else expand { open = true; true } }
      .padding(horizontal = EDGE, vertical = 8.dp),
  ) {
    Row(verticalAlignment = Alignment.CenterVertically) {
      Text(pace.title, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
      Value(pace.seconds?.let { stringResource(R.string.seconds, it) } ?: stringResource(R.string.too_few, pace.answers, enough), "$value, $exam")
      Icon(Icons.Expand, null, Modifier.padding(start = 8.dp).size(20.dp).rotate(turn), tint = MaterialTheme.colorScheme.onSurfaceVariant)
    }
    PaceBar(pace.seconds, pace.exam, most, Modifier.padding(top = 4.dp))
  }
  AnimatedVisibility(
    open,
    enter = expandVertically(motion.defaultSpatialSpec()) + fadeIn(motion.defaultEffectsSpec()),
    exit = shrinkVertically(motion.defaultSpatialSpec()) + fadeOut(motion.defaultEffectsSpec()),
  ) {
    Column {
      Quiet(pace.before?.let { stringResource(R.string.pace_exam_before, pace.exam, it) } ?: stringResource(R.string.pace_exam, pace.exam), tall = false)
      for (skill in pace.slow) ListRow(
        skill.title, onClick = { shell.nav.go(Place.Skill(skill.id)) }, edge = EDGE,
        trailing = { Value(stringResource(R.string.seconds, skill.seconds), pluralStringResource(R.plurals.said_seconds, skill.seconds, skill.seconds)) },
      )
    }
  }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun Mistakes(shell: Shell, view: ProgressPart.View) {
  SectionTitle(stringResource(R.string.mistakes), Modifier.padding(horizontal = EDGE))
  Column(Modifier.animateContentSize(MaterialTheme.motionScheme.defaultSpatialSpec())) {
    val mistakes = view.mistakes
    // They are looked for in the questions, a moment after the rest. Their room is kept.
    if (mistakes == null) return@Column Spacer(Modifier.height(56.dp))
    if (mistakes.isEmpty() && !view.incomplete) Quiet(stringResource(R.string.none))
    for (mistake in mistakes) ListRow(
      mistake.words, support = stringResource(R.string.mistake_count, mistake.times, mistake.chances, mistake.title),
      onClick = { shell.nav.go(sheetOf(mistake)) }, edge = EDGE, lines = 5,
    )
    if (view.incomplete) Quiet(stringResource(R.string.mistakes_incomplete))
  }
}

/** The sheet of the skill at this trap. #708 has the sheet as a place of its own: then `Place.Sheet(mistake.id, mistake.trap)`. */
private fun sheetOf(mistake: ProgressPart.Mistake): Place = Place.Skill(mistake.id)

/** What stands where there is nothing to list, and the numbers behind a bar. */
@Composable
private fun Quiet(text: String, tall: Boolean = true) {
  Row(Modifier.fillMaxWidth().heightIn(min = if (tall) 56.dp else 32.dp).padding(horizontal = EDGE), verticalAlignment = Alignment.CenterVertically) {
    Text(text, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
  }
}

/** A number at the end of a row, and how it is read aloud. */
@Composable
private fun Value(text: String, said: String) {
  Text(text, Modifier.clearAndSetSemantics { contentDescription = said }, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
}
