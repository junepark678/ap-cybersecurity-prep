package dev.apcyprep.practice

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.webkit.WebView
import android.widget.TextView
import androidx.activity.addCallback
import androidx.activity.enableEdgeToEdge

/** The oldest system WebView the page is built for (scripts/build-app.mjs, `chrome111`). */
private const val MIN_WEBVIEW_MAJOR = 111

class MainActivity : TauriActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()
    super.onCreate(savedInstanceState)
    // Back puts the app away, however it was opened. Android does so itself only
    // for a launch from the home screen; otherwise it finishes the activity, and
    // Tauri then ends the process under the web view's running threads.
    onBackPressedDispatcher.addCallback(this) { moveTaskToBack(true) }
  }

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
