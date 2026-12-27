package dev.apcyprep.practice.settings

import android.text.format.DateFormat
import androidx.compose.animation.Crossfade
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Intent
import dev.apcyprep.practice.shell.PackRow
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.SettingsPart
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.ui.DocumentPage
import dev.apcyprep.practice.ui.Icons
import dev.apcyprep.practice.ui.SubPage
import java.util.Date

// The pages behind the rows of Settings (#710): each is a list, and says nothing about itself.

/** A page under Settings whose list may be long: only the rows on screen are made. */
@Composable
private fun ListPage(shell: Shell, title: String, content: LazyListScope.() -> Unit) {
  SubPage(shell, title) { padding ->
    // The sides too: on its side the phone has its camera there, or the system's buttons.
    val direction = LocalLayoutDirection.current
    LazyColumn(
      Modifier.fillMaxSize(),
      contentPadding = PaddingValues(
        start = padding.calculateStartPadding(direction), top = padding.calculateTopPadding(),
        end = padding.calculateEndPadding(direction), bottom = padding.calculateBottomPadding() + 24.dp,
      ),
      content = content,
    )
  }
}

/** The packs that were dropped into the sync folder: those that did not load and why, those on their way, those in use. */
@Composable
fun PacksPage(shell: Shell) {
  val part = shell.parts.settings
  SubPageOf(shell, stringResource(R.string.packs)) {
    if (part == null) return@SubPageOf
    val packs = part.packs
    // Without a folder that can be read there are no packs to know of: the way to it stands in their place.
    val trouble = part.sync.lines.firstOrNull()?.takeIf { it.state in NOT_READY && it.state != "checking" }
    if (trouble != null) SettingRow(stringResource(R.string.sync), value = trouble.short(), onClick = { shell.nav.go(Place.Sync) })
    else if (packs.isEmpty() && part.sync.lines.firstOrNull()?.state != "checking") Quiet(stringResource(R.string.packs_none))
    val refused = packs.filter(PackRow::isRefused)
    val arriving = packs.filter { it.arriving }
    val loaded = packs.filter { it.questions != null }
    if (refused.isNotEmpty()) {
      Group(stringResource(R.string.packs_refused))
      for (pack in refused) SettingRow(
        stringResource(R.string.pack_file, pack.name),
        value = pack.reason ?: stringResource(
          when (pack.refused) {
            "size" -> R.string.pack_too_big
            "count" -> R.string.pack_over_count
            "unfinished" -> R.string.pack_cut_short
            else -> R.string.pack_unreadable
          },
        ),
      )
    }
    if (arriving.isNotEmpty()) {
      Group(stringResource(R.string.packs_arriving))
      for (pack in arriving) SettingRow(stringResource(R.string.pack_file, pack.name), value = stringResource(R.string.pack_waits))
    }
    if (loaded.isNotEmpty()) {
      Group(stringResource(R.string.packs_loaded))
      for (pack in loaded) SettingRow(stringResource(R.string.pack_file, pack.name), value = pluralStringResource(R.plurals.questions, pack.questions ?: 0, pack.questions ?: 0))
    }
  }
}

/** The skills of the programs in use, by unit, each with its star. Among skills that are new, the starred come first. */
@Composable
fun StarsPage(shell: Shell) {
  val units = shell.parts.settings?.starred
  ListPage(shell, stringResource(R.string.starred_skills)) {
    if (units == null) return@ListPage
    val several = units.map { it.program.id }.distinct().size > 1
    for (unit in units) {
      item(key = "unit ${unit.id}", contentType = "unit") { Group(if (several) "${unit.title} · ${unit.program.title}" else unit.title) }
      items(unit.skills, key = { it.id }, contentType = { "skill" }) { skill ->
        StarRow(skill) { shell.send(Intent.Star(skill.id, it)) }
      }
    }
  }
}

@Composable
private fun StarRow(skill: SettingsPart.Star, onStar: (Boolean) -> Unit) {
  // From the tap on, before the engine has saved it.
  var on by remember(skill.on) { mutableStateOf(skill.on) }
  val colours = MaterialTheme.colorScheme
  SettingRow(
    skill.title,
    modifier = Modifier.toggleable(on, role = Role.Checkbox) {
      on = it
      onStar(it)
    },
    toggles = true,
    trailing = {
      Crossfade(on, label = "star") { lit -> Icon(if (lit) Icons.Star else Icons.StarOutline, contentDescription = null, tint = if (lit) colours.primary else colours.onSurfaceVariant) }
    },
  )
}

