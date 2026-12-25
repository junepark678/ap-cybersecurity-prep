package dev.apcyprep.practice

import android.content.res.Configuration
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.widget.TextView
import android.window.OnBackInvokedDispatcher
import android.window.SystemOnBackInvokedCallbacks
import androidx.activity.OnBackPressedCallback
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.annotation.Keep
import androidx.core.graphics.Insets
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

/** The oldest system WebView the page is built for (scripts/build-app.mjs, `chrome111`). */
private const val MIN_WEBVIEW_MAJOR = 111

private const val IN_SET = "inSet"

/** The phone's side of the page. The other side is src/shell/trainer-android.ts (#543). */
class MainActivity : TauriActivity() {
  private var page: WebView? = null
  private var insets = Insets.NONE

  /** Whether the page is at a set, and whether it was when the system closed the app. */
  private var inSet = false
  private var wasInSet = false

  /** Back, while the page has somewhere to go back to. */
  private val back = object : OnBackPressedCallback(false) {
    override fun handleOnBackPressed() = tell("back()")
  }

  override fun onCreate(savedInstanceState: Bundle?) {
    // The page is light in either of the system's modes, so the bars' icons are dark in both.
    val bars = SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
    enableEdgeToEdge(bars, bars)
    wasInSet = savedInstanceState?.getBoolean(IN_SET) == true
    super.onCreate(savedInstanceState)
    leaveOnBack()
    ViewCompat.setOnApplyWindowInsetsListener(findViewById(android.R.id.content)) { view, all ->
      // The page ends where the keyboard begins, whatever this device's WebView does about keyboards itself.
      val keyboard = all.getInsets(WindowInsetsCompat.Type.ime()).bottom
      view.setPadding(0, 0, 0, keyboard)
      val taken = all.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
      insets = if (keyboard > 0) Insets.of(taken.left, taken.top, taken.right, 0) else taken
      tellInsets()
      WindowInsetsCompat.CONSUMED
    }
  }

  /**
   * Back at Start puts the app away, however it was opened. Left alone, Android finishes the activity unless it was
   * opened from the home screen, and Tauri then ends the process under the web view's running threads.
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
    page = webView
    // The page scales its own type, and with it the room around the words, which the web view would leave as it is.
    webView.settings.textZoom = 100
    webView.addJavascriptInterface(Phone(), "TrainerPhone")
  }

  override fun onConfigurationChanged(newConfig: Configuration) {
    super.onConfigurationChanged(newConfig)
    tell("text(${newConfig.fontScale})")
  }

  override fun onSaveInstanceState(outState: Bundle) {
    super.onSaveInstanceState(outState)
    outState.putBoolean(IN_SET, inSet)
  }

  private fun tell(call: String) {
    page?.evaluateJavascript("window.trainerPhone?.$call", null)
  }

  private fun tellInsets() {
    val density = resources.displayMetrics.density
    tell(listOf(insets.top, insets.right, insets.bottom, insets.left).joinToString(prefix = "insets(", postfix = ")") { (it / density).toString() })
  }

  /** `window.TrainerPhone`. Its calls arrive on a thread of the web view's. */
  @Keep
  private inner class Phone {
    @JavascriptInterface
    fun inSet() = wasInSet

    @JavascriptInterface
    fun at(canGoBack: Boolean, set: Boolean) = runOnUiThread {
      inSet = set
      back.isEnabled = canGoBack
      // Added once the page is there, which is after Tauri's own callback: the last one added is asked first.
      if (!joined) onBackPressedDispatcher.addCallback(this@MainActivity, back)
      joined = true
      tellInsets()
      tell("text(${resources.configuration.fontScale})")
    }

    /** For the time a cold start takes: Android logs it as "Fully drawn". */
    @JavascriptInterface
    fun ready() = runOnUiThread { reportFullyDrawn() }

    @JavascriptInterface
    fun leave() = runOnUiThread { moveTaskToBack(true) }
  }

  private var joined = false

  // Wry attaches the web view through this call. An old system WebView would
  // draw a blank page, so say why in a native view instead.
  override fun setContentView(view: View?) {
    super.setContentView(outdatedWebViewNotice() ?: view)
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
