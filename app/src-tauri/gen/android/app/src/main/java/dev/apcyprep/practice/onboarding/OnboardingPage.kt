package dev.apcyprep.practice.onboarding

import android.text.format.DateFormat
import androidx.activity.compose.PredictiveBackHandler
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.PagerState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.LoadingIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SelectableDates
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.lerp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.OnboardingPart
import dev.apcyprep.practice.shell.OnboardingPart.State
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.ListRow
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import kotlin.math.absoluteValue

private const val STEPS = 3
private const val DAY_MS = 86_400_000L

/** From this text size on, two choices beside each other would break their words. */
private const val LARGE_TEXT = 1.4f

/** How far of the way to the step before a Back gesture shows until it is let go. */
private const val PEEK = 0.3f

/**
 * The first run (#707): what for, when, and where to begin. Three steps in a pager, moved by a swipe, by the buttons and
 * by Back. Reads `parts.onboarding`, which is there until something was answered or progress has arrived: the shell then
 * goes on by itself.
 */
@Composable
fun OnboardingPage(shell: Shell) {
  // It stays drawn while the page goes away.
  var last by remember { mutableStateOf<OnboardingPart?>(null) }
  shell.parts.onboarding?.let { last = it }
  val part = last ?: return Surface(Modifier.fillMaxSize()) {}
  val context = LocalContext.current
  val run = remember { FirstRun(context) }
  // A program that this version no longer has is not chosen either.
  val chosen = part.programs.filter { it.id in run.chosen }
  val pager = rememberPagerState(if (chosen.isEmpty()) 0 else run.step) { STEPS }
  val scope = rememberCoroutineScope()
  val motion = MaterialTheme.motionScheme.defaultSpatialSpec<Float>()
  fun go(step: Int) {
    scope.launch { pager.animateScrollToPage(step, animationSpec = motion) }
  }
  LaunchedEffect(pager.settledPage) { run.step = pager.settledPage }

  PredictiveBackHandler(enabled = pager.currentPage > 0 && !part.beginning) { progress ->
    val step = pager.settledPage
    try {
      progress.collect { pager.scrollToPage(step, -PEEK * it.progress) }
      go((step - 1).coerceAtLeast(0))
    } catch (stopped: CancellationException) {
      withContext(NonCancellable) { pager.animateScrollToPage(step, animationSpec = motion) }
      throw stopped
    }
  }

  // The web view lies under a page without a document, so the page has a ground of its own.
  Surface(Modifier.fillMaxSize()) { Column(Modifier.windowInsetsPadding(WindowInsets.safeDrawing.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal))) {
    Dots(pager)
    HorizontalPager(pager, Modifier.weight(1f), userScrollEnabled = chosen.isNotEmpty() && !part.beginning, verticalAlignment = Alignment.Top) { step ->
      when (step) {
        0 -> Step(R.string.run_what) { Programs(shell, part, run) { go(1) } }
        1 -> Step(R.string.run_when) { Exams(chosen, run, onBack = { go(0) }, onNext = { go(2) }) }
        else -> Step(R.string.run_where) {
          Beginning(part, chosen, onBack = { go(1) }) { placement ->
            val ids = chosen.map { it.id }
            shell.send(Intent.Begin(ids, run.exams.filterKeys { it in ids }.map { (id, date) -> Intent.ExamDate(id, date.toString()) }, placement))
          }
        }
      }
    }
  } }
  part.join?.let { FolderQuestion(it, shell) }
}

/** The widest a step is, in a window that is wider: its content then stands in the middle. */
private val STEP_WIDTH = 560.dp

/** Which of the steps it is, over the edge where the step's words begin. The mark follows the finger. */
@Composable
private fun Dots(pager: PagerState) {
  val colours = MaterialTheme.colorScheme
  val said = stringResource(R.string.run_step, pager.currentPage + 1, STEPS)
  Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.TopCenter) {
    Row(
      Modifier.widthIn(max = STEP_WIDTH).fillMaxWidth().padding(horizontal = 24.dp, vertical = 12.dp).clearAndSetSemantics { contentDescription = said },
      horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
      repeat(STEPS) { step ->
        val near = 1 - (pager.currentPage + pager.currentPageOffsetFraction - step).absoluteValue.coerceAtMost(1f)
        Box(Modifier.size(lerp(8.dp, 24.dp, near), 8.dp).background(lerp(colours.outlineVariant, colours.primary, near), CircleShape))
      }
    }
  }
}

@Composable
private fun Step(title: Int, content: @Composable ColumnScope.() -> Unit) {
  val words = stringResource(title)
  Box(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).semantics { paneTitle = words }, contentAlignment = Alignment.TopCenter) {
    Column(Modifier.widthIn(max = STEP_WIDTH).fillMaxWidth().padding(start = 24.dp, end = 24.dp, top = 28.dp, bottom = 24.dp).navigationBarsPadding()) {
      Text(words, Modifier.padding(bottom = 24.dp).semantics { heading() }, style = MaterialTheme.typography.headlineMedium)
      content()
    }
  }
}

