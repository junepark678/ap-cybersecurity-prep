package dev.apcyprep.practice.skills

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.grid.rememberLazyGridState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SearchBarDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.layout
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.SkillsPart
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.StrengthMark
import dev.apcyprep.practice.ui.TabPage
import dev.apcyprep.practice.ui.words
import java.text.Normalizer

/** The edge of the page, and the gap between two tiles. */
private val EDGE = 16.dp
private val GAP = 8.dp

/** The least width of a tile at the usual size of text. Larger text gets wider tiles, and so fewer in a row. */
private const val TILE_DP = 144

/**
 * Skills (#708): every skill of the programs in use as a tile, by unit, with a search field in the bar and the programs
 * as chips. A tap opens a skill. A long press selects it, and the bar then holds the number and Practise: what is
 * selected is what is practised from then on, and closing the selection is all skills again. A unit's name takes the
 * whole unit. Reads `parts.skills`.
 */
@Composable
fun SkillsPage(shell: Shell) {
  val part = shell.parts.skills
  var query by rememberSaveable { mutableStateOf("") }
  var program by rememberSaveable { mutableStateOf<String?>(null) }
  // What the learner selected on this visit. Until then: what is practised now, as the engine says it.
  var own by remember { mutableStateOf<Set<String>?>(null) }
  val selected = own ?: part?.chosen?.toSet() ?: emptySet()
  val grid = rememberLazyGridState()

  /** In the order of the grid, as the engine names them. */
  fun ids(of: Set<String>): List<String> = part?.units.orEmpty().flatMap { it.skills }.map { it.id }.filter { it in of }

  /** Keeps the choice at once, so that the page can be left at any time. */
  fun choose(next: Set<String>) {
    own = next
    shell.send(Intent.Practise(null, ids(next)))
  }

  TabPage(shell, Place.Skills, topBar = {
    Bar(
      selected.size, raised = grid.canScrollBackward, query = query, onQuery = { query = it }, onClear = { choose(emptySet()) },
      onPractise = {
        shell.send(Intent.Practise(null, ids(selected), now = true))
        shell.nav.go(Place.Question)
      },
    )
  }) { padding ->
    if (part == null) return@TabPage
    val shown = remember(part, query, program) { part.units.filter { program == null || it.program == program }.mapNotNull { it.matching(query) } }
    val scale = LocalConfiguration.current.fontScale
    LazyVerticalGrid(
      columns = GridCells.Adaptive((TILE_DP * scale).dp), state = grid, modifier = Modifier.fillMaxSize().padding(padding),
      contentPadding = PaddingValues(start = EDGE, end = EDGE, bottom = 24.dp),
      horizontalArrangement = Arrangement.spacedBy(GAP), verticalArrangement = Arrangement.spacedBy(GAP),
    ) {
      if (part.programs.size > 1) item(key = "programs", span = { GridItemSpan(maxLineSpan) }, contentType = "programs") {
        Programs(part, program) { program = it }
      }
      if (shown.isEmpty()) item(key = "none", span = { GridItemSpan(maxLineSpan) }, contentType = "none") {
        Text(
          stringResource(if (query.isBlank()) R.string.nothing_to_ask else R.string.nothing_found), Modifier.fillMaxWidth().padding(top = 32.dp),
          color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center,
        )
      }
      for (unit in shown) {
        val open = unit.skills.filter { it.askable }.map { it.id }
        stickyHeader(key = "unit ${unit.id}", contentType = "unit") {
          UnitName(unit.title, selecting = selected.isNotEmpty(), whole = open.isNotEmpty() && selected.containsAll(open), enabled = open.isNotEmpty()) {
            choose(if (selected.containsAll(open)) selected - open.toSet() else selected + open)
          }
        }
        items(unit.skills, key = { it.id }, contentType = { "tile" }) { tile ->
          Tile(
            tile, on = tile.id in selected, selecting = selected.isNotEmpty(),
            onOpen = { shell.nav.go(Place.Skill(tile.id)) },
            onSelect = { if (tile.askable) choose(if (tile.id in selected) selected - tile.id else selected + tile.id) },
          )
        }
      }
    }
  }
}

