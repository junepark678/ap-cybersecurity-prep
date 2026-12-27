package dev.apcyprep.practice.settings

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SelectableDates
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.VerticalDivider
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.DpOffset
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.outside.ReminderRow
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.PackRow
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.SettingsPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.SyncLine
import dev.apcyprep.practice.ui.Appearance
import dev.apcyprep.practice.ui.SubPage
import java.time.LocalDate
import java.time.ZoneOffset
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

/**
 * Settings (#710): a list as the system's own. Each row says what it is and, on its second line, how it stands; a tap
 * changes it or opens its page. Reads `parts.settings`, which the engine sends while this page or one under it is open.
 * The theme is the phone's own matter and is kept by `Appearance`.
 */
@Composable
fun SettingsPage(shell: Shell) {
  val part = shell.parts.settings
  SubPage(shell, stringResource(R.string.settings)) { padding ->
    if (part == null) return@SubPage
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(bottom = 24.dp)) {
      Group(stringResource(R.string.programs))
      for (program in part.programs) ProgramRow(
        program, part.today,
        onSwitch = { shell.send(Intent.Program(program.id, it)) }, onDate = { shell.send(Intent.Exam(program.id, it)) },
      )

      Group(stringResource(R.string.practice))
      PlacementRow(part.placement) {
        shell.send(Intent.Placement(it))
        shell.nav.go(Place.Question)
      }
      SettingRow(stringResource(R.string.starred_skills), value = count(part.stars), onClick = { shell.nav.go(Place.Stars) })
      SettingRow(stringResource(R.string.flagged_questions), value = count(part.flags), onClick = { shell.nav.go(Place.Flags) })
      ReminderRow(shell)

      Group(stringResource(R.string.display))
      ThemeRow()
      if (Appearance.hasWallpaperColours) WallpaperRow()

      Group(stringResource(R.string.progress))
      SettingRow(stringResource(R.string.sync), value = part.sync.lines.firstOrNull()?.short(), onClick = { shell.nav.go(Place.Sync) })
      SettingRow(stringResource(R.string.packs), value = packsWords(part), onClick = { shell.nav.go(Place.Packs) })
      SettingRow(stringResource(R.string.reset_progress), onClick = { shell.nav.go(Place.Reset) })

      Group(stringResource(R.string.about))
      SettingRow(stringResource(R.string.licences), onClick = { shell.nav.go(Place.Licences) })
      SettingRow(stringResource(R.string.version), value = part.version)
    }
  }
}

@Composable
private fun count(n: Int): String = if (n == 0) stringResource(R.string.none) else "%,d".format(n)

/** The few words of a state of the sync folder, for a row and for the line of the Sync page. */
@Composable
internal fun SyncLine.short(): String = stringResource(
  when (state) {
    "checking" -> R.string.sync_checking
    "off" -> R.string.off
    "ready" -> R.string.sync_ready
    "lacks" -> R.string.sync_lacks
    "unsynced" -> R.string.sync_unsynced
    "waiting" -> R.string.sync_waiting
    "gap" -> R.string.sync_gap
    "review" -> R.string.sync_review
    "missing" -> R.string.sync_missing
    "withdrawn", "denied" -> R.string.sync_no_access
    "unwritten" -> R.string.sync_unwritten
    "ownStorage" -> R.string.sync_own_storage
    "newer" -> R.string.sync_newer
    "clock" -> R.string.sync_clock
    else -> R.string.sync_unsaved
  },
)

/** The states in which what the folder holds is not to be had: its packs are then not known. */
internal val NOT_READY = setOf("review", "checking", "off", "withdrawn", "denied", "missing")

/** What the row of the packs says: those that did not load before those that are on their way, then how many there are. */
@Composable
private fun packsWords(part: SettingsPart): String? {
  val packs = part.packs
  val trouble = part.sync.lines.firstOrNull()?.takeIf { it.state in NOT_READY }
  // Without a folder there are none. "Off" would read as a switch of the packs.
  if (packs.isEmpty() && trouble != null) return when (trouble.state) {
    "checking" -> null
    "off" -> stringResource(R.string.none)
    else -> trouble.short()
  }
  val refused = packs.count(PackRow::isRefused)
  val arriving = packs.count { it.arriving }
  return when {
    refused > 0 -> pluralStringResource(R.plurals.packs_row_refused, refused, refused)
    arriving > 0 -> pluralStringResource(R.plurals.packs_row_arriving, arriving, arriving)
    packs.isNotEmpty() -> pluralStringResource(R.plurals.packs_row_loaded, packs.size, packs.size)
    else -> stringResource(R.string.none)
  }
}

internal val PackRow.isRefused: Boolean get() = refused != null || reason != null

/** A date as the phone writes it, from `YYYY-MM-DD`. */
private fun dateWords(iso: String): String = LocalDate.parse(iso).format(DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM))

/**
 * A program: its switch at the end and, while it is on, its exam date on the second line. A tap on the row then opens
 * the date. A program that is off is all switch.
 */
