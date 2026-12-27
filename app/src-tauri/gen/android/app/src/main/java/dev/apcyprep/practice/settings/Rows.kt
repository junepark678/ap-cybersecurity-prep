package dev.apcyprep.practice.settings

import android.text.format.DateFormat
import android.text.format.DateUtils
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Icon
import androidx.compose.material3.ListItem
import androidx.compose.material3.ListItemDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.SectionTitle
import java.util.Date

/** The edge of a page, which a row's ripple crosses and its words keep to. */
internal val EDGE = 16.dp

/**
 * A row of a settings list: Material's list item, 56dp with one line and 72dp with two, and taller with large text.
 * The second line holds the present value. With `onClick` the whole row is the touch area. `toggles`: `modifier`
 * makes the row a switch or a checkbox.
 */
@Composable
internal fun SettingRow(
  title: String, modifier: Modifier = Modifier, value: String? = null, enabled: Boolean = true, onClick: (() -> Unit)? = null,
  leading: (@Composable () -> Unit)? = null, trailing: (@Composable () -> Unit)? = null, toggles: Boolean = false,
) {
  val colors = ListItemDefaults.colors(containerColor = Color.Transparent)
  val support: (@Composable () -> Unit)? = value?.let { { Text(it) } }
  if (onClick != null) {
    ListItem(onClick = onClick, modifier = modifier, enabled = enabled, leadingContent = leading, trailingContent = trailing, supportingContent = support, colors = colors) { Text(title) }
  } else {
    // A row that only tells is read as one: what it is, then how it stands. One that `modifier` makes a switch is one already.
    val row = if (toggles) modifier else modifier.semantics(mergeDescendants = true) {}
    ListItem(modifier = row, enabled = enabled, leadingContent = leading, trailingContent = trailing, supportingContent = support, colors = colors) { Text(title) }
  }
}

/** The title of a group of rows. */
@Composable
internal fun Group(title: String) = SectionTitle(title, Modifier.padding(horizontal = EDGE))

/** Something that went wrong: what it is, a sentence on what happened and what to do where that is not said yet, and the button that does it. */
@Composable
internal fun Fault(title: String, sentence: String?, action: String? = null, onAction: () -> Unit = {}) {
  val colours = MaterialTheme.colorScheme
  ListItem(
    // Read as one, with its button after it.
    modifier = Modifier.semantics(mergeDescendants = true) {},
    supportingContent = if (sentence == null && action == null) null else ({
      Column {
        if (sentence != null) Text(sentence)
        // The button's word stands in line with the sentence above it.
        if (action != null) TextButton(onClick = onAction, Modifier.offset(x = (-12).dp), contentPadding = PaddingValues(horizontal = 12.dp)) { Text(action) }
      }
    }),
    leadingContent = { Icon(Icons.Warning, contentDescription = null, tint = colours.error) },
    colors = ListItemDefaults.colors(containerColor = Color.Transparent),
  ) { Text(title) }
}

/** A line that stands where a list has nothing to show. */
@Composable
internal fun Quiet(text: String) {
  Text(text, Modifier.padding(horizontal = EDGE, vertical = 16.dp), style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

/**
 * A time as the phone says it: "Today, 14:02", "Yesterday, 21:10", "3 days ago, 09:15", then the date. `inside`: it
 * stands in the middle of a line, where "today" has a small letter.
 */
@Composable
internal fun whenWords(t: Long, inside: Boolean = false): String {
  val context = LocalContext.current
  val day = DateUtils.getRelativeTimeSpanString(t, System.currentTimeMillis(), DateUtils.DAY_IN_MILLIS, DateUtils.FORMAT_ABBREV_MONTH).toString()
  val said = if (inside && day.none(Char::isDigit)) day.replaceFirstChar { it.lowercase() } else day
  return "$said, ${DateFormat.getTimeFormat(context).format(Date(t))}"
}

/** "12 answers", "3 questions from mock exams", or both. */
@Composable
internal fun standingWords(answers: Int, mocks: Int): String {
  val own = pluralStringResource(R.plurals.answers, answers, answers)
  val mock = pluralStringResource(R.plurals.mock_questions, mocks, mocks)
  return if (mocks == 0) own else if (answers == 0) mock else stringResource(R.string.and, own, mock)
}
