package dev.apcyprep.practice.progress

import androidx.compose.runtime.Composable
import androidx.compose.ui.res.stringResource
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.ui.Stub
import dev.apcyprep.practice.ui.TabPage

/**
 * Progress: not built yet (#706 leaves it to its own issue). It reads `parts.progress`, which the engine sends while this page
 * is on screen (src/shell/phone/parts.ts), and docs/android-ui.md says how a page is made.
 */
@Composable
fun ProgressPage(shell: Shell) {
  TabPage(shell, Place.Progress, stringResource(R.string.progress)) { Stub(it) }
}
