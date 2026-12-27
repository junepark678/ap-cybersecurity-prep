package dev.apcyprep.practice.outside

import android.Manifest
import android.content.Intent
import android.os.Build
import android.provider.Settings
import android.text.format.DateFormat
import androidx.activity.compose.LocalActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimeInput
import androidx.compose.material3.TimePicker
import androidx.compose.material3.TimePickerDialog
import androidx.compose.material3.TimePickerDialogDefaults
import androidx.compose.material3.TimePickerDisplayMode
import androidx.compose.material3.VerticalDivider
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.LifecycleResumeEffect
import dev.apcyprep.practice.R
import dev.apcyprep.practice.settings.SettingRow
import dev.apcyprep.practice.shell.Shell
import java.time.LocalTime
import java.time.format.DateTimeFormatter
import kotlinx.coroutines.launch

/**
 * The row of Settings for the daily reminder: its time, which a tap on the row chooses, and a switch. The permission is
 * asked for when it is switched on, and the switch goes back where it is refused.
 */
@Composable
fun ReminderRow(shell: Shell) {
  val context = LocalContext.current
  val activity = LocalActivity.current
  val scope = rememberCoroutineScope()
  var on by remember { mutableStateOf(Reminder.on(context)) }
  var at by remember { mutableStateOf(Reminder.at(context)) }
  var picking by rememberSaveable { mutableStateOf(false) }
  // The system's settings may have taken the permission away meanwhile, or given it.
  LifecycleResumeEffect(Unit) {
    on = Reminder.on(context)
    onPauseOrDispose {}
  }

  fun set(to: Boolean) {
    Reminder.set(context, to, at)
    on = Reminder.on(context)
  }
  /** Where the system no longer asks, its settings are the only way. */
  fun blocked() {
    scope.launch {
      val pressed = shell.snackbars.showSnackbar(context.getString(R.string.notifications_off), context.getString(R.string.settings))
      if (pressed == SnackbarResult.ActionPerformed) {
        context.startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName))
      }
    }
  }
  fun explains() = Build.VERSION.SDK_INT >= 33 && activity?.shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS) == true
  var explained by rememberSaveable { mutableStateOf(false) }
  val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
    if (granted) set(true) else if (Reminder.asked(context) && !explained && !explains()) blocked()
    Reminder.keepAsked(context)
  }
  fun turn(to: Boolean) {
    when {
      !to || Reminder.allowed(context) -> set(to)
      Build.VERSION.SDK_INT >= 33 -> {
        explained = explains()
        permission.launch(Manifest.permission.POST_NOTIFICATIONS)
      }
      else -> blocked()
    }
  }

  val clock24 = DateFormat.is24HourFormat(context)
  val time = at.format(DateTimeFormatter.ofPattern(if (clock24) "HH:mm" else "h:mm a"))
  val name = stringResource(R.string.reminder)
  // As a program's row in Settings: the row opens what its second line says, and the switch stands apart.
  SettingRow(name, value = time, onClick = { picking = true }, trailing = {
    Row(verticalAlignment = Alignment.CenterVertically) {
      VerticalDivider(Modifier.height(32.dp).padding(end = 16.dp))
      Switch(checked = on, onCheckedChange = ::turn, modifier = Modifier.semantics { contentDescription = name })
    }
  })
  if (picking) Picker(at, clock24, onDismiss = { picking = false }) {
    picking = false
    at = it
    // Who chooses a time wants to be reminded.
    set(on)
    if (!on) turn(true)
  }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Picker(at: LocalTime, clock24: Boolean, onDismiss: () -> Unit, onPick: (LocalTime) -> Unit) {
  val state = rememberTimePickerState(at.hour, at.minute, clock24)
  // The dial needs its height. On a phone on its side the hours are typed.
  val room = LocalConfiguration.current.screenHeightDp.dp >= TimePickerDialogDefaults.MinHeightForTimePicker
  var chosen by rememberSaveable { mutableStateOf(true) }
  val dial = room && chosen
  val mode = if (dial) TimePickerDisplayMode.Picker else TimePickerDisplayMode.Input
  TimePickerDialog(
    onDismissRequest = onDismiss,
    title = { TimePickerDialogDefaults.Title(mode) },
    modeToggleButton = if (room) { { TimePickerDialogDefaults.DisplayModeToggle(onDisplayModeChange = { chosen = !chosen }, displayMode = mode) } } else null,
    confirmButton = { TextButton(onClick = { onPick(LocalTime.of(state.hour, state.minute)) }) { Text(stringResource(android.R.string.ok)) } },
    dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(android.R.string.cancel)) } },
  ) { if (dial) TimePicker(state) else TimeInput(state) }
}
