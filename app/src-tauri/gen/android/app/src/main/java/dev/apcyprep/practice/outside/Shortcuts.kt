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
    // One label, of about ten letters: a longer one is cut. No long label beside it: the launcher's list under the icon
    // takes that one where it has one, and cuts it as well ("Reading and Wri…").
    fun shortcut(id: String, label: String, icon: Int, entry: Entry, rank: Int) = ShortcutInfo.Builder(context, id)
      .setShortLabel(label).setIcon(Icon.createWithResource(context, icon)).setIntent(entry.intent(context)).setRank(rank).build()
    val all = if (told == null) emptyList() else buildList {
      add(shortcut("next", context.getString(R.string.next_up), R.drawable.shortcut_start, Entry.Start, size))
      for (program in told.practice.programs.take(PROGRAMS)) {
        add(shortcut("program-${program.id}", program.short, R.drawable.shortcut_start, Entry.Program(program.id), size))
      }
      add(shortcut("skills", context.getString(R.string.skills), R.drawable.shortcut_skills, Entry.Skills, size))
    }
    fun names(shortcuts: List<ShortcutInfo>) = shortcuts.sortedBy { it.rank }.map { Triple(it.id, it.shortLabel.toString(), it.longLabel?.toString()) }
    // Out of sight the system counts how often they are set, so only when they are others.
    // Replace old shortcuts without a destination extra once, even where the labels stayed the same.
    val old = manager.dynamicShortcuts
    if (names(old) != names(all) || old.any { it.intent?.extras == null }) manager.dynamicShortcuts = all
  }
}
