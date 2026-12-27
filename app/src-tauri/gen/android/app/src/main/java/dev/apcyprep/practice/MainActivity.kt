package dev.apcyprep.practice

import android.content.Context
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.os.Process
import android.os.SystemClock
import android.view.Choreographer
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.webkit.WebView
import android.widget.TextView
import android.window.OnBackInvokedDispatcher
import android.window.SystemOnBackInvokedCallbacks
import androidx.activity.OnBackPressedCallback
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.platform.LocalConfiguration
import androidx.lifecycle.Lifecycle
import dev.apcyprep.practice.onboarding.LevelPage
import dev.apcyprep.practice.onboarding.OnboardingPage
import dev.apcyprep.practice.outside.Entry
import dev.apcyprep.practice.outside.Reminder
import dev.apcyprep.practice.practice.PracticePage
import dev.apcyprep.practice.progress.ProgressPage
import dev.apcyprep.practice.question.QuestionPage
import dev.apcyprep.practice.settings.FlagsPage
import dev.apcyprep.practice.settings.LicencesPage
import dev.apcyprep.practice.settings.PacksPage
import dev.apcyprep.practice.settings.ReadPage
import dev.apcyprep.practice.settings.ResetPage
import dev.apcyprep.practice.settings.SettingsPage
import dev.apcyprep.practice.settings.StarsPage
import dev.apcyprep.practice.settings.SyncPage
import dev.apcyprep.practice.settings.showSettingsFixture
import dev.apcyprep.practice.shell.EngineClient
import dev.apcyprep.practice.shell.PhoneApp
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.shell.savedStack
import dev.apcyprep.practice.skill.SheetPage
import dev.apcyprep.practice.skill.SkillPage
import dev.apcyprep.practice.skills.SkillsPage
import dev.apcyprep.practice.summary.SummaryPage
import dev.apcyprep.practice.ui.Appearance
import dev.apcyprep.practice.ui.lookOf
import java.lang.ref.WeakReference

/** With which pages the app starts again after the renderer of the web view was gone, and when that was said. */
private const val AGAIN = "again"
private const val AGAIN_AT = "againAt"
/** How long such a start is still that one: the system gives the same intent to a window it makes much later. */
private const val AGAIN_MS = 10_000L
/** Gone again so soon after such a start, the renderer does not stay up: the app ends, and does not start for ever. */
private const val AGAIN_LEAST_MS = 30_000L
/** What the app's own process may still be writing when the renderer is gone is given this long. */
private const val GONE_MS = 100L

/** The oldest system WebView the page is built for (scripts/build-app.mjs, `chrome111`). */
private const val MIN_WEBVIEW_MAJOR = 111

/** The page of each place. A new page is added here, and nowhere else in the shell. */
@Composable
private fun Page(shell: Shell, place: Place) {
  when (place) {
    Place.Practice -> PracticePage(shell)
    Place.Skills -> SkillsPage(shell)
    Place.Progress -> ProgressPage(shell)
    Place.Question -> QuestionPage(shell)
    Place.Summary -> SummaryPage(shell)
    is Place.Skill -> SkillPage(shell, place)
    is Place.Sheet -> SheetPage(shell, place)
    Place.Settings -> SettingsPage(shell)
    Place.Onboarding -> OnboardingPage(shell)
    Place.Level -> LevelPage(shell)
    Place.Sync -> SyncPage(shell)
    Place.Packs -> PacksPage(shell)
    Place.Stars -> StarsPage(shell)
    Place.Flags -> FlagsPage(shell)
    Place.Reset -> ResetPage(shell)
    Place.Licences -> LicencesPage(shell)
    is Place.Read -> ReadPage(shell, place)
  }
}

/**
 * The phone app's one window (#706). Its screens are native, in `PhoneApp`. Tauri's web view is the engine, and shows
 * the document of a page that has one. It is made once, by Tauri, and `Shell` keeps it. docs/android-ui.md has the rest.
 */
class MainActivity : TauriActivity() {
  companion object {
    /** The window on screen. Android makes another when it makes the activity again, as after a change of the system's bars. */
    private var live: WeakReference<MainActivity>? = null
    /** Whether the engine asked for the screen to stay on (#543). The window that comes after this one keeps to it. */
    private var awake = false

    /** On the main thread. */
    fun keepAwake(on: Boolean) {
      awake = on
      live?.get()?.held()
    }
  }

  private lateinit var shell: Shell

  /** When this window was made to start the app again after the renderer was gone. Null: it was not. */
  private var againAt: Long? = null

  private val dark: Boolean
    get() = Appearance.dark(resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK == Configuration.UI_MODE_NIGHT_YES)

  // The theme that Settings chose, before the window is made.
  override fun attachBaseContext(base: Context) {
    Appearance.restore(base)
    super.attachBaseContext(base)
  }

