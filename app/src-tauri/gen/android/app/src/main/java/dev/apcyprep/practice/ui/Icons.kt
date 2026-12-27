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
  val Star = icon("M12 2.6 14.5 9.1 21.5 9.5 16.1 13.9 17.9 20.7 12 16.9 6.1 20.7 7.9 13.9 2.5 9.5 9.5 9.1z")
  val StarOutline = icon(
    "M12 2.6 14.5 9.1 21.5 9.5 16.1 13.9 17.9 20.7 12 16.9 6.1 20.7 7.9 13.9 2.5 9.5 9.5 9.1z" +
      "M12 6 13.8 10.1 18.3 10.6 14.9 13.6 15.9 17.9 12 15.7 8.1 17.9 9.1 13.6 5.7 10.6 10.2 10.1z",
  )
  val Clock = icon("M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 2a8 8 0 1 1 0 16 8 8 0 0 1 0-16zm-1 3h2v4.6l3.2 3.2-1.4 1.4L11 12.4z")

  private fun icon(path: String, mirrored: Boolean = false): ImageVector =
    ImageVector.Builder(defaultWidth = 24.dp, defaultHeight = 24.dp, viewportWidth = 24f, viewportHeight = 24f, autoMirror = mirrored)
      .addPath(PathParser().parsePathString(path).toNodes(), pathFillType = PathFillType.EvenOdd, fill = SolidColor(Color.Black))
      .build()
}
