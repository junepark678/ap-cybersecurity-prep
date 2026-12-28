package dev.apcyprep.practice.ui

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.displayCutout
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.systemBars
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onPlaced
import androidx.compose.ui.layout.positionInParent
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.LocalPlace
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import kotlin.math.roundToInt

private val TABS = listOf(
  Triple(Place.Practice, R.string.practice, Icons.Play),
  Triple(Place.Skills, R.string.skills, Icons.Grid),
  Triple(Place.Progress, R.string.progress, Icons.Chart),
)

/**
 * What a page keeps clear of at its edges: the bars of the system, and the camera in the display. A phone on its side
 * has the camera at one side and, with three buttons, their bar at the other: no bar and no list lies under either.
 */
val pageEdges: WindowInsets @Composable get() = WindowInsets.systemBars.union(WindowInsets.displayCutout)
/** The edges of a bar at the top of a page, also of one that a page lays out itself. */
val topEdges: WindowInsets @Composable get() = pageEdges.only(WindowInsetsSides.Horizontal + WindowInsetsSides.Top)
private val bottomEdges: WindowInsets @Composable get() = pageEdges.only(WindowInsetsSides.Horizontal + WindowInsetsSides.Bottom)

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
    topBar = { TopAppBar(title = { Text(title) }, actions = actions, windowInsets = topEdges, scrollBehavior = scroll) },
    bottomBar = { PageBar(shell, at) },
    contentWindowInsets = pageEdges,
    content = content,
  )
}

/** A top page whose top bar is its own, as a search field is, or the bar of a selection. The navigation bar is the same. */
@Composable
fun TabPage(shell: Shell, at: Place, topBar: @Composable () -> Unit, content: @Composable (PaddingValues) -> Unit) {
  Scaffold(modifier = Modifier.fillMaxSize(), topBar = topBar, bottomBar = { PageBar(shell, at) }, contentWindowInsets = pageEdges, content = content)
}

/** During a fade both scaffolds leave room for the same bar, measured first by the shell. Under a gesture
 * or another page each tab takes its own bar with it. */
@Composable
private fun PageBar(shell: Shell, at: Place) {
  if (shell.nav.sharedTab == null) TabBar(shell, at)
  else Spacer(Modifier.layout { _, constraints -> layout(constraints.maxWidth, shell.tabBarHeight) {} })
}

@Composable
internal fun TabBar(shell: Shell, at: Place, modifier: Modifier = Modifier) {
  NavigationBar(modifier = modifier, windowInsets = bottomEdges) {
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
 * Back with a `BackHandler` of its own. `note` is what stands with the name, as the number of a question or the time
 * that is left: beside it, or under it where the two would squeeze each other.
 */
@Composable
fun DocumentPage(
  shell: Shell, title: String, onBack: () -> Unit = { shell.nav.back() }, note: (@Composable RowScope.(under: Boolean) -> Unit)? = null,
  ofPage: Boolean = false, actions: @Composable RowScope.() -> Unit = {},
) {
  val colours = MaterialTheme.colorScheme
  val bar by animateColorAsState(if (shell.documentScrolled) colours.surfaceContainer else colours.surface, label = "bar")
  Column(Modifier.fillMaxSize()) {
    DocumentBar(title, bar, onBack, note, ofPage, actions)
    // The page's own ground: under a Back gesture the page is smaller than the window, and the document is over it.
    // It says where it begins in the page, which under a gesture is not where it is in the window.
    val place = LocalPlace.current
    Box(Modifier.weight(1f).fillMaxSize().background(colours.surface).onPlaced { shell.placed(place, it.positionInParent().y.roundToInt()) })
  }
}

/** The window is narrower than this, counted in the size of type that is set: a note then stands under the name. */
private const val NOTE_BESIDE_DP = 300

/**
 * The bar of a page with a document. Its name is that of a skill, which may be long: it has one size, that of a title
 * in a list and not of a page, and two lines before it is cut. Material's own bar has one line and a fixed height, so
 * this one is laid out here, with that bar's measures: 64dp at least, and as high as two lines need with large type.
 * `ofPage`: the name is that of a page of Settings, and has the size of the pages beside it.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DocumentBar(
  title: String, colour: Color, onBack: () -> Unit, note: (@Composable RowScope.(under: Boolean) -> Unit)?, ofPage: Boolean,
  actions: @Composable RowScope.() -> Unit,
) {
  val colours = MaterialTheme.colorScheme
  val configuration = LocalConfiguration.current
  val under = note != null && configuration.screenWidthDp / configuration.fontScale < NOTE_BESIDE_DP
  Surface(color = colour, contentColor = colours.onSurface) {
    Row(
      Modifier.fillMaxWidth().windowInsetsPadding(topEdges).heightIn(min = 64.dp).padding(horizontal = 4.dp),
      verticalAlignment = Alignment.CenterVertically,
    ) {
      IconButton(onClick = onBack) { Icon(Icons.Back, stringResource(R.string.back)) }
      Column(Modifier.weight(1f).padding(start = 4.dp, end = 8.dp, top = 8.dp, bottom = if (under) 0.dp else 8.dp)) {
        Text(title, style = if (ofPage) MaterialTheme.typography.titleLarge else MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
        if (under) CompositionLocalProvider(LocalContentColor provides colours.onSurfaceVariant) {
          Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) { note?.invoke(this, true) }
        }
      }
      CompositionLocalProvider(LocalContentColor provides colours.onSurfaceVariant) {
        if (!under) note?.invoke(this, false)
        actions()
      }
    }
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
        actions = actions, windowInsets = topEdges, scrollBehavior = scroll,
      )
    },
    contentWindowInsets = pageEdges,
    content = content,
  )
}

/** The name of a page beside Back, in the size of a page's title. One that does not fit, as with large type, is set smaller before it is cut. */
@Composable
private fun BarTitle(title: String) {
  Text(title, maxLines = 1, overflow = TextOverflow.Ellipsis, autoSize = TextAutoSize.StepBased(minFontSize = 14.sp, maxFontSize = 22.sp, stepSize = 1.sp))
}

/** What a page that is not built yet shows: nothing but its bars. */
@Composable
fun Stub(padding: PaddingValues) {
  Box(Modifier.fillMaxSize().padding(padding))
}