  override fun onCreate(savedInstanceState: Bundle?) {
    live = WeakReference(this)
    held()
    bars(dark)
    // Started again after the renderer was gone: on the pages it showed, as after the system has closed the app.
    val since = SystemClock.elapsedRealtime() - intent.getLongExtra(AGAIN_AT, Long.MIN_VALUE / 2)
    val again = if (savedInstanceState == null && since in 0..AGAIN_MS) intent.getStringExtra(AGAIN) else null
    if (again != null) againAt = SystemClock.elapsedRealtime()
    val state = savedInstanceState ?: again?.let(::savedStack)
    // Before Tauri starts: it makes the web view as it does, and the shell takes it.
    shell = Shell(this, state, ::drawn)
    if (state == null) Entry.of(intent)?.let(shell::enter)
    super.onCreate(savedInstanceState)
    leaveOnBack()
    // An old system WebView would draw nothing, so say why and show no screen that needs it.
    val notice = outdatedWebViewNotice()
    if (notice != null) return super.setContentView(notice)
    setContent {
      val dark = Appearance.dark(isSystemInDarkTheme())
      // Again with every change the activity takes itself, as the size of type: the window goes back to the icons
      // of its theme then, which are dark.
      val configuration = LocalConfiguration.current
      LaunchedEffect(dark, configuration) { bars(dark) }
      PhoneApp(shell, dark) { Page(shell, it) }
    }
    // To try the return after a long time away without the wait (docs/android-ui.md).
    if (BuildConfig.DEBUG) intent.getLongExtra("away", -1).takeIf { it >= 0 }?.let { shell.awayMs = it }
    if (BuildConfig.DEBUG && intent.getBooleanExtra("fixture", false)) {
      shell.showFixture(assets.open("snapshot.json").bufferedReader().use { it.readText() }, intent.getStringExtra("page"))
      // A state of Settings or of the sync folder, by its name in `settings.json`.
      intent.getStringExtra("settings")?.let { name -> showSettingsFixture(shell, name, assets.open("settings.json").bufferedReader().use { it.readText() }) }
    }
  }

  private fun held() {
    val flag = WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
    if (awake) window.addFlags(flag) else window.clearFlags(flag)
  }

  override fun onNewIntent(intent: Intent) {
    super.onNewIntent(intent)
    Entry.of(intent)?.let(shell::enter)
  }

  override fun onStart() {
    super.onStart()
    Reminder.dismiss(this)
  }

  override fun onStop() {
    super.onStop()
    shell.away()
  }

  // Not `onRestart`: what the app was opened with comes between the two, and leads where it says.
  override fun onResume() {
    super.onResume()
    shell.returned()
  }

  /**
   * Edge to edge, with the bars' icons in the colour that shows on the page. Under the three buttons of the system the
   * system draws its own ground, so that what scrolls there does not shine through them. The line of the gestures has
   * none, and the page goes on under it.
   */
  private fun bars(dark: Boolean) {
    val style = if (dark) SystemBarStyle.dark(Color.TRANSPARENT) else SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
    enableEdgeToEdge(style, style)
    if (Build.VERSION.SDK_INT >= 29) window.isNavigationBarContrastEnforced = true
  }

  /**
   * Back at Practice puts the app away, however it was opened. Left alone, Android finishes the activity unless it was
   * opened from the home screen, and Tauri then ends the process under the web view's running threads. While there is a
   * page to go back to, `PhoneApp` takes Back before this, as it was added later.
   */
  private fun leaveOnBack() {
    if (Build.VERSION.SDK_INT >= 36) {
      // The system's own, so that the gesture shows the home screen behind the app.
      onBackInvokedDispatcher.registerOnBackInvokedCallback(
        OnBackInvokedDispatcher.PRIORITY_DEFAULT,
        SystemOnBackInvokedCallbacks.moveTaskToBackCallback(this),
      )
    } else {
      onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
        override fun handleOnBackPressed() { moveTaskToBack(true) }
      })
    }
  }

  override fun onWebViewCreate(webView: WebView) {
    super.onWebViewCreate(webView)
    shell.attach(webView, lookOf(this, dark))
  }

  // Wry hands its web view over through this call. The shell has it already, and puts it where a document shows.
  // Wry has given it its client by now, which gets one in front of it for a renderer that is gone.
  override fun setContentView(view: View?) {
    if (view !is WebView) return super.setContentView(view)
    view.webViewClient = EngineClient(view.webViewClient, ::engineGone)
  }

  /**
   * The renderer of the web view is gone, and the engine with it: it crashed, or the system took it for its memory. A
   * web view can do nothing after that, and Tauri makes its one only once, so the app starts again. On screen it does so
   * at once, on the pages it showed: the engine puts the set back that was on the question page, with what was
   * entered, as after the system has closed the app. Out of sight the app only ends, and the system brings it back in
   * that same way when it is opened.
   */
  private fun engineGone() {
    val pages = shell.nav.save()
    window.decorView.postDelayed({
      val started = againAt
      val stays = started == null || SystemClock.elapsedRealtime() - started > AGAIN_LEAST_MS
      if (stays && lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) {
        startActivity(
          Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
            .putExtra(AGAIN, pages).putExtra(AGAIN_AT, SystemClock.elapsedRealtime()),
        )
      }
      Process.killProcess(Process.myPid())
    }, GONE_MS)
  }

  override fun onSaveInstanceState(outState: Bundle) {
    super.onSaveInstanceState(outState)
    shell.save(outState)
  }

  /** The first page can be used. Two frames on it is on screen, and Android logs the time as "Fully drawn". */
  private fun drawn() {
    val frames = Choreographer.getInstance()
    frames.postFrameCallback { frames.postFrameCallback { reportFullyDrawn() } }
  }

  private fun outdatedWebViewNotice(): View? {
    val version = WebView.getCurrentWebViewPackage()?.versionName
    val major = version?.substringBefore('.')?.toIntOrNull()
    if (major != null && major >= MIN_WEBVIEW_MAJOR) return null
    val padding = (32 * resources.displayMetrics.density).toInt()
    return TextView(this).apply {
      text = getString(R.string.webview_too_old, version ?: getString(R.string.webview_unknown), MIN_WEBVIEW_MAJOR)
      textSize = 18f
      gravity = Gravity.CENTER
      setPadding(padding, padding, padding, padding)
    }
  }
}
