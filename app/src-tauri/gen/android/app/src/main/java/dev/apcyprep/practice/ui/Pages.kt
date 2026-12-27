package dev.apcyprep.practice.ui

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.LocalTextStyle
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.layout.onPlaced
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import kotlin.math.roundToInt

private val TABS = listOf(
  Triple(Place.Practice, R.string.practice, Icons.Play),
  Triple(Place.Skills, R.string.skills, Icons.Grid),
  Triple(Place.Progress, R.string.progress, Icons.Chart),
)

/**
 * One of the three top pages: its title in the top bar, the navigation bar under it, and `content` between them, which
 * scrolls by itself and takes the padding it is given: put a `verticalScroll` or a lazy list inside. Only the two bars
 * are fixed, and the top bar takes its other colour while content is under it.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TabPage(shell: Shell, at: Place, title: String, actions: @Composable RowScope.() -> Unit = {}, content: @Composable (PaddingValues) -> Unit) {
  val scroll = TopAppBarDefaults.pinnedScrollBehavior()
  Scaffold(
    modifier = Modifier.fillMaxSize().nestedScroll(scroll.nestedScrollConnection),
    topBar = { TopAppBar(title = { Text(title) }, actions = actions, scrollBehavior = scroll) },
    bottomBar = { TabBar(shell, at) },
    content = content,
  )
}

/** A top page whose top bar is its own, as a search field is, or the bar of a selection. The navigation bar is the same. */
@Composable
fun TabPage(shell: Shell, at: Place, topBar: @Composable () -> Unit, content: @Composable (PaddingValues) -> Unit) {
  Scaffold(modifier = Modifier.fillMaxSize(), topBar = topBar, bottomBar = { TabBar(shell, at) }, content = content)
}

@Composable
private fun TabBar(shell: Shell, at: Place) {
  NavigationBar {
    for ((place, name, icon) in TABS) NavigationBarItem(
      selected = place == at, onClick = { shell.nav.go(place) },
      icon = { Icon(icon, contentDescription = null) }, label = { Text(stringResource(name)) },
    )
  }
}

/**
 * A page that shows a document: a top bar with Back, and under it the web view down to the bottom of the window. The
 * document is what the engine draws for this place (docs/android-ui.md). Nothing else is fixed, and nothing native lies
 * over the document. `onBack` is the arrow of the bar, for a page that asks before it is left: it takes the system's
 * Back with a `BackHandler` of its own. `note`: a few words that belong to the name, beside it.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DocumentPage(shell: Shell, title: String, onBack: () -> Unit = { shell.nav.back() }, note: String? = null, actions: @Composable RowScope.() -> Unit = {}) {
  val colours = MaterialTheme.colorScheme
  val bar by animateColorAsState(if (shell.documentScrolled) colours.surfaceContainer else colours.surface, label = "bar")
  // At large type the name of a skill has little room in one line: it takes two, a note goes under it, and the bar is as high.
  val large = LocalConfiguration.current.fontScale > 1.3f
  Column(Modifier.fillMaxSize()) {
    TopAppBar(
      title = {
        if (large && note != null) Column { BarTitle(title, 2); BarNote(note) } else BarTitle(title, if (large) 2 else 1)
      },
      navigationIcon = { IconButton(onClick = onBack) { Icon(Icons.Back, stringResource(R.string.back)) } },
      actions = {
        if (!large && note != null) BarNote(note, Modifier.padding(start = 8.dp))
        actions()
      },
      expandedHeight = if (!large) TopAppBarDefaults.TopAppBarExpandedHeight else if (note != null) 120.dp else 88.dp,
      colors = TopAppBarDefaults.topAppBarColors(containerColor = bar),
    )
    Box(Modifier.weight(1f).fillMaxSize().onPlaced { shell.documentTop = it.positionInRoot().y.roundToInt() })
  }
}

/** A page opened over another, without a document: a top bar with Back, and `content` under it. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SubPage(shell: Shell, title: String, actions: @Composable RowScope.() -> Unit = {}, content: @Composable (PaddingValues) -> Unit) {
  val scroll = TopAppBarDefaults.pinnedScrollBehavior()
  Scaffold(
    modifier = Modifier.fillMaxSize().nestedScroll(scroll.nestedScrollConnection),
    topBar = {
      TopAppBar(
        title = { BarTitle(title) },
        navigationIcon = { IconButton(onClick = { shell.nav.back() }) { Icon(Icons.Back, stringResource(R.string.back)) } },
        actions = actions, scrollBehavior = scroll,
      )
    },
    content = content,
  )
}

/** The name of a page beside Back. A long one, as many skills have, is set smaller before it is cut. `lines`: how many it may take. */
@Composable
private fun BarTitle(title: String, lines: Int = 1) {
  Text(
    title, maxLines = lines, overflow = TextOverflow.Ellipsis, autoSize = TextAutoSize.StepBased(minFontSize = 14.sp, maxFontSize = 22.sp, stepSize = 1.sp),
    // Two lines stand close, as one name.
    style = if (lines > 1) LocalTextStyle.current.copy(lineHeight = 1.15.em) else LocalTextStyle.current,
  )
}

/** A few words that belong to the name of a document's page, as how far a level check is. */
@Composable
private fun BarNote(note: String, modifier: Modifier = Modifier) {
  Text(note, modifier, maxLines = 1, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

/** What a page that is not built yet shows: nothing but its bars. */
@Composable
fun Stub(padding: PaddingValues) {
  Box(Modifier.fillMaxSize().padding(padding))
}
