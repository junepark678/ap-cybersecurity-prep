package dev.apcyprep.practice.ui

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathFillType
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.unit.dp

/**
 * The app's icons, 24 by 24, drawn in the colour of what holds them. Material's icon library is not in the build.
 * The flags of an arc stand apart (`a2 2 0 1 0 0-4`): the parser does not read them run together.
 */
object Icons {
  val Back = icon("M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z", mirrored = true)
  val More = icon("M12 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4zm0 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm0 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4z")
  val Check = icon("M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z")
  val Close = icon("M19 6.4 17.6 5 12 10.6 6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12z")
  val Search = icon("M15.5 14h-.8l-.3-.3a6.5 6.5 0 1 0-.7.7l.3.3v.8l5 5 1.5-1.5zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z")
  val Play = icon("M8 5v14l11-7z")
  val Grid = icon("M4 4h7v7H4zm9 0h7v7h-7zM4 13h7v7H4zm9 0h7v7h-7z")
  val Chart = icon("M5 20V10h3.5v10zm5.3 0V4h3.4v16zm5.2 0v-7H19v7z")
  val Settings = icon(
    "M19.1 12.9a7 7 0 0 0 0-1.8l2-1.6-2-3.4-2.4 1a7 7 0 0 0-1.6-.9L14.8 3.7h-4l-.4 2.5a7 7 0 0 0-1.6.9l-2.4-1-2 3.4 2 1.6a7 7 0 0 0 0 1.8l-2 1.6 2 3.4 2.4-1c.5.4 1 .7 1.6.9l.4 2.5h4l.3-2.5a7 7 0 0 0 1.6-.9l2.4 1 2-3.4z" +
      "M12.8 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z",
  )
  val Next = icon("m9 6 6 6-6 6-1.4-1.4 4.6-4.6-4.6-4.6z", mirrored = true)
  // Settings (#710), and a skill's page and tile (#708).
  val Star = icon("m12 17.3 6.2 3.7-1.6-7 5.4-4.7-7.2-.6L12 2 9.2 8.6 2 9.2 7.5 14l-1.7 7z")
  val StarOutline = icon("m22 9.2-7.2-.6L12 2 9.2 8.6 2 9.2 7.5 14l-1.7 7 6.2-3.7 6.2 3.7-1.6-7zM12 15.4l-3.8 2.3 1-4.3-3.3-2.9 4.4-.4L12 6.1l1.7 4 4.4.4-3.3 2.9 1 4.3z")
  val Warning = icon("M1 21h22L12 2zm12-3h-2v-2h2zm0-4h-2v-4h2z")

  val Expand = icon("M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z")
  val Rising = icon("m16 6 2.3 2.3-4.9 4.9-4-4L2 16.6 3.4 18l6-6 4 4 6.3-6.3L22 12V6z", mirrored = true)
  val Falling = icon("m16 18 2.3-2.3-4.9-4.9-4 4L2 7.4 3.4 6l6 6 4-4 6.3 6.3L22 12v6z", mirrored = true)
  val Level = icon("m22 12-4-4v3H3v2h15v3z", mirrored = true)
  val Clock = icon("M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 2a8 8 0 1 1 0 16 8 8 0 0 1 0-16zm-1 3h2v4.6l3.2 3.2-1.4 1.4L11 12.4z")

  private fun icon(path: String, mirrored: Boolean = false): ImageVector =
    ImageVector.Builder(defaultWidth = 24.dp, defaultHeight = 24.dp, viewportWidth = 24f, viewportHeight = 24f, autoMirror = mirrored)
      .addPath(PathParser().parsePathString(path).toNodes(), pathFillType = PathFillType.EvenOdd, fill = SolidColor(Color.Black))
      .build()
}
