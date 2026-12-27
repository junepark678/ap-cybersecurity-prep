package dev.apcyprep.practice.question

import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.toggleableState
import androidx.compose.ui.state.ToggleableState
import dev.apcyprep.practice.R
import dev.apcyprep.practice.ui.Icons

/**
 * Strikeout in the menu of the question page (#714), with a tick while it is on: each choice of the document then has
 * its button for striking it out, in this question and in those after it. The document keeps it on the phone
 * (src/screens/trainer/set/strike.ts), and `QuestionPart.strikeout` says how it stands.
 */
@Composable
internal fun StrikeoutItem(on: Boolean, onChange: (Boolean) -> Unit) {
  DropdownMenuItem(
    text = { Text(stringResource(R.string.strikeout)) },
    trailingIcon = { if (on) Icon(Icons.Check, null) },
    // A screen reader says whether it is ticked.
    modifier = Modifier.semantics {
      role = Role.Checkbox
      toggleableState = ToggleableState(on)
    },
    onClick = { onChange(!on) },
  )
}
