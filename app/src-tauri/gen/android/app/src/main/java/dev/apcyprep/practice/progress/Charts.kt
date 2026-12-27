package dev.apcyprep.practice.progress

import android.text.format.DateFormat
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.RoundRect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.ProgressPart
import dev.apcyprep.practice.ui.SectionTitle
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlin.math.sqrt

private const val WEEK = 7
private const val THIS_WEEK = 1
private const val LAST_WEEK = 2

/** A day in the order of the phone's own region, in the language of the app's words, which is English. */
@Composable
private fun dayFormat(skeleton: String): DateTimeFormatter {
  val locale = LocalConfiguration.current.locales[0].takeIf { it.language == Locale.ENGLISH.language } ?: Locale.US
  return remember(locale, skeleton) { DateTimeFormatter.ofPattern(DateFormat.getBestDateTimePattern(locale, skeleton), locale) }
}

/** The number that a chart says, large, and what it is of. A tap on the chart changes it in place. */
@Composable
private fun Headline(number: String, of: String) {
  Row(Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
    Text(number, Modifier.alignByBaseline(), style = MaterialTheme.typography.headlineLarge)
    Text(of, Modifier.weight(1f).alignByBaseline(), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
  }
}

/**
 * Right on the first try, a bar for each week from nothing to all of them. The number above is of the bar in colour: the
 * latest that has one, or the one that was tapped. A week with too few answers is a dot, and tells how many there are.
 */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
internal fun Weeks(view: ProgressPart.View, enough: Int, modifier: Modifier = Modifier, onTap: () -> Unit) {
  val weeks = view.weeks
  // By its date, so that it is the same week when a new one begins.
  var tapped by rememberSaveable { mutableStateOf<String?>(null) }
  val latest = weeks.indexOfLast { it.percent != null }.takeIf { it >= 0 } ?: weeks.lastIndex
  val at = weeks.indexOfFirst { it.from == tapped }.takeIf { it >= 0 } ?: latest
  val format = dayFormat("dMMM")
  val names = weeks.mapIndexed { index, week ->
    when (weeks.size - index) {
      THIS_WEEK -> stringResource(R.string.this_week)
      LAST_WEEK -> stringResource(R.string.last_week)
      else -> LocalDate.parse(week.from).let { "${it.format(format)} – ${it.plusDays(WEEK - 1L).format(format)}" }
    }
  }
  val colours = MaterialTheme.colorScheme
  val motion = MaterialTheme.motionScheme
  Column(modifier) {
    SectionTitle(stringResource(R.string.first_try))
    weeks[at].let { week ->
      Headline(
        week.percent?.let { stringResource(R.string.percent, it) } ?: stringResource(R.string.no_number),
        if (week.percent != null) stringResource(R.string.count_when, week.right, week.answers, names[at]) else stringResource(R.string.too_few_when, week.answers, enough, names[at]),
      )
    }
    Row(
      Modifier.fillMaxWidth().padding(top = 8.dp).height(104.dp)
        .drawBehind { drawLine(colours.outlineVariant, Offset(0f, size.height), Offset(size.width, size.height), 1.dp.toPx()) },
    ) {
      weeks.forEachIndexed { index, week ->
        val share by animateFloatAsState((week.percent ?: 0) / 100f, motion.defaultSpatialSpec(), label = "share")
        val colour by animateColorAsState(if (index == at) colours.primary else colours.outlineVariant, motion.defaultEffectsSpec(), label = "colour")
        val said = if (week.percent != null) stringResource(R.string.said_week, names[index], week.percent, week.right, week.answers)
        else stringResource(R.string.too_few, week.answers, enough).let { "${names[index]}, $it" }
        Canvas(
          Modifier.weight(1f).fillMaxHeight().clip(RoundedCornerShape(topStart = 8.dp, topEnd = 8.dp))
            .selectable(selected = index == at) { tapped = week.from; onTap() }
            .semantics { contentDescription = said },
        ) {
          val wide = minOf(20.dp.toPx(), size.width * 0.6f)
          val left = (size.width - wide) / 2
          if (week.percent == null) drawCircle(colour, 3.dp.toPx(), Offset(size.width / 2, size.height - 8.dp.toPx()))
          else {
            val high = (share * (size.height - 8.dp.toPx())).coerceAtLeast(1.dp.toPx())
            val corner = CornerRadius(minOf(4.dp.toPx(), high))
            drawPath(Path().apply { addRoundRect(RoundRect(left, size.height - high, left + wide, size.height, topLeftCornerRadius = corner, topRightCornerRadius = corner)) }, colour)
          }
        }
      }
    }
    Row(Modifier.fillMaxWidth().padding(top = 4.dp).clearAndSetSemantics {}, horizontalArrangement = Arrangement.SpaceBetween) {
      Label(LocalDate.parse(weeks.first().from).format(format))
      Label(names.last())
    }
  }
}

@Composable
private fun Label(text: String, modifier: Modifier = Modifier, align: TextAlign? = null) {
  Text(text, modifier, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = align, maxLines = 1)
}

private val TRACK = 8.dp
private val MARK = 2.dp

/** The time of a question as a bar, and a line where the exam's pace is. Without a time the bar is empty. */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
internal fun PaceBar(seconds: Int?, exam: Int, most: Float, modifier: Modifier = Modifier) {
  val colours = MaterialTheme.colorScheme
  val part by animateFloatAsState((seconds ?: 0) / most, MaterialTheme.motionScheme.defaultSpatialSpec(), label = "time")
  val mirrored = LocalLayoutDirection.current == LayoutDirection.Rtl
  Canvas(modifier.fillMaxWidth().height(TRACK * 2)) {
    val high = TRACK.toPx()
    val round = CornerRadius(high / 2)
    fun x(from: Float, wide: Float) = if (mirrored) size.width - from - wide else from
    drawRoundRect(colours.surfaceContainerHighest, Offset(0f, high / 2), Size(size.width, high), round)
    val wide = (part * size.width).coerceAtLeast(0f)
    if (seconds != null) drawRoundRect(colours.primary, Offset(x(0f, wide), high / 2), Size(wide, high), round)
    // The line stands clear of the bar it crosses.
    val line = exam / most * size.width
    val gap = MARK.toPx()
    drawRect(colours.surface, Offset(x(line - gap, 3 * gap), 0f), Size(3 * gap, size.height))
    drawRect(colours.onSurface, Offset(x(line, gap), 0f), Size(gap, size.height))
  }
}

/** What the line across the bars is. */
@Composable
internal fun PaceKey(modifier: Modifier = Modifier) {
  Row(modifier.clearAndSetSemantics {}, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
    Box(Modifier.size(MARK, 12.dp).background(MaterialTheme.colorScheme.onSurface))
    Label(stringResource(R.string.exam_pace))
  }
}

/**
 * The days of eight weeks, a row for each week from Monday on: a dot for a day off, and a circle that is larger the
 * more was answered. The number above is of all of them, or of the day that was tapped. A screen reader gets a week at a time.
 */
@Composable
internal fun Days(days: List<ProgressPart.Day>, modifier: Modifier = Modifier, onTap: () -> Unit) {
  var tapped by rememberSaveable { mutableStateOf<String?>(null) }
  val most = days.maxOf { it.questions }.coerceAtLeast(1)
  val short = dayFormat("dMMM")
  val full = dayFormat("EEEdMMM")
  val month = dayFormat("MMM")
  val letters = stringResource(R.string.weekdays).split(' ')
  val weekdays = stringResource(R.string.weekday_names).split(' ')
  val colours = MaterialTheme.colorScheme
  // As wide as the names of the months are at the size the system's text has.
  val measurer = rememberTextMeasurer()
  val label = MaterialTheme.typography.labelMedium
  val margin = with(LocalDensity.current) {
    days.map { LocalDate.parse(it.day).format(month) }.distinct().maxOf { measurer.measure(it, label, maxLines = 1).size.width }.toDp() + 8.dp
  }
  Column(modifier) {
    SectionTitle(stringResource(R.string.days_practised))
    val day = days.firstOrNull { it.day == tapped }
    if (day == null) Headline(days.count { it.practised }.toString(), stringResource(R.string.of_days, days.size))
    else Headline(
      day.questions.toString(), pluralStringResource(R.plurals.questions_when, day.questions, day.minutes, LocalDate.parse(day.day).format(full)),
    )
    Row(Modifier.fillMaxWidth().padding(start = margin, top = 8.dp, bottom = 4.dp).clearAndSetSemantics {}) {
      for (letter in letters) Label(letter, Modifier.weight(1f), TextAlign.Center)
    }
    days.chunked(WEEK).forEachIndexed { index, week ->
      val from = LocalDate.parse(week.first().day)
      val done = week.withIndex().filter { it.value.practised }
      val range = "${from.format(short)} – ${from.plusDays(WEEK - 1L).format(short)}"
      val said = if (done.isEmpty()) stringResource(R.string.said_no_days, range)
      else "$range: " + done.map { (at, it) -> pluralStringResource(R.plurals.said_day, it.questions, weekdays[at], it.questions) }.joinToString()
      Row(Modifier.fillMaxWidth().clearAndSetSemantics { contentDescription = said }, verticalAlignment = Alignment.CenterVertically) {
        // The month stands at its first week, and at the first of all.
        val first = week.map { LocalDate.parse(it.day) }.firstOrNull { it.dayOfMonth == 1 }
        Label((first ?: from.takeIf { index == 0 })?.format(month).orEmpty(), Modifier.width(margin))
        for (at in 0 until WEEK) {
          val cell = week.getOrNull(at)
          if (cell == null) Box(Modifier.weight(1f)) else {
            val chosen = cell.day == tapped
            Canvas(
              Modifier.weight(1f).height(36.dp).clickable(remember { MutableInteractionSource() }, indication = null) {
                tapped = if (chosen) null else cell.day
                onTap()
              },
            ) {
              // The area of the circle is the number of questions, down to the least that can be told from a day off.
              if (cell.practised) drawCircle(colours.primary, (DAY * sqrt(cell.questions.toFloat() / most)).coerceAtLeast(4.dp).toPx()) else drawCircle(colours.outlineVariant, 2.dp.toPx())
              if (chosen) drawCircle(colours.onSurface, 16.dp.toPx(), style = Stroke(2.dp.toPx()))
            }
          }
        }
      }
    }
  }
}

/** Half the width of the circle of the fullest day. */
private val DAY = 14.dp

private val ProgressPart.Day.practised: Boolean get() = questions > 0 || minutes > 0
