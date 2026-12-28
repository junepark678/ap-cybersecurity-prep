package dev.apcyprep.practice.shell

import androidx.compose.runtime.MonotonicFrameClock
import androidx.compose.ui.MotionDurationScale
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.yield
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class NavTest {
  private var serial = 0
  private val nav = Navigator(null) { _, _ -> ++serial }
  private val sheet = Place.Sheet("sat-rw-boundaries")
  private val noMotion = object : MotionDurationScale { override val scaleFactor = 0f }

  private fun frames(check: () -> Unit) = object : MonotonicFrameClock {
    private var now = 0L

    override suspend fun <R> withFrameNanos(onFrame: (Long) -> R): R {
      yield()
      check()
      now += 16_666_667
      return onFrame(now)
    }
  }

  private fun atRest(place: Place) {
    assertEquals(place, nav.top)
    assertEquals(place, nav.shown)
    assertNull(nav.toward)
    assertEquals(false, nav.gestured)
    assertEquals(0f, nav.pull.value)
    assertEquals(0f, nav.fraction.value)
  }

  @Test
  fun `taking Back back cannot end the arrow or tab move that follows it`() = runBlocking(frames {}) {
    for (from in listOf(Place.Question, Place.Skills)) {
      nav.open(if (from.tab) listOf(from) else listOf(Place.Practice, from))
      nav.peek(0.25f, false, 500f)
      val undo = launch(start = CoroutineStart.UNDISPATCHED) { nav.unpeek() }
      repeat(3) { yield() }
      if (from.tab) nav.go(Place.Progress) else nav.back()
      nav.settle()
      undo.join()
      atRest(if (from.tab) Place.Progress else Place.Practice)
    }
  }

  @Test
  fun `a second gesture can start from the other edge during the return`() = runBlocking(frames {}) {
    nav.open(listOf(Place.Skills))
    nav.peek(0.3f, false, 500f)
    val undo = launch(start = CoroutineStart.UNDISPATCHED) { nav.unpeek() }
    repeat(3) { yield() }
    nav.peek(0.2f, true, 600f)
    undo.join()
    assertEquals(true, nav.fromRight)
    assertEquals(0f, nav.drift)
    assertEquals(Place.Practice, nav.toward)
    nav.back()
    nav.settle()
    atRest(Place.Practice)
  }

  @Test
  fun `an outside entry interrupts a gesture without leaving it partly drawn`() = runBlocking(frames {}) {
    nav.open(listOf(Place.Skills))
    nav.peek(0.3f, false, 500f)
    nav.back()
    val back = launch(start = CoroutineStart.UNDISPATCHED) { nav.settle() }
    repeat(3) { yield() }
    nav.open(listOf(Place.Practice, Place.Question))
    back.cancel()
    back.join()
    atRest(Place.Question)
  }

  @Test
  fun `a tab tapped while Back finishes wins`() = runBlocking(frames {}) {
    nav.open(listOf(Place.Skills))
    nav.peek(0.3f, false, 500f)
    nav.back()
    val back = launch(start = CoroutineStart.UNDISPATCHED) { nav.settle() }
    repeat(3) { yield() }
    nav.go(Place.Progress)
    back.cancel()
    nav.settle()
    back.join()
    atRest(Place.Progress)
  }

  @Test
  fun `a fade shares one bar and a push takes the bar with its page`() {
    nav.go(Place.Skills)
    runBlocking(frames {
      assertEquals(Place.Skills, nav.sharedTab)
      assertNull(nav.documentOwner(serial))
    }) { nav.settle() }
    assertEquals(Place.Skills, nav.sharedTab)
    nav.go(Place.Skill(sheet.id))
    runBlocking(frames { assertNull(nav.sharedTab) }) { nav.settle() }
    assertNull(nav.sharedTab)
  }

  @Test
  fun `a live document takes input only at rest on its own page`() = runBlocking(frames {}) {
    nav.open(listOf(Place.Practice, Place.Question))
    val question = serial
    assertEquals(false, nav.documentActive(null))
    assertEquals(true, nav.documentActive(question))
    nav.peek(0.55f, false, 600f)
    assertEquals(false, nav.documentActive(question))
    nav.unpeek()
    assertEquals(true, nav.documentActive(question))
    nav.peek(0.55f, false, 600f)
    nav.back()
    nav.fraction.snapTo(185f / 300f)
    assertEquals(Place.Question, nav.documentOwner(question))
    assertEquals(false, nav.documentActive(question))
    nav.settle()
    assertEquals(false, nav.documentActive(question))
    nav.go(Place.Question)
    assertEquals(false, nav.documentActive(serial))
    nav.admit()
    nav.settle()
    assertEquals(false, nav.documentActive(question))
    assertEquals(true, nav.documentActive(serial))
  }

  @Test
  fun `Back keeps the departing document live until Practice covers it`() {
    nav.open(listOf(Place.Practice, Place.Question))
    val question = serial
    nav.back()
    runBlocking(frames {
      assertEquals(Place.Question, nav.documentOwner(question))
      assertNull(nav.documentOwner(serial))
    }) { nav.settle() }
    assertNull(nav.documentOwner(question))
  }

  @Test
  fun `a sheet admitted on timeout gets the web view only when its own serial arrives`() {
    nav.open(listOf(Place.Practice, Place.Question))
    val question = serial
    nav.go(sheet)
    nav.admit()
    runBlocking(frames {
      assertNull(nav.documentOwner(question))
      assertEquals(sheet, nav.documentOwner(serial))
    }) { nav.settle() }
    assertNull(nav.documentOwner(question))
    assertEquals(sheet, nav.documentOwner(serial))
  }

  @Test
  fun `an outside start changes the set before asking for a fresh question even over a question`() {
    val calls = mutableListOf<String>()
    val outside = Navigator(null) { place, _ -> calls += place.page; ++serial }
    for (from in listOf(Place.Practice, Place.Skills, sheet, Place.Question)) {
      outside.open(listOf(Place.Practice, Place.Skill(sheet.id), from))
      val old = serial
      calls.clear()
      outside.startQuestion { calls += "start" }
      assertEquals(listOf("start", "question"), calls)
      assertNull(outside.documentOwner(old))
      assertEquals(Place.Question, outside.documentOwner(serial))
      assertEquals(if (from == Place.Question) Place.Skill(sheet.id) else Place.Practice, outside.below)
    }
  }

  @Test
  fun `a shortcut and a return to the same question both need a fresh document`() {
    val stack = listOf(Place.Practice, Place.Question)
    nav.open(stack)
    assertNull(nav.documentOwner(null))
    val last = serial
    assertEquals(Place.Question, nav.documentOwner(last))
    nav.open(stack)
    assertNull(nav.documentOwner(last))
    assertEquals(Place.Question, nav.documentOwner(serial))
  }

  @Test
  fun `the sheet may be ready before it comes or still missing when it arrives`() = runBlocking(noMotion) {
    nav.open(listOf(Place.Practice, Place.Question))
    val question = serial
    nav.go(sheet)
    assertNull(nav.documentOwner(question))
    assertNull(nav.documentOwner(serial))
    nav.admit()
    assertNull(nav.documentOwner(serial))
    nav.settle()
    assertEquals(sheet, nav.shown)
    assertNull(nav.toward)
    assertNull(nav.documentOwner(question))
    assertEquals(sheet, nav.documentOwner(serial))
  }

  @Test
  fun `a gesture previews the question behind the sheet without giving it the web view`() = runBlocking {
    nav.open(listOf(Place.Practice, Place.Question, sheet))
    val old = serial
    nav.peek(0.4f, false, 400f)
    assertEquals(sheet, nav.documentOwner(old))
    nav.back()
    assertNull(nav.documentOwner(old))
    assertEquals(Place.Question, nav.documentOwner(serial))
  }

  @Test
  fun `native pages never own the web view even when the engine has acknowledged them`() = runBlocking {
    nav.open(listOf(Place.Skills))
    assertEquals(Place.Skills, nav.sharedTab)
    nav.peek(0.5f, true, 400f)
    assertNull(nav.sharedTab)
    assertNull(nav.documentOwner(serial))
    nav.back()
    assertNull(nav.documentOwner(serial))
  }
}
