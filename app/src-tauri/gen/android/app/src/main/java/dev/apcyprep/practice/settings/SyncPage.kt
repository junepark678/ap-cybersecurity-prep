package dev.apcyprep.practice.settings

import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.SyncDevice
import dev.apcyprep.practice.shell.SyncLine
import dev.apcyprep.practice.shell.SyncPart
import dev.apcyprep.practice.ui.SubPage

/** The longest name of a device, as the engine takes it. */
private const val NAME_LENGTH = 64

/**
 * Sync (#710): the folder that Syncthing keeps the same on the learner's devices. It shows what the engine found and
 * decides nothing: every state of `parts.settings.sync` has its line here, a fault has a sentence and its button, and
 * the taps go back as `sync` intents. How it is set up is a document of its own.
 */
@Composable
fun SyncPage(shell: Shell) {
  val part = shell.parts.settings?.sync
  val act = { what: String -> shell.send(Intent.Sync(what)) }
  SubPageOf(shell, stringResource(R.string.sync)) {
    if (part == null) return@SubPageOf
    Failures(shell, part, act)
    val review = part.review
    when {
      review != null -> Review(part, review, act)
      part.state == "off" -> Setup(part, act) { shell.nav.go(Place.Read("sync")) }
      else -> Folder(part, act, onRename = { shell.send(Intent.Rename(it)) }) { shell.nav.go(Place.Read("sync")) }
    }
  }
}

/** A page under Settings: Back in its bar, and its rows in one column that scrolls. */
@Composable
internal fun SubPageOf(shell: Shell, title: String, content: @Composable () -> Unit) {
  SubPage(shell, title) { padding ->
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(padding).padding(bottom = 24.dp)) { content() }
  }
}

/** A tap that led to nothing is said under the page, with the way to try it again. */
@Composable
private fun Failures(shell: Shell, part: SyncPart, act: (String) -> Unit) {
  val context = LocalContext.current
  LaunchedEffect(part.failed) {
    val (words, again) = when (part.failed) {
      "choose" -> R.string.choose_failed to "choose"
      "stop" -> R.string.stop_failed to "stop"
      "rename" -> R.string.rename_failed to null
      else -> return@LaunchedEffect
    }
    val result = shell.snackbars.showSnackbar(context.getString(words), again?.let { context.getString(R.string.try_again) }, duration = SnackbarDuration.Long)
    if (result == SnackbarResult.ActionPerformed && again != null) act(again)
  }
}

/** No folder yet: the row that chooses one, and the way to the steps. */
@Composable
private fun Setup(part: SyncPart, act: (String) -> Unit, onGuide: () -> Unit) {
  Attention(part.lines.filter { it.state != "off" }, part, act)
  val choosing = part.busy == "choosing"
  // Named as the steps name it.
  SettingRow(
    stringResource(R.string.choose_folder), value = if (choosing) stringResource(R.string.choosing) else null,
    enabled = part.busy == null, onClick = { act("choose") },
  )
  SettingRow(stringResource(R.string.how_to_set_up), onClick = onGuide)
}

/** The faults among `lines`, each with its sentence and its button. */
@Composable
private fun Attention(lines: List<SyncLine>, part: SyncPart, act: (String) -> Unit) {
  for (line in lines) if (line.attention) FaultLine(line, part, act)
}

