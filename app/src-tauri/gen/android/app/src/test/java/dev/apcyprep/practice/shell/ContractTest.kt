package dev.apcyprep.practice.shell

import java.io.File
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * Holds `Contract.kt` to the fixtures beside src/shell/phone/contract.ts, which that side's `contract.test.ts` reads
 * too. A field that one side has and the other does not fails here or there.
 */
class ContractTest {
  private val fixtures = File(System.getProperty("phone.fixtures")!!)
  private fun fixture(name: String) = File(fixtures, name).readText()

  /** As the app reads, but a field that `Contract.kt` does not know is a fault. */
  private val strict = Json { ignoreUnknownKeys = false }

  /** What a message says, however its numbers are written: 24 and 24.0 are one. */
  private fun said(element: JsonElement): Any? = when (element) {
    is JsonNull -> null
    is JsonObject -> element.mapValues { said(it.value) }
    is JsonArray -> element.map(::said)
    is JsonPrimitive -> if (element.isString) element.content else element.booleanOrNull ?: element.doubleOrNull
  }

  @Test
  fun `every part of the engine's snapshot is read, and holds nothing the phone does not know`() {
    val parts = Parts()
    parts.take(fixture("snapshot.json"))
    val sent = strict.parseToJsonElement(fixture("snapshot.json")).jsonObject.getValue("parts").jsonObject
    assertEquals(setOf("practice", "question", "summary", "skills", "skill", "progress", "settings", "onboarding", "level", "document"), sent.keys)
    fun <T> whole(name: String, serializer: kotlinx.serialization.KSerializer<T>, read: T?) {
      assertNotNull(name, read)
      // Read strictly, and written again, it is what was sent: nothing was passed over or filled in.
      val element = sent.getValue(name)
      assertEquals(name, said(element), said(wire.encodeToJsonElement(serializer, strict.decodeFromJsonElement(serializer, element))))
    }
    whole("practice", PracticePart.serializer(), parts.practice)
    whole("question", QuestionPart.serializer(), parts.question)
    whole("summary", SummaryPart.serializer(), parts.summary)
    whole("skills", SkillsPart.serializer(), parts.skills)
    whole("skill", SkillPart.serializer(), parts.skill)
    whole("progress", ProgressPart.serializer(), parts.progress)
    whole("settings", SettingsPart.serializer(), parts.settings)
    whole("onboarding", OnboardingPart.serializer(), parts.onboarding)
    whole("level", LevelPart.serializer(), parts.level)
    whole("document", DocumentPart.serializer(), parts.document)
  }

  @Test
  fun `a snapshot changes the parts it holds, and null takes one away`() {
    val parts = Parts()
    parts.take(fixture("snapshot.json"))
    val skills = parts.skills
    parts.take("""{"v":1,"parts":{"question":null,"document":{"serial":9}}}""")
    assertNull(parts.question)
    assertEquals(9, parts.document?.serial)
    assertEquals(skills, parts.skills)
  }

  @Test
  fun `a snapshot of another version changes nothing`() {
    val parts = Parts()
    parts.take("""{"v":2,"parts":{"document":{"serial":9}}}""")
    assertNull(parts.document)
  }

  @Test
  fun `every intent is written as the engine reads it`() {
    val sent: List<Intent> = listOf(
      Intent.At("question", null, 3),
      Intent.At("skill", "sat-rw-boundaries", 4),
      Intent.At("sheet", "sat-rw-boundaries", 5, "comma-splice", over = true),
      Intent.Look(true, mapOf("primary" to "#ffb5a0", "surface" to "#1a110f"), Insets(0f, 0f, 24f, 0f)),
      Intent.Restored,
      Intent.Length(10),
      Intent.Start,
      Intent.StartIn("sat-math"),
      Intent.Retry,
      Intent.Practise(null, listOf("sat-rw-boundaries", "sat-rw-transitions")),
      Intent.Practise("sat-math", emptyList(), now = true),
      Intent.Drill("sat-rw-boundaries"),
      Intent.Focus("sat-rw-boundaries", 25),
      Intent.Focus("sat-rw-boundaries", null),
      Intent.Clock(false),
      Intent.Pass,
      Intent.Flag("unclear", true),
      Intent.Program("bc", false),
      Intent.Exam("sat-rw", "2027-03-13"),
      Intent.Exam("sat-math", null),
      Intent.Placement("sat-math"),
      Intent.Placement(null),
      Intent.Begin(listOf("sat-rw", "sat-math"), listOf(Intent.ExamDate("sat-rw", "2027-03-13")), true),
      Intent.Strikeout(true),
      Intent.Back("pull", 0.5f),
      Intent.Back("done", 1f),
      Intent.Back("stop", 0f),
    )
    val written = wire.encodeToJsonElement(ListSerializer(Intent.serializer()), sent)
    assertEquals(said(strict.parseToJsonElement(fixture("intents.json"))), said(written))
  }