@Composable
private fun ProgramRow(program: SettingsPart.Program, today: String, onSwitch: (Boolean) -> Unit, onDate: (String?) -> Unit) {
  // From the tap on, before the engine has saved it.
  var on by remember(program.on) { mutableStateOf(program.on) }
  var picking by rememberSaveable { mutableStateOf(false) }
  val flip = { to: Boolean ->
    on = to
    onSwitch(to)
  }
  val exam = program.exam
  val value = when {
    !on -> stringResource(R.string.off)
    exam == null -> stringResource(R.string.no_exam_date)
    exam < today -> stringResource(R.string.exam_passed, dateWords(exam))
    else -> stringResource(R.string.exam_on, dateWords(exam))
  }
  val dateLabel = stringResource(R.string.exam_date)
  SettingRow(
    program.title, value = value,
    modifier = if (on) Modifier else Modifier.toggleable(on, role = Role.Switch, onValueChange = flip),
    onClick = if (on) ({ picking = true }) else null, toggles = !on,
    trailing = {
      Row(verticalAlignment = Alignment.CenterVertically) {
        if (on) VerticalDivider(Modifier.height(32.dp).padding(end = 16.dp))
        // Off, the row is the switch. On, the switch stands alone and says whose it is.
        Switch(on, if (on) flip else null, if (on) Modifier.semantics { contentDescription = program.title } else Modifier)
      }
    },
  )
  if (picking && on) ExamDateDialog(program.title, dateLabel, exam, today, onDismiss = { picking = false }) {
    picking = false
    if (it != exam) onDate(it)
  }
}

/** The system's Material date picker, from today on. `Remove` takes the date away again. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ExamDateDialog(program: String, label: String, exam: String?, today: String, onDismiss: () -> Unit, onSave: (String?) -> Unit) {
  val from = LocalDate.parse(today)
  val first = from.atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli()
  val state = rememberDatePickerState(
    initialSelectedDateMillis = exam?.let { LocalDate.parse(it).atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli() },
    yearRange = from.year..from.year + 5,
    selectableDates = object : SelectableDates {
      override fun isSelectableDate(utcTimeMillis: Long) = utcTimeMillis >= first
      override fun isSelectableYear(year: Int) = year >= from.year
    },
  )
  val chosen = state.selectedDateMillis
  DatePickerDialog(
    onDismissRequest = onDismiss,
    confirmButton = {
      TextButton(enabled = chosen != null, onClick = { onSave(chosen?.let { LocalDate.ofEpochDay(it / 86_400_000).toString() }) }) {
        Text(stringResource(android.R.string.ok))
      }
    },
    dismissButton = {
      Row {
        if (exam != null) TextButton(onClick = { onSave(null) }) { Text(stringResource(R.string.remove)) }
        TextButton(onClick = onDismiss) { Text(stringResource(android.R.string.cancel)) }
      }
    },
  ) {
    DatePicker(state, title = { Text("$program · $label", Modifier.padding(start = 24.dp, end = 12.dp, top = 16.dp)) })
  }
}

/** Find my level: starts the placement of a program, or goes on with the one that is open. With several programs it asks which. */
@Composable
private fun PlacementRow(programs: List<SettingsPart.Placement>, onStart: (String) -> Unit) {
  var choosing by remember { mutableStateOf(false) }
  @Composable
  fun SettingsPart.Placement.words(): String =
    done?.let { stringResource(R.string.done_of, it, questions) } ?: pluralStringResource(R.plurals.questions, questions, questions)
  Box {
    SettingRow(
      stringResource(R.string.find_level), value = programs.singleOrNull()?.words(), enabled = programs.isNotEmpty(),
      onClick = { programs.singleOrNull()?.let { onStart(it.id) } ?: run { choosing = true } },
    )
    // Under the words of the row, not against the side of the screen.
    DropdownMenu(choosing, onDismissRequest = { choosing = false }, offset = DpOffset(16.dp, 0.dp)) {
      for (program in programs) DropdownMenuItem(
        text = {
          Column {
            Text(program.title)
            Text(program.words(), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
          }
        },
        onClick = {
          choosing = false
          onStart(program.id)
        },
      )
    }
  }
}

@Composable
private fun Appearance.Mode.words(): String = stringResource(
  when (this) {
    Appearance.Mode.SYSTEM -> R.string.theme_system
    Appearance.Mode.LIGHT -> R.string.theme_light
    Appearance.Mode.DARK -> R.string.theme_dark
  },
)

/** Light and dark with the system, or one of them always. */
@Composable
private fun ThemeRow() {
  val context = LocalContext.current
  var choosing by rememberSaveable { mutableStateOf(false) }
  SettingRow(stringResource(R.string.theme), value = Appearance.mode.words(), onClick = { choosing = true })
  if (choosing) AlertDialog(
    onDismissRequest = { choosing = false },
    title = { Text(stringResource(R.string.theme)) },
    text = {
      Column {
        for (mode in Appearance.Mode.entries) Row(
          Modifier.fillMaxWidth().heightIn(min = 56.dp).selectable(mode == Appearance.mode, role = Role.RadioButton) {
            choosing = false
            Appearance.choose(context, mode)
          },
          verticalAlignment = Alignment.CenterVertically,
        ) {
          RadioButton(mode == Appearance.mode, onClick = null)
          Text(mode.words(), Modifier.padding(start = 16.dp), style = MaterialTheme.typography.bodyLarge)
        }
      }
    },
    confirmButton = { TextButton(onClick = { choosing = false }) { Text(stringResource(android.R.string.cancel)) } },
  )
}

/** The colours of the wallpaper, or the app's own. */
@Composable
private fun WallpaperRow() {
  val context = LocalContext.current
  SettingRow(
    stringResource(R.string.wallpaper_colours),
    modifier = Modifier.toggleable(Appearance.wallpaper, role = Role.Switch) { Appearance.useWallpaper(context, it) },
    toggles = true,
    trailing = { Switch(Appearance.wallpaper, onCheckedChange = null) },
  )
}