/** A text as a search reads it: without accents, in lower case. */
private fun plain(text: String): String = Normalizer.normalize(text, Normalizer.Form.NFKD).replace(Regex("\\p{Mn}+"), "").lowercase()

/** The unit with the skills that hold every word of `query` in their name or in the unit's. Null when none does. */
private fun SkillsPart.Unit.matching(query: String): SkillsPart.Unit? {
  val words = plain(query).split(Regex("\\s+")).filter { it.isNotEmpty() }
  if (words.isEmpty()) return this
  val unit = plain(title)
  val found = skills.filter { skill -> plain(skill.title).let { name -> words.all { it in name || it in unit } } }
  return if (found.isEmpty()) null else copy(skills = found)
}

/** Lets what scrolls sideways reach the edges of the screen, through the padding of the grid. */
private fun Modifier.bleed(by: Dp): Modifier = layout { measurable, constraints ->
  val extra = 2 * by.roundToPx()
  val placeable = measurable.measure(constraints.copy(minWidth = constraints.maxWidth + extra, maxWidth = constraints.maxWidth + extra))
  layout(constraints.maxWidth, placeable.height) { placeable.place(-by.roundToPx(), 0) }
}

/** The top bar: the search field, or, while skills are selected, their number with Practise and the way out. */
@OptIn(ExperimentalMaterial3Api::class, ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun Bar(count: Int, raised: Boolean, query: String, onQuery: (String) -> Unit, onClear: () -> Unit, onPractise: () -> Unit) {
  val colours = MaterialTheme.colorScheme
  val selecting = count > 0
  val fill by animateColorAsState(if (selecting || raised) colours.surfaceContainer else colours.surface, label = "bar")
  val comes = MaterialTheme.motionScheme.defaultEffectsSpec<Float>()
  val goes = MaterialTheme.motionScheme.fastEffectsSpec<Float>()
  Surface(color = fill) {
    AnimatedContent(selecting, Modifier.statusBarsPadding(), label = "bar", transitionSpec = { fadeIn(comes) togetherWith fadeOut(goes) }) { select ->
      if (select) {
        // The number stays what it was while the bar goes away.
        var shown by remember { mutableStateOf(count) }
        if (count > 0) shown = count
        TopAppBar(
          title = { Text(pluralStringResource(R.plurals.selected, shown, shown)) },
          navigationIcon = { IconButton(onClick = onClear) { Icon(Icons.Close, stringResource(R.string.clear_selection)) } },
          actions = {
            Button(onClick = onPractise) { Text(stringResource(R.string.practise)) }
            Spacer(Modifier.width(12.dp))
          },
          colors = TopAppBarDefaults.topAppBarColors(containerColor = androidx.compose.ui.graphics.Color.Transparent),
          windowInsets = androidx.compose.foundation.layout.WindowInsets(0),
        )
      } else Search(query, onQuery)
    }
  }
}

/** Material's search field, which filters the grid under it as it is typed in. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Search(query: String, onQuery: (String) -> Unit) {
  val focus = LocalFocusManager.current
  Box(Modifier.fillMaxWidth().heightIn(min = 64.dp).padding(horizontal = EDGE, vertical = 4.dp), contentAlignment = Alignment.Center) {
    Surface(shape = SearchBarDefaults.inputFieldShape, color = MaterialTheme.colorScheme.surfaceContainerHigh) {
      SearchBarDefaults.InputField(
        query = query, onQueryChange = onQuery, onSearch = { focus.clearFocus() }, expanded = false, onExpandedChange = {},
        modifier = Modifier.fillMaxWidth(),
        placeholder = { Text(stringResource(R.string.search)) },
        leadingIcon = { Icon(Icons.Search, null) },
        trailingIcon = if (query.isEmpty()) null else {
          { IconButton(onClick = { onQuery("") }) { Icon(Icons.Close, stringResource(R.string.clear_search)) } }
        },
      )
    }
  }
}

/** The programs in use, one row that scrolls sideways. One of them, or all. */
@Composable
private fun Programs(part: SkillsPart, chosen: String?, onChoose: (String?) -> Unit) {
  Row(Modifier.bleed(EDGE).horizontalScroll(rememberScrollState()).padding(horizontal = EDGE), horizontalArrangement = Arrangement.spacedBy(GAP)) {
    FilterChip(selected = chosen == null, onClick = { onChoose(null) }, label = { Text(stringResource(R.string.all)) })
    for (program in part.programs) FilterChip(selected = chosen == program.id, onClick = { onChoose(program.id) }, label = { Text(program.title) })
  }
}

/**
 * The name of a unit, which stays at the top while its skills pass under it. A long press selects the whole unit, and
 * while skills are selected a tap does: the mark at its end then says whether all of it is.
 */
@Composable
private fun UnitName(title: String, selecting: Boolean, whole: Boolean, enabled: Boolean, onSelect: () -> Unit) {
  val colours = MaterialTheme.colorScheme
  val select = stringResource(R.string.select)
  Row(
    Modifier.fillMaxWidth().background(colours.surface).heightIn(min = 48.dp)
      .combinedClickable(enabled = enabled, onClickLabel = if (selecting) select else null, onLongClickLabel = select, onLongClick = onSelect, onClick = { if (selecting) onSelect() })
      .semantics { if (selecting) selected = whole }
      .padding(top = 16.dp, bottom = 4.dp),
    verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(12.dp),
  ) {
    Text(
      title, Modifier.weight(1f).semantics { heading() }, style = MaterialTheme.typography.titleSmall, color = colours.onSurfaceVariant,
      maxLines = 2, overflow = TextOverflow.Ellipsis,
    )
    if (selecting && enabled) Box(
      Modifier.size(20.dp).then(if (whole) Modifier.background(colours.primary, CircleShape) else Modifier.border(2.dp, colours.outline, CircleShape)),
      contentAlignment = Alignment.Center,
    ) { if (whole) Icon(Icons.Check, null, Modifier.size(14.dp), tint = colours.onPrimary) }
  }
}

/**
 * One skill: its strength as a shape, a dot when it is due, a star when it has one, and its name in three lines at
 * most. Selected, it takes the colour of what is chosen and its corners round off.
 */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun Tile(tile: SkillsPart.Tile, on: Boolean, selecting: Boolean, onOpen: () -> Unit, onSelect: () -> Unit) {
  val colours = MaterialTheme.colorScheme
  val corner by animateDpAsState(if (on) 28.dp else 16.dp, MaterialTheme.motionScheme.fastSpatialSpec(), label = "corner")
  val fill by animateColorAsState(if (on) colours.primaryContainer else colours.surfaceContainerHigh, MaterialTheme.motionScheme.fastEffectsSpec(), label = "fill")
  val shape = RoundedCornerShape(corner)
  val said = listOfNotNull(
    tile.title, tile.band.words(), if (tile.due) stringResource(R.string.due_now) else null, if (tile.star) stringResource(R.string.starred) else null,
  ).joinToString(", ")
  Column(
    Modifier.fillMaxWidth().heightIn(min = 84.dp).clip(shape).background(fill)
      .then(if (on) Modifier.border(2.dp, colours.primary, shape) else Modifier)
      .combinedClickable(
        onLongClickLabel = if (tile.askable) stringResource(R.string.select) else null,
        onLongClick = if (tile.askable) onSelect else null, onClick = if (selecting) onSelect else onOpen,
      )
      .semantics { if (selecting) selected = on }
      // While skills are selected, one that has no question to ask stands back.
      .alpha(if (selecting && !tile.askable) 0.38f else 1f)
      .padding(12.dp),
    verticalArrangement = Arrangement.SpaceBetween,
  ) {
    Row(Modifier.clearAndSetSemantics {}, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
      StrengthMark(tile.band, size = 20.dp)
      Spacer(Modifier.weight(1f))
      if (tile.star) Icon(Icons.Star, null, Modifier.size(16.dp), tint = if (on) colours.onPrimaryContainer else colours.onSurfaceVariant)
      if (tile.due) Box(Modifier.size(8.dp).background(if (on) colours.onPrimaryContainer else colours.primary, CircleShape))
    }
    Text(
      tile.title, Modifier.padding(top = 10.dp).semantics { contentDescription = said },
      style = MaterialTheme.typography.titleSmall, color = if (on) colours.onPrimaryContainer else colours.onSurface,
      maxLines = 3, overflow = TextOverflow.Ellipsis,
    )
  }
}
