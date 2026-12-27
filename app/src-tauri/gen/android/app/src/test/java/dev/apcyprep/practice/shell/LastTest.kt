package dev.apcyprep.practice.shell

import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Test

/** What Practice shows from the part that was kept, before the engine has spoken (#706). */
class LastTest {
  // A Wednesday, with answers on Monday and on that day.
  private val day = LocalDate.of(2026, 12, 23)
  private val week = listOf(true, false, true, false, false, false, false)
  private val last = Last(PracticePart(null, false, 0, PracticePart.Today(4, 3), week, 2, emptyList()), day.toEpochDay())

  @Test
  fun `on the day it was kept the part is as it was`() {
    assertEquals(last.practice, last.on(day))
  }

  @Test
  fun `later in the week the days stay, and today has no answers yet`() {
    val friday = last.on(day.plusDays(2))
    assertEquals(PracticePart.Today(0, 0), friday.today)
    assertEquals(4, friday.weekday)
    assertEquals(week, friday.week)
  }

  @Test
  fun `in another week no day is marked`() {
    for (other in listOf(day.plusDays(5), day.minusDays(3), day.plusDays(400))) {
      val then = last.on(other)
      assertEquals(List(7) { false }, then.week)
      assertEquals(other.dayOfWeek.value - 1, then.weekday)
      assertEquals(0, then.today.answers)
    }
  }

  @Test
  fun `what is kept is read again, also by a version that knows a field less`() {
    val text = wire.encodeToString(Last.serializer(), last)
    assertEquals(last, wire.decodeFromString(Last.serializer(), text))
    assertEquals(last, wire.decodeFromString(Last.serializer(), text.replaceFirst("{", "{\"later\":[1,2],")))
  }
}
