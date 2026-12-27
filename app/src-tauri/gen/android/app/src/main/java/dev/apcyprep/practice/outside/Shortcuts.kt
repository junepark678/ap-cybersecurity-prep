package dev.apcyprep.practice.outside

import android.content.Context
import android.content.pm.ShortcutInfo
import android.content.pm.ShortcutManager
import android.graphics.drawable.Icon
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Last

/** A long press on the app's icon shows two programs at most: launchers have room for four or five shortcuts. */
private const val PROGRAMS = 2

/** The launcher's shortcuts: Next up, the programs in use, Skills. They are dynamic, so that they follow the programs. */
internal object Shortcuts {
  fun show(context: Context, told: Last?) {
    val manager = context.getSystemService(ShortcutManager::class.java) ?: return
    fun shortcut(id: String, label: String, icon: Int, entry: Entry, rank: Int) = ShortcutInfo.Builder(context, id)
      .setShortLabel(label).setIcon(Icon.createWithResource(context, icon)).setIntent(entry.intent(context)).setRank(rank).build()
    val all = if (told == null) emptyList() else buildList {
      add(shortcut("next", context.getString(R.string.next_up), R.drawable.shortcut_start, Entry.Start, size))
      for ((id, title) in told.practice.programs.take(PROGRAMS)) add(shortcut("program-$id", title, R.drawable.shortcut_start, Entry.Program(id), size))
      add(shortcut("skills", context.getString(R.string.skills), R.drawable.shortcut_skills, Entry.Skills, size))
    }
    fun names(shortcuts: List<ShortcutInfo>) = shortcuts.sortedBy { it.rank }.map { it.id to it.shortLabel.toString() }
    // Out of sight the system counts how often they are set, so only when they are others.
    if (names(manager.dynamicShortcuts) != names(all)) manager.dynamicShortcuts = all
  }
}
