package dev.apcyprep.practice.ui

import androidx.compose.animation.core.Animatable
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialShapes
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.toPath
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Matrix
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.graphics.shapes.Morph
import androidx.graphics.shapes.RoundedPolygon
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Band

/** The words for a strength, which the shape alone does not say to a screen reader. */
@Composable
fun Band.words(): String = stringResource(
  when (this) {
    Band.NEW -> R.string.band_new
    Band.SHAKY -> R.string.band_shaky
    Band.BUILDING -> R.string.band_building
    Band.SOLID -> R.string.band_solid
  },
)

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
private fun Band.polygon(): RoundedPolygon = when (this) {
  Band.NEW, Band.SOLID -> MaterialShapes.Circle
  Band.SHAKY -> MaterialShapes.SoftBurst
  Band.BUILDING -> MaterialShapes.Clover4Leaf
}

/** How many dashes the ring of a new skill has. */
private const val RING_DASHES = 8

/** The ways from one shape to another, made once: a grid draws over a hundred marks. Read and written while composing only. */
private val morphs = HashMap<Pair<Band, Band>, Morph>()

/**
 * A skill's strength as a shape, never as colour alone: a dashed ring (new), a burst (shaky), a four-leaf shape
 * (building), a full circle (solid). The ring is dashed so that it is not read as a box to tick. When the strength
 * changes while the mark is on screen, one shape turns into the other.
 */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
fun StrengthMark(band: Band, modifier: Modifier = Modifier, size: Dp = 24.dp, tint: Color? = null) {
  var from by remember { mutableStateOf(band) }
  val turn = remember { Animatable(1f) }
  LaunchedEffect(band) {
    if (band == from) return@LaunchedEffect
    turn.snapTo(0f)
    turn.animateTo(1f)
    from = band
  }
  val colours = MaterialTheme.colorScheme
  val colour = tint ?: when (band) {
    Band.NEW -> colours.outline
    Band.SHAKY -> colours.error
    Band.BUILDING -> colours.tertiary
    Band.SOLID -> colours.primary
  }
  val morph = remember(from, band) { morphs.getOrPut(from to band) { Morph(from.polygon(), band.polygon()) } }
  val path = remember { Path() }
  val words = band.words()
  Canvas(modifier.size(size).semantics { contentDescription = words }) {
    val side = this.size.minDimension
    morph.toPath(turn.value, path)
    // The shapes fill a square of one by one. The ring keeps its line inside the mark.
    val line = side / 10
    val inset = if (band == Band.NEW) line / 2 else 0f
    path.transform(Matrix().apply { translate(inset, inset); scale(side - 2 * inset, side - 2 * inset) })
    if (band == Band.NEW) {
      // Eight dashes around, each a little longer than the gap after it.
      val step = Math.PI.toFloat() * (side - 2 * inset) / RING_DASHES
      drawPath(path, colour, style = Stroke(line, pathEffect = PathEffect.dashPathEffect(floatArrayOf(step * 0.6f, step * 0.4f), step * 0.3f)))
    } else drawPath(path, colour)
  }
}

/** The title of a part of a page: a label, 14sp, in the quiet colour. */
@Composable
fun SectionTitle(text: String, modifier: Modifier = Modifier) {
  Text(
    text, modifier.padding(top = 20.dp, bottom = 8.dp).semantics { heading() },
    style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
  )
}

/**
 * A row of a list: 56dp with one line, 72dp with two, and at least that with large text. `leading` and `trailing` are a
 * mark, a number or a control. With `onClick` the whole row is the touch area. `edge` is the room at both sides inside
 * that area, for a row as wide as the window. The title has at most so many `lines`.
 */
@Composable
fun ListRow(
  title: String, modifier: Modifier = Modifier, support: String? = null, onClick: (() -> Unit)? = null,
  leading: (@Composable RowScope.() -> Unit)? = null, trailing: (@Composable RowScope.() -> Unit)? = null,
  edge: Dp = 0.dp, lines: Int = 2,
) {
  Row(
    modifier.fillMaxWidth().then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
      .heightIn(min = if (support == null) 56.dp else 72.dp).padding(horizontal = edge, vertical = 8.dp),
    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp),
  ) {
    leading?.invoke(this)
    Column(Modifier.weight(1f)) {
      Text(title, style = MaterialTheme.typography.bodyLarge, maxLines = lines, overflow = TextOverflow.Ellipsis)
      if (support != null) Text(support, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
    trailing?.invoke(this)
  }
}