/** The questions that were flagged and are not asked again, the latest first, each with the way to take its flag back. */
@Composable
fun FlagsPage(shell: Shell) {
  val flagged = shell.parts.settings?.flagged
  val context = LocalContext.current
  ListPage(shell, stringResource(R.string.flagged_questions)) {
    if (flagged == null) return@ListPage
    if (flagged.isEmpty()) item { Quiet(stringResource(R.string.flags_none)) }
    items(flagged, key = { it.item }) { flag ->
      val reason = stringResource(
        when (flag.reason) {
          "wrong" -> R.string.flag_wrong
          "unclear" -> R.string.flag_unclear
          else -> R.string.flag_hide
        },
      )
      SettingRow(
        flag.skill, Modifier.animateItem(), value = stringResource(R.string.flagged_on, reason, DateFormat.getMediumDateFormat(context).format(Date(flag.at))),
        trailing = { IconButton(onClick = { shell.send(Intent.Unflag(flag.item)) }) { Icon(Icons.Close, stringResource(R.string.unflag)) } },
      )
    }
  }
}

/**
 * Reset: everything, or one skill. Each asks first and says what stops counting: a reset reaches every device that is
 * synced with and cannot be taken back.
 */
@Composable
fun ResetPage(shell: Shell) {
  val reset = shell.parts.settings?.reset
  // `all`, or the id of the skill that is asked about.
  var asking by rememberSaveable { mutableStateOf<String?>(null) }
  ListPage(shell, stringResource(R.string.reset_progress)) {
    if (reset == null) return@ListPage
    if (reset.all.answers + reset.all.mocks == 0) {
      item { Quiet(stringResource(R.string.reset_none)) }
      return@ListPage
    }
    item(key = "all") { SettingRow(stringResource(R.string.everything), value = standingWords(reset.all.answers, reset.all.mocks), onClick = { asking = "all" }) }
    if (reset.skills.isNotEmpty()) item(key = "one") { Group(stringResource(R.string.one_skill)) }
    items(reset.skills, key = { "skill ${it.id}" }) { skill ->
      SettingRow(skill.title, Modifier.animateItem(), value = standingWords(skill.answers, skill.mocks), onClick = { asking = skill.id })
    }
  }
  val scope = asking ?: return
  val skill = reset?.skills?.firstOrNull { it.id == scope }
  val answers = if (scope == "all") reset?.all?.answers else skill?.answers
  val mocks = if (scope == "all") reset?.all?.mocks else skill?.mocks
  // What was asked about is gone, as when another device reset it meanwhile.
  if (answers == null || mocks == null) {
    SideEffect { asking = null }
    return
  }
  AlertDialog(
    onDismissRequest = { asking = null },
    title = { Text(if (skill == null) stringResource(R.string.reset_ask_all) else stringResource(R.string.reset_ask, skill.title)) },
    text = {
      // Other devices are named only while there is a folder that reaches them.
      val synced = shell.parts.settings?.sync?.state != "off"
      val words = if (skill == null) { if (synced) R.string.reset_will_all else R.string.reset_here_all } else if (synced) R.string.reset_will_skill else R.string.reset_here_skill
      val will = stringResource(words, standingWords(answers, mocks))
      Text(if (mocks > 0) "$will ${stringResource(R.string.reset_mocks)}" else will)
    },
    confirmButton = {
      TextButton(onClick = {
        asking = null
        shell.send(Intent.Reset(scope))
      }) { Text(stringResource(R.string.reset), color = MaterialTheme.colorScheme.error) }
    },
    dismissButton = { TextButton(onClick = { asking = null }) { Text(stringResource(android.R.string.cancel)) } },
  )
}

/** Every package in the app, with the name of its licence. A tap opens the text. */
@Composable
fun LicencesPage(shell: Shell) {
  val licences = shell.parts.settings?.licences
  ListPage(shell, stringResource(R.string.licences)) {
    if (licences == null) return@ListPage
    if (licences.failed) item {
      Fault(stringResource(R.string.licences_failed), null, stringResource(R.string.try_again)) { shell.send(Intent.Read("licences")) }
    }
    for (group in licences.groups) {
      item(key = "group ${group.id}", contentType = "group") {
        Group(
          stringResource(
            when (group.id) {
              "web" -> R.string.licences_web
              "fonts" -> R.string.licences_fonts
              "rust" -> R.string.licences_rust
              else -> R.string.licences_java
            },
          ),
        )
      }
      items(group.packages, key = { it.key }, contentType = { "package" }) { found ->
        SettingRow("${found.name} ${found.version}", value = found.licence, onClick = {
          shell.send(Intent.Read(found.key))
          shell.nav.go(Place.Read(found.key, found.name))
        })
      }
    }
  }
}

/** Something to read, which the engine draws as the document: how sync is set up, or the text of a licence. */
@Composable
fun ReadPage(shell: Shell, place: Place.Read) {
  // Said again when the system brings the app back at this page: the engine then knows only where it is.
  LaunchedEffect(place.what) { shell.send(Intent.Read(place.what)) }
  DocumentPage(shell, place.title ?: stringResource(R.string.how_to_set_up), ofPage = true)
}
