package dev.apcyprep.practice.skill

import androidx.compose.runtime.Composable
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.DocumentPage

/**
 * Skill: not built yet (#706 leaves it to its own issue). It reads `parts.skill`, which the engine sends for the skill
 * of this place, and its document is the skill's sheet, which the engine does not draw yet either
 * (src/shell/phone/host.tsx). docs/android-ui.md says how a page is made.
 */
@Composable
fun SkillPage(shell: Shell) {
  DocumentPage(shell, shell.parts.skill?.title ?: "")
}
