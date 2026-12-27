package dev.apcyprep.practice.outside

import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import dev.apcyprep.practice.R
import dev.apcyprep.practice.shell.Last
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZonedDateTime

private const val KEPT = "reminder"
private const val ON = "on"
private const val AT = "minute"
private const val ASKED = "asked"
private const val CHANNEL = "reminder"
private const val ID = 1
private const val REMIND = "dev.apcyprep.practice.REMIND"

/** Early in the evening, until another time is chosen. */
private const val USUAL = 19 * 60

/** The time of the next reminder: today's, or tomorrow's once that is past. */
fun nextReminder(now: ZonedDateTime, at: LocalTime): ZonedDateTime =
  now.with(at).let { if (it.isAfter(now)) it else now.plusDays(1).with(at) }

/** The daily reminder (#711), off until it is asked for. One inexact alarm at a time: each sets the one of the next day. */
object Reminder {
  private fun kept(context: Context) = context.getSharedPreferences(KEPT, Context.MODE_PRIVATE)
  private fun notifications(context: Context) = context.getSystemService(NotificationManager::class.java)

  fun at(context: Context): LocalTime = LocalTime.ofSecondOfDay(60L * kept(context).getInt(AT, USUAL))

  /** Whether the system lets the app notify. */
  fun allowed(context: Context): Boolean = notifications(context).areNotificationsEnabled()

  fun on(context: Context): Boolean = kept(context).getBoolean(ON, false) && allowed(context)

  /** Whether the permission was asked for before. The system asks twice at most, and then says no by itself. */
  fun asked(context: Context): Boolean = kept(context).getBoolean(ASKED, false)
  fun keepAsked(context: Context) = kept(context).edit().putBoolean(ASKED, true).apply()

  fun set(context: Context, on: Boolean, at: LocalTime) {
    kept(context).edit().putBoolean(ON, on).putInt(AT, at.toSecondOfDay() / 60).apply()
    context.packageManager.setComponentEnabledSetting(
      ComponentName(context, ReminderReceiver::class.java),
      if (on) PackageManager.COMPONENT_ENABLED_STATE_ENABLED else PackageManager.COMPONENT_ENABLED_STATE_DEFAULT, PackageManager.DONT_KILL_APP,
    )
    plan(context)
  }

  /** Sets the alarm of the next reminder, or takes it away. */
  fun plan(context: Context) {
    val alarms = context.getSystemService(AlarmManager::class.java)
    val remind = PendingIntent.getBroadcast(context, 0, Intent(context, ReminderReceiver::class.java).setAction(REMIND), PendingIntent.FLAG_IMMUTABLE)
    if (!kept(context).getBoolean(ON, false)) return alarms.cancel(remind)
    // Not exact, which would need a permission, but also while the phone lies still.
    alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, nextReminder(ZonedDateTime.now(), at(context)).toInstant().toEpochMilli(), remind)
  }

  /** Says what comes next, unless something was answered today or there is nothing to ask. */
  fun show(context: Context) {
    val told = Last.read(context) ?: return
    val next = told.practice.next ?: return
    if (told.practisedOn(LocalDate.now())) return
    val start = Entry.Start.pending(context)
    val manager = notifications(context)
    manager.createNotificationChannel(NotificationChannel(CHANNEL, context.getString(R.string.reminder), NotificationManager.IMPORTANCE_DEFAULT))
    manager.notify(ID, Notification.Builder(context, CHANNEL)
      .setSmallIcon(R.drawable.ic_reminder).setCategory(Notification.CATEGORY_REMINDER)
      .setContentTitle(next.title).setContentText(told.support(context, System.currentTimeMillis()))
      .setContentIntent(start).setAutoCancel(true)
      .addAction(Notification.Action.Builder(null, context.getString(R.string.start), start).build())
      .build())
  }

  /** The app is open: the reminder has done its work. */
  fun dismiss(context: Context) = notifications(context).cancel(ID)
}

/** Hears the reminder's alarm, and what makes the system forget it or moves the time of day. Switched off with the reminder. */
class ReminderReceiver : BroadcastReceiver() {
  override fun onReceive(context: Context, intent: Intent) {
    Reminder.plan(context)
    if (intent.action == REMIND) Reminder.show(context)
  }
}