/** The way back or aside at the start, and the way on at the end. With large text one stands over the other. */
@Composable
private fun Ways(start: @Composable () -> Unit, end: @Composable () -> Unit = {}) {
  FlowRow(Modifier.fillMaxWidth().padding(top = 20.dp), itemVerticalAlignment = Alignment.CenterVertically) {
    // The words of a text button stand in line with the page.
    Box(Modifier.offset(x = (-12).dp)) { start() }
    Box(Modifier.weight(1f), contentAlignment = Alignment.CenterEnd) { end() }
  }
}

// ---- What for ---------------------------------------------------------------------------------------------------------

@Composable
private fun Programs(shell: Shell, part: OnboardingPart, run: FirstRun, onNext: () -> Unit) {
  val columns = if (LocalDensity.current.fontScale >= LARGE_TEXT) 1 else 2
  Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    for (row in part.programs.chunked(columns)) Row(Modifier.height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      for (program in row) Choice(program.title, program.id in run.chosen, tall = columns > 1, Modifier.weight(1f)) { run.choose(program.id, it) }
      if (row.size < columns) Box(Modifier.weight(1f))
    }
  }
  val join = part.join
  Ways(
    start = {
      if (join != null) TextButton(onClick = { shell.send(Intent.Sync("choose")) }, enabled = join.state != State.BUSY) { Text(stringResource(R.string.run_computer)) }
    },
    end = { Button(onClick = onNext, enabled = run.chosen.isNotEmpty()) { Text(stringResource(R.string.run_next)) } },
  )
  // Under everything, so that nothing moves when it comes.
  val news = if (join?.state == State.EMPTY) stringResource(R.string.run_folder_empty) else if (join?.state == State.FAULT) join.words else null
  if (news != null) Text(
    news, Modifier.padding(top = 8.dp).semantics { liveRegion = LiveRegionMode.Polite }, style = MaterialTheme.typography.bodyMedium,
    color = if (join?.state == State.FAULT) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurfaceVariant,
  )
}