@Composable
private fun FaultLine(line: SyncLine, part: SyncPart, act: (String) -> Unit) {
  val sentence = when (line.state) {
    "unsaved" -> stringResource(R.string.sync_unsaved_fault)
    "missing" -> stringResource(R.string.sync_missing_fault)
    "withdrawn" -> stringResource(R.string.sync_withdrawn_fault)
    "denied" -> stringResource(R.string.sync_denied_fault)
    "clock" -> stringResource(R.string.sync_clock_fault)
    else -> {
      val cause = stringResource(
        when (line.cause) {
          "read-only" -> R.string.sync_read_only_fault
          "no-space" -> R.string.sync_no_space_fault
          else -> R.string.sync_io_fault
        },
      )
      "$cause ${stringResource(if (line.state == "ownStorage") R.string.sync_not_imported else R.string.sync_safe)}"
    }
  }
  val action = when {
    line.act == "retry" -> R.string.try_again
    line.act == "choose" && part.busy == "choosing" -> R.string.choosing
    line.act == "choose" && line.state == "withdrawn" -> R.string.allow_again
    line.act == "choose" -> R.string.choose_folder
    else -> null
  }
  Fault(line.short(), sentence, action?.let { stringResource(it) }) { line.act?.let(act) }
}

/** What a state is about, on the second line of its row. */
@Composable
private fun SyncLine.about(): String? {
  val who = name ?: stringResource(R.string.unnamed_device)
  val time = at
  val many = count ?: 0
  return when (state) {
    "ready" -> time?.let { stringResource(R.string.sync_ready_from, who, whenWords(it, inside = true)) }
    "gap" -> pluralStringResource(R.plurals.sync_gap_from, many, many, who)
    "lacks" -> if (many > 1) pluralStringResource(R.plurals.sync_lacks_many, many, many) else stringResource(R.string.sync_lacks_from, who)
    "unsynced" -> stringResource(R.string.sync_unsynced_do)
    "newer" -> stringResource(R.string.sync_newer_means)
    else -> null
  }
}

/** A folder in use: how it stands, where it is, who writes to it, and what can be done with it. */
@Composable
private fun Folder(part: SyncPart, act: (String) -> Unit, onRename: (String) -> Unit, onGuide: () -> Unit) {
  Column(Modifier.animateContentSize()) {
    for (line in part.lines) {
      if (line.attention) FaultLine(line, part, act) else SettingRow(line.short(), value = line.about())
    }
  }

  Group(stringResource(R.string.folder))
  part.label?.let { SettingRow(stringResource(R.string.location), value = it) }
  SettingRow(stringResource(R.string.last_check), value = part.at?.let { whenWords(it) } ?: stringResource(R.string.not_yet))
  SettingRow(stringResource(R.string.on_this_device), value = pluralStringResource(R.plurals.answers, part.answers, part.answers))

  Group(stringResource(R.string.devices))
  var renaming by rememberSaveable { mutableStateOf(false) }
  for (device in part.devices) {
    if (device.own) SettingRow(device.name.orEmpty(), value = "${stringResource(R.string.this_device)} · ${device.answered()}", onClick = { renaming = true })
    else SettingRow(device.name ?: stringResource(R.string.unnamed_device), value = device.answered())
  }
  if (part.at != null && part.devices.none { !it.own }) Quiet(stringResource(R.string.no_other_device))
  if (renaming) RenameDialog(part.devices.firstOrNull { it.own }?.name.orEmpty(), onDismiss = { renaming = false }) {
    renaming = false
    onRename(it)
  }

  HorizontalDivider(Modifier.padding(vertical = 8.dp))
  val busy = part.busy != null
  SettingRow(
    stringResource(R.string.write_again), enabled = !busy, onClick = { act("write") },
    value = when {
      part.busy == "writing" -> stringResource(R.string.writing)
      part.wrote == true -> stringResource(R.string.written)
      part.wrote == false -> stringResource(R.string.not_written)
      else -> null
    },
  )
  var stopping by rememberSaveable { mutableStateOf(false) }
  SettingRow(
    stringResource(R.string.stop_syncing), enabled = !busy, onClick = { stopping = true },
    value = if (part.busy == "stopping") stringResource(R.string.stopping) else null,
  )
  SettingRow(stringResource(R.string.how_to_set_up), onClick = onGuide)
  if (stopping) AlertDialog(
    onDismissRequest = { stopping = false },
    title = { Text(stringResource(R.string.stop_ask)) },
    text = { Text(stringResource(R.string.stop_means)) },
    confirmButton = {
      TextButton(onClick = {
        stopping = false
        act("stop")
      }) { Text(stringResource(R.string.stop)) }
    },
    dismissButton = { TextButton(onClick = { stopping = false }) { Text(stringResource(android.R.string.cancel)) } },
  )
}

