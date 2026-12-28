package dev.apcyprep.practice.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class BridgeTest {
  @Test
  fun `the engine's document waits for its visual frame and ignores late frames`() {
    val parts = Parts()
    val frames = mutableListOf<() -> Unit>()
    fun say(document: String) {
      parts.take("""{"v":1,"parts":{"document":$document}}""") { frames += it }
    }
    say("""{"serial":1}""")
    assertNull(parts.document)
    say("""{"serial":2}""")
    frames[0]()
    assertNull(parts.document)
    say("null")
    say("""{"serial":2}""")
    frames[1]()
    assertNull(parts.document)
    frames[2]()
    assertEquals(2, parts.document?.serial)
    say("null")
    assertNull(parts.document)
  }

  @Test
  fun `the four rows begin within the 200 dp band measured from the keys`() {
    val windowHeight = 2412
    val density = 2.625f
    val firstRow = 1820
    val keysBottom = (windowHeight - 30 * density).toInt()
    val band = (200 * density).toInt()

    val upper = gestureExclusionTop(firstRow, keysBottom, band, windowHeight)

    assertEquals(firstRow, upper)
    assertEquals(true, keysBottom - upper <= band)
  }
}