  @Test
  fun `every signal is read`() {
    val read = strict.decodeFromString(ListSerializer(Signal.serializer()), fixture("signals.json"))
    assertEquals(
      listOf(
        Signal.Haptic("choose"), Signal.Haptic("right"), Signal.Haptic("wrong"), Signal.Haptic("key"), Signal.Drawn, Signal.Leave, Signal.Begun, Signal.Placed, Signal.Ended,
        Signal.Fault("open"), Signal.Fault("start"), Signal.Fault("save"), Signal.Open("question"),
      ),
      read,
    )
  }

  @Test
  fun `a sheet says whether it is read over a question, also after the system had closed the app`() {
    val told = mutableListOf<Pair<Place, Boolean>>()
    val sheet = Place.Sheet("sat-rw-boundaries")
    val nav = Navigator(null) { place, over -> told += place to over; told.size }
    nav.go(Place.Question)
    nav.admit()
    nav.go(sheet)
    nav.admit()
    assertEquals(listOf(Place.Practice to false, Place.Question to false, sheet to true), told)
    // The stack that the system kept says it again.
    told.clear()
    Navigator(nav.save()) { place, over -> told += place to over; told.size }
    assertEquals(listOf(sheet to true), told)
    // From the page of its skill it lies over no question, and neither does the question that Back leads to.
    told.clear()
    nav.back()
    nav.back()
    nav.go(Place.Skills)
    nav.go(Place.Skill("sat-rw-boundaries"))
    nav.go(sheet)
    assertEquals(listOf(Place.Question to false, Place.Practice to false, Place.Skills to false, Place.Skill("sat-rw-boundaries") to false, sheet to false), told)
  }

  @Test
  fun `the back stack is kept over a restart`() {
    var told = 0
    val nav = Navigator(null) { _, _ -> ++told }
    nav.go(Place.Skills)
    nav.go(Place.Settings)
    val again = Navigator(nav.save()) { _, _ -> ++told }
    assertEquals(Place.Settings, again.top)
    assertEquals(Place.Skills, again.below)
    assertEquals(true, again.back())
    assertEquals(true, again.back())
    assertEquals(Place.Practice, again.top)
    assertEquals(false, again.back())
  }

  @Test
  fun `the first run gives way to its question, over Practice, and the question to what was found`() {
    val nav = Navigator(null) { _, _ -> 1 }
    nav.open(listOf(Place.Onboarding))
    assertEquals(false, nav.canGoBack)
    assertEquals(Place.Onboarding, Navigator(nav.save()) { _, _ -> 1 }.top)
    nav.replace(Place.Question, under = listOf(Place.Practice))
    nav.admit()
    assertEquals(Place.Question to Place.Practice, nav.top to nav.below)
    nav.replace(Place.Level)
    assertEquals(Place.Level to Place.Practice, nav.top to nav.below)
    nav.back()
    assertEquals(false, nav.canGoBack)
  }

  @Test
  fun `a question that could not be started does not come, and one that is over goes back`() {
    val told = mutableListOf<Place>()
    val nav = Navigator(null) { place, _ -> told += place; told.size }
    // Start on Practice: the question's page waits for its document, and the engine says that there is none.
    nav.go(Place.Question)
    assertEquals(Place.Question, nav.awaited?.first)
    nav.leave()
    assertNull(nav.awaited)
    // Not after the wait either.
    nav.admit()
    assertEquals(Place.Practice, nav.top)
    assertEquals("the engine hears where the phone still is", Place.Practice, told.last())
    // The same from a page that is not a tab, and with a page that takes another's place.
    nav.go(Place.Skills)
    nav.go(Place.Skill("sat-rw-boundaries"))
    nav.replace(Place.Question)
    nav.leave()
    nav.admit()
    assertEquals(Place.Skill("sat-rw-boundaries") to Place.Skills, nav.top to nav.below)
    // A question that is on screen and ends with nothing to show.
    nav.go(Place.Question)
    nav.admit()
    assertEquals(Place.Question, nav.top)
    nav.leave()
    assertEquals(Place.Skill("sat-rw-boundaries"), nav.top)
    // Where no document is, there is nothing to leave.
    nav.leave()
    assertEquals(Place.Skill("sat-rw-boundaries"), nav.top)
  }

  @Test
  fun `a program has a short name for the launcher, and one that was kept before it had one has its title there`() {
    val told = wire.decodeFromString(PracticePart.Due.serializer(), """{"id":"sat-rw","title":"Reading and Writing","short":"Reading","due":2}""")
    assertEquals("Reading", told.short)
    val kept = wire.decodeFromString(PracticePart.Due.serializer(), """{"id":"sat-rw","title":"Reading and Writing","due":2}""")
    assertEquals("Reading and Writing", kept.short)
  }
}