@Composable
private fun SyncDevice.answered(): String =
  lastAnswer?.let { stringResource(R.string.last_answer, whenWords(it, inside = true)) } ?: stringResource(R.string.no_answers)

/** Another name for this device. The field holds the old one, selected, with the keyboard up. */
@Composable
private fun RenameDialog(name: String, onDismiss: () -> Unit, onSave: (String) -> Unit) {
  var field by remember { mutableStateOf(TextFieldValue(name, TextRange(0, name.length))) }
  val focus = remember { FocusRequester() }
  val wanted = field.text.trim()
  val save = { if (wanted.isEmpty() || wanted == name) onDismiss() else onSave(wanted) }
  AlertDialog(
    onDismissRequest = onDismiss,
    title = { Text(stringResource(R.string.device_name)) },
    text = {
      OutlinedTextField(
        field, { if (it.text.length <= NAME_LENGTH) field = it }, Modifier.focusRequester(focus), singleLine = true,
        keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions(onDone = { save() }),
      )
    },
    confirmButton = { TextButton(enabled = wanted.isNotEmpty(), onClick = save) { Text(stringResource(android.R.string.ok)) } },
    dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(android.R.string.cancel)) } },
  )
  LaunchedEffect(Unit) { focus.requestFocus() }
}

/**
 * A folder that was chosen and is not in use yet. One that holds progress is asked about before it is joined: its
 * progress is then added for good. The wrong folder says which one to choose.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Review(part: SyncPart, review: SyncPart.Review, act: (String) -> Unit) {
  // What else has to be known, as an answer that is not saved, stands above it.
  Attention(part.lines.filter { it.state != "review" }, part, act)
  val holds = review.kind == "holds"
  review.label?.let { SettingRow(stringResource(R.string.folder), value = it) }
  val sentence = when (review.kind) {
    "holds" -> stringResource(if (review.devices.any { (it.answers ?: 0) > 0 }) R.string.review_holds else R.string.review_empty)
    "inside" -> stringResource(R.string.review_inside)
    "above" -> stringResource(R.string.review_above, review.instead.orEmpty())
    "own" -> stringResource(R.string.review_own, review.instead.orEmpty())
    else -> stringResource(R.string.review_unreadable)
  }
  Text(sentence, Modifier.padding(horizontal = EDGE, vertical = 8.dp), style = MaterialTheme.typography.bodyLarge)
  if (review.devices.isNotEmpty()) {
    Group(stringResource(R.string.in_this_folder))
    for (device in review.devices) {
      val answers = device.answers ?: 0
      val counted = if (answers == 0) stringResource(R.string.no_answers) else pluralStringResource(R.plurals.answers, answers, answers)
      SettingRow(
        if (device.own) stringResource(R.string.this_device) else device.name ?: stringResource(R.string.unnamed_device),
        value = device.lastAnswer?.let { "$counted · ${stringResource(R.string.last_answer, whenWords(it, inside = true))}" } ?: counted,
      )
    }
  }
  val busy = part.busy != null
  val another = stringResource(if (part.busy == "choosing") R.string.choosing else R.string.choose_another)
  FlowRow(Modifier.padding(horizontal = EDGE, vertical = 16.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
    if (holds) {
      Button(enabled = !busy, onClick = { act("accept") }) { Text(stringResource(R.string.use_folder)) }
      TextButton(enabled = !busy, onClick = { act("choose") }) { Text(another) }
    } else {
      Button(enabled = !busy, onClick = { act("choose") }) { Text(another) }
    }
    TextButton(enabled = !busy, onClick = { act("stop") }) { Text(stringResource(R.string.do_not_sync)) }
  }
}
