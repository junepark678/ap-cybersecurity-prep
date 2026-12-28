package dev.apcyprep.practice.shell

import android.os.Handler
import android.os.Looper
import android.os.Build
import android.util.Log
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.graphics.Rect
import androidx.annotation.Keep
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import kotlinx.serialization.KSerializer
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** The first excluded pixel keeps the whole key row inside the 200 dp band ending at the keys' bottom. */
internal fun gestureExclusionTop(rowTop: Int, keysBottom: Int, band: Int, viewHeight: Int): Int =
  maxOf(rowTop, keysBottom - band).coerceIn(0, viewHeight)

/**
 * What the engine last said, part by part. Each is Compose state: a page that reads one is drawn again when it changes,
 * and only then. Null: the engine has not sent it, or took it away.
 */
class Parts {
  var practice by mutableStateOf<PracticePart?>(null)
  var question by mutableStateOf<QuestionPart?>(null)
  var summary by mutableStateOf<SummaryPart?>(null)
  var skills by mutableStateOf<SkillsPart?>(null)
  var skill by mutableStateOf<SkillPart?>(null)
  var progress by mutableStateOf<ProgressPart?>(null)
  var settings by mutableStateOf<SettingsPart?>(null)
  var onboarding by mutableStateOf<OnboardingPart?>(null)
  var level by mutableStateOf<LevelPart?>(null)
  var document by mutableStateOf<DocumentPart?>(null)
    private set
  private var requested: DocumentPart? = null

  /** Whether the engine has said anything yet. */
  var heard by mutableStateOf(false)

  /** Takes a snapshot: the parts it holds replace what was there, and the others stay. */
  fun take(message: String, afterPaint: (() -> Unit) -> Unit = { it() }) {
    val snapshot = wire.parseToJsonElement(message).jsonObject
    if (snapshot.getValue("v").jsonPrimitive.int != CONTRACT_VERSION) return
    val sent = snapshot.getValue("parts").jsonObject
    fun <T> read(name: String, serializer: KSerializer<T>, keep: (T?) -> Unit) {
      val part = sent[name] ?: return
      // A part that cannot be read stays as it was: one page is stale, and the others go on.
      try {
        keep(if (part is JsonNull) null else wire.decodeFromJsonElement(serializer, part))
      } catch (error: SerializationException) {
        Log.e("PhoneShell", "part $name", error)
      }
    }
    read("practice", PracticePart.serializer()) { practice = it }
    read("question", QuestionPart.serializer()) { question = it }
    read("summary", SummaryPart.serializer()) { summary = it }
    read("skills", SkillsPart.serializer()) { skills = it }
    read("skill", SkillPart.serializer()) { skill = it }
    read("progress", ProgressPart.serializer()) { progress = it }
    read("settings", SettingsPart.serializer()) { settings = it }
    read("onboarding", OnboardingPart.serializer()) { onboarding = it }
    read("level", LevelPart.serializer()) { level = it }
    read("document", DocumentPart.serializer()) { next ->
      // A JS animation frame runs before paint. Keep the surface up until the next web view draw
      // includes it. A withdrawn acknowledgement may be reissued even for the same serial.
      document = null
      requested = next
      if (next != null) afterPaint { if (requested === next) document = next }
    }
    heard = true
  }
}

/** The wire between the native screens and the engine. One for the activity. */
class Bridge(private val onSignal: (Signal) -> Unit, private val onParts: (Parts) -> Unit) {
  val parts = Parts()

  /** A debug build shows the fixture and hears no engine (docs/android-ui.md). */
  var deaf = false

  private val main = Handler(Looper.getMainLooper())
  private var page: WebView? = null

  /** Sent before the engine listened. `hello` hands them over. */
  private val waiting = ArrayList<String>()
  private var listening = false

  /** What the engine must know again when its page starts anew: where the learner is, and how the document looks. */
  private val standing = LinkedHashMap<String, String>()

  fun attach(webView: WebView) {
    page = webView
    webView.addJavascriptInterface(Calls(), "PhoneShell")
  }

  /** Excludes just the visible key rows from edge Back gestures. Bounds arrive in CSS pixels. */
  fun gestureExclusion(top: Float, bottom: Float) {
    val target = page ?: return
    main.post {
      if (page !== target) return@post
      if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return@post
      val scale = target.scale
      val fromBottom = (200 * target.resources.displayMetrics.density).toInt()
      val lower = (bottom * scale).toInt().coerceIn(0, target.height)
      val upper = gestureExclusionTop((top * scale).toInt(), lower, fromBottom, target.height).coerceAtMost(lower)
      val edge = (200 * target.resources.displayMetrics.density).toInt().coerceAtMost(target.width / 2)
      target.systemGestureExclusionRects = if (lower > upper && edge > 0) listOf(
        Rect(0, upper, edge, lower), Rect(target.width - edge, upper, target.width, lower),
      ) else emptyList()
    }
  }

  fun clearGestureExclusion() {
    page?.let { target -> main.post {
      if (page === target && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) target.systemGestureExclusionRects = emptyList()
    } }
  }

  fun send(intent: Intent) {
    val message = wire.encodeToString(Intent.serializer(), intent)
    synchronized(waiting) {
      if (intent is Intent.At) standing["at"] = message
      if (intent is Intent.Look) standing["look"] = message
      if (!listening) {
        if (intent !is Intent.At && intent !is Intent.Look) waiting += message
        return
      }
    }
    page?.evaluateJavascript("window.phoneEngine&&window.phoneEngine.receive(${quoted(message)})", null)
  }

  /** `window.PhoneShell`. Its calls arrive on a thread of the web view's. */
  @Keep
  private inner class Calls {
    @JavascriptInterface
    fun gestureExclusion(top: Double, bottom: Double) {
      this@Bridge.gestureExclusion(top.toFloat(), bottom.toFloat())
    }

    @JavascriptInterface
    fun clearGestureExclusion() = this@Bridge.clearGestureExclusion()

    @JavascriptInterface
    fun hello(): String = synchronized(waiting) {
      val all = standing.values + waiting
      waiting.clear()
      listening = true
      all.joinToString(",", "[", "]") { quoted(it) }
    }

    @JavascriptInterface
    fun snapshot(message: String) {
      main.post {
        if (deaf) return@post
        parts.take(message) { ready ->
          page?.postVisualStateCallback(0L, object : WebView.VisualStateCallback() {
            override fun onComplete(requestId: Long) = ready()
          })
        }
        onParts(parts)
      }
    }

    @JavascriptInterface
    fun signal(message: String) {
      main.post { if (!deaf) onSignal(wire.decodeFromString(Signal.serializer(), message)) }
    }
  }
}

/** A text as a JSON string, which is also one of JavaScript. */
private fun quoted(text: String): String = wire.encodeToString(kotlinx.serialization.serializer<String>(), text)
  // Two line ends that JSON allows and older JavaScript does not.
  .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
