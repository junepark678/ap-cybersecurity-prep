package dev.apcyprep.practice.onboarding

import androidx.compose.runtime.Composable
import androidx.compose.ui.res.stringResource
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.Stub
import dev.apcyprep.practice.ui.SubPage

/**
 * Onboarding: not built yet (#706 leaves it to its own issue). It reads `parts.onboarding`, which the engine sends while this page
 * is on screen (src/shell/phone/parts.ts), and docs/android-ui.md says how a page is made.
 */
@Composable
fun OnboardingPage(shell: Shell) {
  SubPage(shell, stringResource(R.string.app_name)) { Stub(it) }
}
