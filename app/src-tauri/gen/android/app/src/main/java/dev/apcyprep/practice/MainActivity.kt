package dev.apcyprep.practice

import android.content.Context
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.Choreographer
import android.view.Gravity
import android.view.View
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
import dev.apcyprep.practice.shell.PhoneApp
import dev.apcyprep.practice.shell.Place
import dev.apcyprep.practice.shell.Shell
import dev.apcyprep.practice.skill.SheetPage
import dev.apcyprep.practice.skill.SkillPage
import dev.apcyprep.practice.skills.SkillsPage
import dev.apcyprep.practice.summary.SummaryPage
import dev.apcyprep.practice.ui.Appearance
import dev.apcyprep.practice.ui.lookOf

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
  private lateinit var shell: Shell

  private val dark: Boolean
    get() = Appearance.dark(resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK == Configuration.UI_MODE_NIGHT_YES)

  // The theme that Settings chose, before the window is made.
  override fun attachBaseContext(base: Context) {
    Appearance.restore(base)
    super.attachBaseContext(base)
  }

  override fun onCreate(savedInstanceState: Bundle?) {
    bars(dark)
    // Before Tauri starts: it makes the web view as it does, and the shell takes it.
    shell = Shell(this, savedInstanceState, ::drawn)
    if (savedInstanceState == null) Entry.of(intent)?.let(shell::enter)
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

  /** Edge to edge, with the bars' icons in the colour that shows on the page. */
  private fun bars(dark: Boolean) {
    val style = if (dark) SystemBarStyle.dark(Color.TRANSPARENT) else SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
    enableEdgeToEdge(style, style)
    if (Build.VERSION.SDK_INT >= 29) window.isNavigationBarContrastEnforced = false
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
  override fun setContentView(view: View?) {
    if (view !is WebView) super.setContentView(view)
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
