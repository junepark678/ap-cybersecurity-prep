package dev.apcyprep.practice.skill

import android.os.SystemClock
import android.text.format.DateUtils
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.semantics
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.QuestionPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Icons
import kotlinx.coroutines.delay

/**
 * The time left of a focus session (#708) or of a set of so many minutes, in the bar of the question page. A tap puts
 * it away and leaves a clock to bring it back, and the time goes on counting. The engine says where the clock stands
 * whenever something changes, and between two such messages the seconds are counted here.
 */
@Composable
fun FocusClock(shell: Shell, clock: QuestionPart.Clock, modifier: Modifier = Modifier) {
  val since = remember(clock) { SystemClock.elapsedRealtime() }
  var left by remember(clock) { mutableLongStateOf(clock.left) }
  if (clock.runs) LaunchedEffect(clock) {
    while (left > 0) {
      // To the next whole second, so that the number changes when the second does.
      delay((left - 1) % 1000 + 1)
      left = (clock.left - (SystemClock.elapsedRealtime() - since)).coerceAtLeast(0)
    }
  }
  if (!clock.shown) {
    IconButton(onClick = { shell.send(Intent.Clock(true)) }) { Icon(Icons.Clock, stringResource(R.string.clock_show)) }
    return
  }
  val time = DateUtils.formatElapsedTime((left + 999) / 1000)
  val said = stringResource(R.string.time_left, time)
  val hide = stringResource(R.string.clock_hide)
  TextButton(onClick = { shell.send(Intent.Clock(false)) }, modifier = modifier.semantics {
    contentDescription = said
    onClick(hide, null)
  }) {
    // What is said is the description of the button, once.
    Text(time, Modifier.clearAndSetSemantics {}, style = MaterialTheme.typography.labelLarge.copy(fontFeatureSettings = "tnum"), color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, softWrap = false)
  }
}
