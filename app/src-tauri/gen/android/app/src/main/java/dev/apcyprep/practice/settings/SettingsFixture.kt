package dev.apcyprep.practice.settings

import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.SettingsPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.wire
import kotlinx.serialization.builtins.MapSerializer
import kotlinx.serialization.builtins.serializer

/**
 * For a debug build that shows the fixture (docs/android-ui.md): the state `name` of `fixtures/settings.json` in the
 * place of the snapshot's Settings, with its page on screen. `sync-…` opens Sync, `packs…` the packs, and so on.
 *
 *     adb shell am start -n dev.apcyprep.practice/.MainActivity --ez fixture true --es settings sync-review-holds
 */
fun showSettingsFixture(shell: Shell, name: String, states: String) {
  val part = wire.decodeFromString(MapSerializer(String.serializer(), SettingsPart.serializer()), states)[name] ?: return
  shell.parts.settings = part
  val page = when (name.substringBefore('-')) {
    "sync" -> Place.Sync
    "packs" -> Place.Packs
    "stars" -> Place.Stars
    "flags" -> Place.Flags
    "reset" -> Place.Reset
    "licences" -> Place.Licences
    else -> null
  }
  shell.nav.open(listOfNotNull(Place.Practice, Place.Settings, page))
}