/** A program as a large choice, which grows rounder as it is chosen. */
@Composable
private fun Choice(title: String, chosen: Boolean, tall: Boolean, modifier: Modifier, onChoose: (Boolean) -> Unit) {
  val colours = MaterialTheme.colorScheme
  val motion = MaterialTheme.motionScheme
  val haptics = LocalHapticFeedback.current
  val corner by animateDpAsState(if (chosen) 32.dp else 20.dp, motion.fastSpatialSpec(), label = "corner")
  val ground by animateColorAsState(if (chosen) colours.primaryContainer else colours.surfaceContainerHigh, motion.fastEffectsSpec(), label = "ground")
  Surface(
    checked = chosen,
    onCheckedChange = {
      haptics.performHapticFeedback(if (it) HapticFeedbackType.ToggleOn else HapticFeedbackType.ToggleOff)
      onChoose(it)
    },
    modifier = modifier.fillMaxHeight().semantics { role = Role.Checkbox },
    shape = RoundedCornerShape(corner.coerceAtLeast(0.dp)), color = ground, contentColor = if (chosen) colours.onPrimaryContainer else colours.onSurface,
  ) {
    val mark = @Composable { modifier: Modifier ->
      Box(
        modifier.size(24.dp).then(if (chosen) Modifier.background(colours.primary, CircleShape) else Modifier.border(2.dp, colours.outline, CircleShape)),
        contentAlignment = Alignment.Center,
      ) { if (chosen) Icon(Icons.Check, null, Modifier.size(16.dp), tint = colours.onPrimary) }
    }
    if (tall) Box(Modifier.heightIn(min = 108.dp)) {
      mark(Modifier.align(Alignment.TopEnd).padding(12.dp))
      Text(title, Modifier.align(Alignment.BottomStart).padding(start = 14.dp, end = 14.dp, top = 44.dp, bottom = 14.dp), style = MaterialTheme.typography.titleMedium)
    } else Row(Modifier.heightIn(min = 72.dp).padding(horizontal = 16.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
      Text(title, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
      mark(Modifier.padding(start = 12.dp))
    }
  }
}

/** Asked before a folder with progress is used, and said when it is the wrong one. The engine has looked into it. */
@Composable
private fun FolderQuestion(join: OnboardingPart.Join, shell: Shell) {
  if (join.state != State.HOLDS && join.state != State.WRONG) return
  val holds = join.state == State.HOLDS
  val stop = { shell.send(Intent.Sync("stop")) }
  AlertDialog(
    onDismissRequest = stop,
    title = { Text(if (holds) stringResource(R.string.run_folder) else join.title.orEmpty()) },
    text = {
      Column(Modifier.verticalScroll(rememberScrollState())) {
        if (!holds) Text(join.words.orEmpty())
        for (device in join.devices) Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
          Text(device.name, Modifier.weight(1f))
          Text(pluralStringResource(R.plurals.run_answers, device.answers, device.answers))
        }
      }
    },
    confirmButton = {
      TextButton(onClick = { shell.send(Intent.Sync(if (holds) "accept" else "choose")) }) {
        Text(stringResource(if (holds) R.string.run_folder_yes else R.string.run_folder_other))
      }
    },
    dismissButton = { TextButton(onClick = stop) { Text(stringResource(R.string.run_cancel)) } },
  )
}

// ---- When -------------------------------------------------------------------------------------------------------------

@Composable
private fun Exams(chosen: List<OnboardingPart.Program>, run: FirstRun, onBack: () -> Unit, onNext: () -> Unit) {
  /** The program whose date is being chosen. */
  var asking by rememberSaveable { mutableStateOf<String?>(null) }
  for (program in chosen) {
    val date = run.exams[program.id]
    ListRow(program.title, trailing = {
      val words = date?.let { dayWords(it) } ?: stringResource(R.string.run_add_date)
      val said = stringResource(R.string.run_date_of, words, program.title)
      val ask = { asking = program.id }
      if (date != null) FilledTonalButton(onClick = ask) { Text(words, Modifier.clearAndSetSemantics { contentDescription = said }) }
      else TextButton(onClick = ask) { Text(words, Modifier.clearAndSetSemantics { contentDescription = said }) }
    })
  }
  Ways(
    start = { TextButton(onClick = onBack) { Text(stringResource(R.string.back)) } },
    end = { Button(onClick = onNext) { Text(stringResource(R.string.run_next)) } },
  )
  asking?.let { id ->
    DateDialog(run.exams[id], onDone = { asking = null }) { run.date(id, it) }
  }
}

/** "Mar 13", and the year too where that day comes only after a year. */
@Composable
private fun dayWords(date: LocalDate): String {
  val locale = LocalConfiguration.current.locales[0]
  val pattern = DateFormat.getBestDateTimePattern(locale, if (date.isBefore(LocalDate.now().plusYears(1))) "MMMd" else "yMMMd")
  return DateTimeFormatter.ofPattern(pattern, locale).format(date)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DateDialog(date: LocalDate?, onDone: () -> Unit, onChoose: (LocalDate?) -> Unit) {
  val today = remember { LocalDate.now() }
  val state = rememberDatePickerState(
    initialSelectedDateMillis = date?.let { it.toEpochDay() * DAY_MS },
    initialDisplayedMonthMillis = (date ?: today).toEpochDay() * DAY_MS,
    yearRange = today.year..today.year + 4,
    selectableDates = remember {
      object : SelectableDates {
        override fun isSelectableDate(utcTimeMillis: Long) = utcTimeMillis >= today.toEpochDay() * DAY_MS
        override fun isSelectableYear(year: Int) = year >= today.year
      }
    },
  )
  DatePickerDialog(
    onDismissRequest = onDone,
    confirmButton = {
      TextButton(enabled = state.selectedDateMillis != null, onClick = {
        state.selectedDateMillis?.let { onChoose(LocalDate.ofEpochDay(it / DAY_MS)) }
        onDone()
      }) { Text(stringResource(R.string.run_date_ok)) }
    },
    dismissButton = {
      Row {
        if (date != null) TextButton(onClick = {
          onChoose(null)
          onDone()
        }) { Text(stringResource(R.string.run_date_remove)) }
        TextButton(onClick = onDone) { Text(stringResource(R.string.run_cancel)) }
      }
    },
  ) { DatePicker(state, Modifier.verticalScroll(rememberScrollState())) }
}

// ---- Where ------------------------------------------------------------------------------------------------------------

@Composable
private fun Beginning(part: OnboardingPart, chosen: List<OnboardingPart.Program>, onBack: () -> Unit, onBegin: (placement: Boolean) -> Unit) {
  /** The way that was taken, while its question is on the way. */
  var taken by remember { mutableStateOf<Boolean?>(null) }
  val questions = chosen.sumOf { it.questions }.coerceAtMost(part.placement)
  Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    for (placement in listOf(true, false)) Way(
      stringResource(if (placement) R.string.run_level else R.string.run_start),
      if (placement) pluralStringResource(R.plurals.run_questions, questions, questions) else null,
      enabled = !part.beginning, waits = part.beginning && taken == placement,
    ) {
      taken = placement
      onBegin(placement)
    }
  }
  Ways(start = { TextButton(onClick = onBack, enabled = !part.beginning) { Text(stringResource(R.string.back)) } })
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun Way(title: String, support: String?, enabled: Boolean, waits: Boolean, onClick: () -> Unit) {
  val colours = MaterialTheme.colorScheme
  Surface(onClick = onClick, Modifier.semantics { role = Role.Button }, enabled = enabled, shape = MaterialTheme.shapes.largeIncreased, color = colours.surfaceContainerHigh) {
    Row(Modifier.fillMaxWidth().heightIn(min = 72.dp).padding(horizontal = 16.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
      Column(Modifier.weight(1f)) {
        Text(title, style = MaterialTheme.typography.titleMedium)
        if (support != null) Text(support, style = MaterialTheme.typography.bodyMedium, color = colours.onSurfaceVariant)
      }
      if (waits) LoadingIndicator(Modifier.size(24.dp)) else Icon(Icons.Next, null, tint = colours.onSurfaceVariant)
    }
  }
}
