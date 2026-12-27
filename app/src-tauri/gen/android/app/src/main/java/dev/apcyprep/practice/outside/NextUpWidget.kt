package dev.apcyprep.practice.outside

import android.app.AlarmManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.util.SizeF
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Band
import dev.apcyprep.practice.shell.Last

/** From this width in dp a widget one row high has room for the word on its button, unless the text is much enlarged. */
private const val WIDE = 270f
private const val NARROW = 180f

/** The title where the widget is two rows high, in sp. */
private const val LARGE = 22f

/** The height of a line of the card's title, which is set without the font's padding. */
private const val TIGHT = 1.18f

/**
 * The widget: the next skill with its strength, what is due, and Start (#711). It is drawn again after each answer
 * (`Outside.told`) and, with no engine, when a skill becomes due. The class keeps its name: placed widgets are bound to it.
 */
class NextUpWidget : AppWidgetProvider() {
  override fun onReceive(context: Context, intent: Intent) {
    if (intent.action == DUE) show(context) else super.onReceive(context, intent)
  }

  // Also after a restart of the phone and after an update of the app.
  override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) = show(context)

  override fun onAppWidgetOptionsChanged(context: Context, manager: AppWidgetManager, id: Int, options: Bundle) = show(context)

  override fun onDisabled(context: Context) = show(context)

  companion object {
    private const val DUE = "dev.apcyprep.practice.DUE"

    fun show(context: Context) {
      val manager = AppWidgetManager.getInstance(context) ?: return
      val alarms = context.getSystemService(AlarmManager::class.java)
      val due = PendingIntent.getBroadcast(context, 0, Intent(context, NextUpWidget::class.java).setAction(DUE), PendingIntent.FLAG_IMMUTABLE)
      val ids = manager.getAppWidgetIds(ComponentName(context, NextUpWidget::class.java))
      val told = Last.read(context)
      val now = System.currentTimeMillis()
      val change = told?.nextDue(now)
      // It wakes nothing: a widget is looked at while the phone is awake, and the alarm comes as soon as it is.
      if (ids.isEmpty() || change == null) alarms.cancel(due) else alarms.set(AlarmManager.RTC, change, due)
      val sizes = sizes(context, told, now)
      for (id in ids) manager.updateAppWidget(id, if (Build.VERSION.SDK_INT >= 31) RemoteViews(sizes) else {
        val options = manager.getAppWidgetOptions(id)
        val width = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH)
        val height = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT)
        sizes.filterKeys { it.width <= width && it.height <= height }.maxByOrNull { it.key.width * it.key.height }?.value ?: sizes.values.first()
      })
    }

    /** One layout for each size from which it fits, with the text as large as the system's setting makes it. */
    private fun sizes(context: Context, told: Last?, now: Long): Map<SizeF, RemoteViews> {
      fun line(sp: Float, room: Float = 1.35f) = room * TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, sp, context.resources.displayMetrics) / context.resources.displayMetrics.density
      return buildMap {
        // Of those that fit the launcher takes the nearest in size, so each height is there in both widths.
        for (width in listOf(NARROW, WIDE)) {
          for (lines in 1..2) {
            put(SizeF(width, 8 + lines * line(14f) + line(12f)), row(context, told, now, width == WIDE && line(14f) < 26, lines))
            put(SizeF(width, 76 + lines * line(16f, TIGHT) + line(14f)), card(context, told, now, lines))
          }
          if (Build.VERSION.SDK_INT >= 31) put(SizeF(width, 76 + 3 * line(LARGE, TIGHT) + line(14f)), card(context, told, now, 3).apply {
            setTextViewTextSize(R.id.title, TypedValue.COMPLEX_UNIT_SP, LARGE)
            setViewLayoutWidth(R.id.mark, 48f, TypedValue.COMPLEX_UNIT_DIP)
            setViewLayoutHeight(R.id.mark, 48f, TypedValue.COMPLEX_UNIT_DIP)
          })
        }
      }
    }

    private fun row(context: Context, told: Last?, now: Long, wide: Boolean, lines: Int) = views(context, R.layout.widget_row, told).apply {
      setInt(R.id.title, "setMaxLines", lines)
      say(R.id.support, told?.support(context, now))
      val start = told == null || told.practice.next != null
      setViewVisibility(R.id.start, if (start && wide) View.VISIBLE else View.GONE)
      setViewVisibility(R.id.play, if (start && !wide) View.VISIBLE else View.GONE)
    }

    private fun card(context: Context, told: Last?, now: Long, lines: Int) = views(context, R.layout.widget_card, told).apply {
      setInt(R.id.title, "setMaxLines", lines)
      say(R.id.support, told?.support(context, now))
    }

    /** What both layouts have: the skill with its mark, and where a tap leads. */
    private fun views(context: Context, layout: Int, told: Last?) = RemoteViews(context.packageName, layout).apply {
      val next = told?.practice?.next
      setTextViewText(R.id.title, next?.title ?: context.getString(if (told == null) R.string.app_name else R.string.nothing_to_ask))
      setViewVisibility(R.id.mark, if (next == null) View.GONE else View.VISIBLE)
      if (next != null) {
        val (mark, words) = when (next.band) {
          Band.NEW -> R.drawable.mark_new to R.string.band_new
          Band.SHAKY -> R.drawable.mark_shaky to R.string.band_shaky
          Band.BUILDING -> R.drawable.mark_building to R.string.band_building
          Band.SOLID -> R.drawable.mark_solid to R.string.band_solid
        }
        setImageViewResource(R.id.mark, mark)
        setContentDescription(R.id.mark, context.getString(words))
      }
      val app = Entry.app(context)
      // Before the first run is over Start opens the app, which begins with it.
      val start = if (told == null) app else Entry.Start.pending(context)
      setOnClickPendingIntent(android.R.id.background, app)
      setOnClickPendingIntent(R.id.start, start)
      if (layout == R.layout.widget_row) setOnClickPendingIntent(R.id.play, start)
      // Said both ways: the launcher draws over the views that it has, where Start may have gone before.
      setViewVisibility(R.id.start, if (told != null && next == null) View.GONE else View.VISIBLE)
    }

    private fun RemoteViews.say(id: Int, words: String?) {
      setViewVisibility(id, if (words.isNullOrEmpty()) View.GONE else View.VISIBLE)
      setTextViewText(id, words)
    }
  }
}
