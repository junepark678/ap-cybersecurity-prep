package dev.apcyprep.practice.shell

import org.junit.Assert.assertEquals
import org.junit.Test

class BridgeTest {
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
