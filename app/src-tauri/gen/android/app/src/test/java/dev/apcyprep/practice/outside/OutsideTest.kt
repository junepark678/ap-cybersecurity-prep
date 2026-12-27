package dev.apcyprep.practice.outside

import dev.apcyprep.practice.shell.Band
import dev.apcyprep.practice.shell.Last
import dev.apcyprep.practice.shell.PracticePart
import dev.apcyprep.practice.shell.ProgramRef
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZonedDateTime
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** What the widget and the reminder work out with no engine running (#711). */
class OutsideTest {
  private val zone = ZoneId.of("Europe/Berlin")
  private val today = LocalDate.of(2026, 12, 27)

  private fun told(answers: Int, dates: List<Long>) = Last(
    PracticePart(null, false, 0, PracticePart.Today(answers, 0), List(7) { false }, 6, emptyList(), dates), today.toEpochDay(),
  )

  @Test
  fun `what is due grows with the time, though nothing new is told`() {
    val told = told(3, listOf(0, 0, 1_000, 2_000))
    assertEquals(listOf(2, 3, 4), listOf(999L, 1_000L, 5_000L).map(told::due))
    assertEquals(listOf(1_000L, 2_000L), listOf(500L, 1_000L).map(told::nextDue))
    assertNull(told.nextDue(2_000))
  }

  @Test
  fun `what is due stands without the name of a program, which is named only when nothing is due`() {
    val next = PracticePart.Next("sat-rw-c-01", "Boundaries", Band.BUILDING, ProgramRef("sat-rw", "Reading and Writing"))
    val told = told(0, listOf(0, 0, 1_000)).let { it.copy(practice = it.practice.copy(next = next)) }
    val words = { count: Int -> "$count due" }
    // The count is of every program, so no program stands beside it.
    assertEquals("2 due", told.support(999, words))
    assertEquals("3 due", told.support(1_000, words))
    assertEquals("Reading and Writing", told(0, listOf(5_000)).let { it.copy(practice = it.practice.copy(next = next)) }.support(999, words))
    assertNull(told(0, listOf(5_000)).support(999, words))
  }

  @Test
  fun `the answers of a day count for that day alone`() {
    assertEquals(true, told(1, emptyList()).practisedOn(today))
    assertEquals(false, told(1, emptyList()).practisedOn(today.plusDays(1)))
    assertEquals(false, told(0, emptyList()).practisedOn(today))
  }

  @Test
  fun `the next reminder is today's until its time, and keeps to the clock on the wall`() {
    val evening = LocalTime.of(19, 0)
    fun after(day: LocalDate, hour: Int, minute: Int) = nextReminder(ZonedDateTime.of(day, LocalTime.of(hour, minute), zone), evening).toLocalDateTime()
    assertEquals(today.atTime(evening), after(today, 18, 59))
    assertEquals(today.plusDays(1).atTime(evening), after(today, 19, 0))
    // The night on which the clocks go forward has 23 hours.
    assertEquals(LocalDate.of(2027, 3, 28).atTime(evening), after(LocalDate.of(2027, 3, 27), 20, 0))
  }
}
