package dev.apcyprep.practice.settings

import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.Navigator
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.SettingsPart
import dev.apcyprep.practice.shell.wire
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
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Holds the phone's side of Settings (#710) to the fixtures that `settings.test.ts` makes and reads: one part for every
 * state of its pages, the sync folder's among them, and the intents its taps send.
 */
class SettingsTest {
  private val fixtures = File(System.getProperty("phone.fixtures")!!)
  private fun fixture(name: String) = File(fixtures, name).readText()

  /** As the app reads, but a field that `Contract.kt` does not know is a fault. */
  private val strict = Json { ignoreUnknownKeys = false }

  private fun said(element: JsonElement): Any? = when (element) {
    is JsonNull -> null
    is JsonObject -> element.mapValues { said(it.value) }
    is JsonArray -> element.map(::said)
    is JsonPrimitive -> if (element.isString) element.content else element.booleanOrNull ?: element.doubleOrNull
  }

  @Test
  fun `every state of Settings is read whole, and holds nothing the phone does not know`() {
    val states = strict.parseToJsonElement(fixture("settings.json")).jsonObject
    assertTrue(states.size > 40)
    for ((name, sent) in states) {
      val part = strict.decodeFromJsonElement(SettingsPart.serializer(), sent)
      assertEquals(name, said(sent), said(wire.encodeToJsonElement(SettingsPart.serializer(), part)))
      assertTrue(name, part.sync.lines.isNotEmpty())
    }
  }

  @Test
  fun `the fixture reaches every state of the sync folder that the page words`() {
    val states = strict.parseToJsonElement(fixture("settings.json")).jsonObject.values.map { strict.decodeFromJsonElement(SettingsPart.serializer(), it).sync }
    assertEquals(
      setOf("unsaved", "review", "checking", "off", "withdrawn", "missing", "ownStorage", "unwritten", "clock", "unsynced", "gap", "newer", "waiting", "lacks", "ready"),
      states.flatMap { sync -> sync.lines.map { it.state } }.toSet(),
    )
    assertEquals(setOf("holds", "inside", "above", "own", "unreadable"), states.mapNotNull { it.review?.kind }.toSet())
    assertEquals(setOf("opening", "choosing", "writing", "stopping", null), states.map { it.busy }.toSet())
    assertEquals(setOf("choose", "stop", "rename", null), states.map { it.failed }.toSet())
    assertEquals(setOf(true, false, null), states.map { it.wrote }.toSet())
    assertEquals(setOf("read-only", "no-space", "io"), states.flatMap { sync -> sync.lines.mapNotNull { it.cause } }.toSet())
  }

  @Test
  fun `every intent of Settings is written as the engine reads it`() {
    val sent: List<Intent> = listOf(
      Intent.At("sync", null, 5),
      Intent.At("read", null, 6),
      Intent.Placement("sat-rw"),
      Intent.Sync("choose"),
      Intent.Sync("accept"),
      Intent.Sync("stop"),
      Intent.Sync("write"),
      Intent.Sync("retry"),
      Intent.Rename("Pocket"),
      Intent.Star("sat-rw-boundaries", true),
      Intent.Unflag("x-fxtrainer-001"),
      Intent.Reset("all"),
      Intent.Reset("sat-rw-boundaries"),
      Intent.Read("sync"),
      Intent.Read("rust/12"),
      Intent.Read("licences"),
    )
    val written = wire.encodeToJsonElement(ListSerializer(Intent.serializer()), sent)
    assertEquals(said(strict.parseToJsonElement(fixture("intents-settings.json"))), said(written))
  }

  @Test
  fun `the pages under Settings are kept over a restart, what is read among them`() {
    var told = 0
    val nav = Navigator(null) { _, _ -> ++told }
    nav.go(Place.Settings)
    nav.go(Place.Sync)
    nav.go(Place.Read("rust/12", "serde"))
    nav.admit()
    val again = Navigator(nav.save()) { _, _ -> ++told }
    assertEquals(Place.Read("rust/12", "serde"), again.top)
    assertEquals(true, again.top.document)
    assertEquals("read", again.top.page)
    assertEquals(Place.Sync, again.below)
    assertEquals(listOf("sync", "packs", "stars", "flags", "reset", "licences"), listOf(Place.Sync, Place.Packs, Place.Stars, Place.Flags, Place.Reset, Place.Licences).map { it.page })
  }
}
