package dev.apcyprep.practice.shell

import android.content.Context
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import android.webkit.WebView
import android.graphics.Bitmap
import android.graphics.Canvas
import android.view.RoundedCorner
import androidx.activity.BackEventCompat
import androidx.activity.compose.PredictiveBackHandler
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animateIntAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.displayCutout
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.SnackbarResult
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.GraphicsLayerScope
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.RectangleShape
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.hideFromAccessibility
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.zIndex
import dev.apcyprep.practice.R
import dev.apcyprep.practice.outside.Entry
import dev.apcyprep.practice.outside.Outside
import dev.apcyprep.practice.ui.Appearance
import dev.apcyprep.practice.ui.Look
import dev.apcyprep.practice.ui.TabBar
import dev.apcyprep.practice.ui.TrainerTheme
import dev.apcyprep.practice.ui.colors
import dev.apcyprep.practice.ui.lookOf
import java.time.LocalDate
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlin.math.abs
import kotlin.math.roundToInt
import kotlin.math.sign
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

private const val STACK = "stack"
private const val KEPT = "shell"
private const val AT_QUESTION = "opensAtQuestion"
private const val BEGUN = "begun"

/** The pages as `Navigator.save` wrote them, as the state that the system hands to a window it makes again. */
fun savedStack(stack: String): Bundle = Bundle().apply { putString(STACK, stack) }

/** Out of sight for longer than this, the app comes back as it starts. */
private const val AWAY_MS = 30 * 60_000L

/** The longest a page with a document waits for it. Then it comes without, and the document a moment later. */
private const val DOCUMENT_MS = 250L

/** How often the document is measured while a snackbar is there. */
private const val ROOM_MS = 200L

/**
 * Where what the document holds ends, in pixels from the top of the web view: the end of its page without the room
 * the page leaves under its last line.
 */
private const val CONTENT_END = "(function(){var d=document.querySelector('.PhoneDoc')||document.body;" +
  "return (d.getBoundingClientRect().bottom-parseFloat(getComputedStyle(d).paddingBottom))*devicePixelRatio})()"

/**
 * What the native screens stand on (#706): the wire to the engine, the place the learner is at, and the web view that
 * shows a document. One for the activity. A page gets it as its only argument: it reads `parts`, calls `send` and
 * `nav`, and never touches the web view.
 */
class Shell(private val context: Context, saved: Bundle?, private val onDrawn: () -> Unit) {
  // Not as an effect of the screens: the app may be out of sight when the engine has written the last answer.
  private val bridge = Bridge(::heard) { Outside.told(context, it) }
  val parts: Parts get() = bridge.parts

  private var serials = 0
  val nav: Navigator = Navigator(saved?.getString(STACK)) { place, over ->
    // Before the engine draws the document of the new place into the one web view.
    if (serials > 0) {
      web?.let(::cancelTouch)
      if (place.document) picture(place)
    }
    serials += 1
    bridge.send(Intent.At(place.page, place.skill, serials, place.trap, over))
    serials
  }

  /**
   * Only a move between two documents needs pictures. Otherwise the outgoing page keeps the live web view.
   */
  internal val pictures = mutableStateMapOf<Place, Under>()

  class Under(val picture: ImageBitmap, val top: Int)

  /** The engine is told of `next`: the document on screen is kept as a picture where the page of `next` comes over it. */
  private fun picture(next: Place) {
    val from = nav.documentOwner(parts.document?.serial) ?: return
    val view = web
    val top = topOf(from)
    if (from == next || view == null || view.width == 0 || view.height == 0 || top < 0) return
    // Half size for the duration of the move.
    val bitmap = Bitmap.createBitmap(view.width / 2, view.height / 2, Bitmap.Config.ARGB_8888)
    val canvas = Canvas(bitmap)
    canvas.scale(0.5f, 0.5f)
    canvas.translate(-view.scrollX.toFloat(), -view.scrollY.toFloat())
    if (runCatching { view.draw(canvas) }.isSuccess) pictures[from] = Under(bitmap.asImageBitmap(), top)
  }

  /** The picture is done with when its page is on screen again, or gone. So is what is known of a page that is gone. */
  internal fun forget() {
    tops.keys.retainAll { nav.holds(it) || it == nav.shown }
    pictures.keys.retainAll {
      if (it == nav.shown) nav.awaited != null || nav.toward != null || nav.top != it else nav.holds(it)
    }
  }

  /** What is said under everything else, as news or as a fault: a snackbar. Nothing slides in above what is read. */
  val snackbars = SnackbarHostState()

  internal var tabBarHeight by mutableIntStateOf(0)

  /** Tauri's web view, once it has made it. It is the engine, and it shows the document of the place on screen. */
  var web by mutableStateOf<WebView?>(null)
    private set

  /** Whether the document has scrolled under the top bar, which then takes its other colour. */
  var documentScrolled by mutableStateOf(false)
    private set

  /**
   * Where the document begins under the bar of each page that has one, in pixels from the top of the window.
   * `DocumentPage` says it. Until one has, the document stays under the pages: in the first frame of the app it would
   * lie over the bar. While covered, the web view keeps its last size.
   */
  private val tops = mutableStateMapOf<Place, Int>()
  private var lastTop by mutableIntStateOf(-1)

  fun placed(place: Place?, top: Int) {
    lastTop = top
    if (place != null) tops[place] = top
  }

  fun topOf(place: Place?): Int = if (place == null) lastTop else tops[place] ?: -1

  /** How far the document is lifted, in pixels, while a snackbar would lie over it. */
  var documentLift by mutableIntStateOf(0)
    private set

  /**
   * A snackbar takes `strip` pixels at the bottom of the window, or none. It never lies over the document, where Next
   * and Check are: the document rises as far as what it holds reaches into those pixels, and comes down after.
   */
  fun makeRoom(strip: Int) {
    val view = web
    if (strip <= 0 || view == null) {
      documentLift = 0
      return
    }
    view.evaluateJavascript(CONTENT_END) { said ->
      val end = said?.toFloatOrNull() ?: return@evaluateJavascript
      documentLift = (end - (view.height - strip)).roundToInt().coerceIn(0, strip)
    }
  }

  private val kept = context.getSharedPreferences(KEPT, Context.MODE_PRIVATE)
  private val main = Handler(Looper.getMainLooper())
  private val scope = MainScope()

  /** How long out of sight makes a return a new visit. A debug build can be given another time to try it with. */
  var awayMs = AWAY_MS
  private var awayAt: Long? = null
  private var stackThen = ""
  /** Something began a question since the app went out of sight, or led elsewhere from outside the window. */
  private var led = false

  init {
    // What Practice showed last is on screen with the first frame, before the engine has said anything. A tap on it
    // waits for the engine.
    Last.read(context)?.let { parts.practice = it.on(LocalDate.now()) }
    // The engine puts back what the question page showed. Opened anew, that page is Next up's.
    if (saved != null) bridge.send(Intent.Restored)
    if (saved == null) {
      // Until the engine has said once that the learner has begun, the app opens at the first run.
      if (!kept.getBoolean(BEGUN, false)) nav.open(listOf(Place.Onboarding))
      // The app opens at the question where Next up was the length when it was last open.
      else if (kept.getBoolean(AT_QUESTION, false)) nav.open(listOf(Place.Practice, Place.Question))
    }
  }

  /** Goes where a tap outside the window leads (#711), whatever is open. Before the first run is over there is nowhere to go. */
  fun enter(entry: Entry) {
    if (Last.read(context) == null) return
    // It wins over the question that a return after a long time away opens.
    led = true
    if (entry == Entry.Skills) return nav.open(listOf(Place.Skills))
    nav.startQuestion { send(if (entry is Entry.Program) Intent.StartIn(entry.id) else Intent.Start) }
  }

  fun save(state: Bundle) = state.putString(STACK, nav.save())

  /** The app went out of sight. */
  fun away() {
    awayAt = SystemClock.elapsedRealtime()
    stackThen = nav.save()
    led = false
  }

  /**
   * The app is seen again. After a long time away it opens as it does when it starts: at the question, where Next up is
   * the length, with Practice under it. Not where something else has led it meanwhile, as a shortcut or the widget
   * does (#711), and not over an answer that is not saved. A focus session, a set of a skill's page and the set that
   * finds the level stay on the question page, or under what is read over it: coming back shows them.
   */
  fun returned() {
    val since = awayAt ?: return
    awayAt = null
    if (SystemClock.elapsedRealtime() - since < awayMs || led || nav.save() != stackThen || bridge.deaf) return
    if (!kept.getBoolean(AT_QUESTION, false) || parts.question?.unsaved == true) return
    if (parts.question?.own == true && nav.holds(Place.Question)) return
    // A question that was answered then gives way to the next one.
    nav.startQuestion { send(Intent.Start) }
  }

  fun send(intent: Intent) {
    if (intent is Intent.Start || intent is Intent.StartIn) led = true
    bridge.send(intent)
  }

  /** Shows the fixture in the place of what the engine says. For a debug build (docs/android-ui.md). */
  fun showFixture(snapshot: String, page: String?) {
    parts.take(snapshot)
    bridge.deaf = true
    val place = listOf(Place.Onboarding, Place.Level).find { it.page == page }
    nav.open(if (place == Place.Onboarding) listOf(place) else listOfNotNull(Place.Practice, place))
  }

  internal val documentActive: Boolean get() = nav.documentActive(parts.document?.serial) && topOf(nav.top) >= 0
  private var down: Long? = null

  /** End a contact already in the web view before another page can inherit its release. */
  internal fun cancelTouch(view: WebView) {
    val start = down ?: return
    val cancel = MotionEvent.obtain(start, SystemClock.uptimeMillis(), MotionEvent.ACTION_CANCEL, 0f, 0f, 0)
    try {
      view.dispatchTouchEvent(cancel)
    } finally {
      down = null
      cancel.recycle()
    }
  }

  fun attach(webView: WebView, look: Look) {
    // Include the theme in hello even when the engine starts before Compose measures the insets.
    bridge.send(Intent.Look(look.dark, look.colors(), Insets(0f, 0f, 0f, 0f)))
    bridge.attach(webView)
    // Check at dispatch too: the stack can change before Compose next updates the view.
    webView.setOnTouchListener { _, event ->
      val action = event.actionMasked
      if (action == MotionEvent.ACTION_DOWN) down = event.downTime.takeIf { documentActive }
      val accept = down != null && (action == MotionEvent.ACTION_CANCEL || documentActive)
      if (action == MotionEvent.ACTION_CANCEL || (accept && action == MotionEvent.ACTION_UP)) down = null
      !accept
    }
    webView.setOnKeyListener { _, _, _ -> !documentActive }
    webView.setOnGenericMotionListener { _, _ -> !documentActive }
    // The colour under the page before the page has any, so that nothing flashes white in the dark.
    webView.setBackgroundColor(look.scheme.surface.toArgb())
    webView.isVerticalScrollBarEnabled = true
    webView.overScrollMode = View.OVER_SCROLL_ALWAYS
    webView.setOnScrollChangeListener { view, _, top, _, _ ->
      documentScrolled = top > 0
      // Scrolling asks the display for its high rate, where it has one to give, and lets it go a moment after.
      if (Build.VERSION.SDK_INT >= 35) {
        view.requestedFrameRate = View.REQUESTED_FRAME_RATE_CATEGORY_HIGH
        main.removeCallbacks(calm)
        main.postDelayed(calm, 400)
      }
    }
    web = webView
  }

  private val calm = Runnable {
    if (Build.VERSION.SDK_INT >= 35) web?.requestedFrameRate = View.REQUESTED_FRAME_RATE_CATEGORY_DEFAULT
  }

  /** The document in the phone's colours, and its words in the size the system is set to. */
  fun look(look: Look, fontScale: Float, insets: Insets) {
    web?.setBackgroundColor(look.scheme.surface.toArgb())
    web?.settings?.textZoom = (fontScale * 100).roundToInt()
    bridge.send(Intent.Look(look.dark, look.colors(), insets))
  }

  /**
   * A touch to feel: choosing, a right answer, a wrong one, a key of the scratch paper. The system gives none where
   * its touch feedback is off.
   */
  fun haptic(kind: String) {
    val view = web ?: return
    view.performHapticFeedback(
      when {
        kind == "key" -> HapticFeedbackConstants.KEYBOARD_TAP
        kind == "right" && Build.VERSION.SDK_INT >= 30 -> HapticFeedbackConstants.CONFIRM
        kind == "wrong" && Build.VERSION.SDK_INT >= 30 -> HapticFeedbackConstants.REJECT
        kind == "choose" && Build.VERSION.SDK_INT >= 34 -> HapticFeedbackConstants.SEGMENT_TICK
        kind == "choose" -> HapticFeedbackConstants.CLOCK_TICK
        else -> HapticFeedbackConstants.LONG_PRESS
      },
    )
  }

  private fun heard(signal: Signal) {
    when (signal) {
      is Signal.Haptic -> haptic(signal.kind)
      Signal.Drawn -> onDrawn()
      Signal.Leave -> nav.leave()
      Signal.Begun -> if (nav.top == Place.Onboarding) nav.replace(Place.Question, under = listOf(Place.Practice))
      Signal.Placed -> if (nav.top == Place.Question) nav.replace(Place.Level)
      Signal.Ended -> if (nav.top == Place.Question) nav.replace(Place.Summary)
      is Signal.Open -> if (signal.page == Place.Question.page) nav.go(Place.Question)
      is Signal.Fault -> scope.launch {
        val words = context.getString(when (signal.kind) { "open" -> R.string.open_failed; "save" -> R.string.save_failed; else -> R.string.start_failed })
        if (snackbars.showSnackbar(words, context.getString(R.string.try_again), duration = SnackbarDuration.Long) == SnackbarResult.ActionPerformed) send(Intent.Retry)
      }
    }
  }

  /** To the first run while there is one, and away from it when progress has come from another device. */
  internal fun direct() {
    if (bridge.deaf || nav.awaited != null) return
    if (parts.onboarding != null) {
      if (nav.top == Place.Practice) nav.open(listOf(Place.Onboarding))
    } else if (parts.practice != null && nav.top == Place.Onboarding) nav.go(Place.Practice)
  }

  /** Kept for the next start: whether the learner has begun, and whether it leads to the question. */
  internal fun remember(practice: PracticePart?) {
    if (practice == null || bridge.deaf) return
    if (parts.onboarding == null && !kept.getBoolean(BEGUN, false)) kept.edit().putBoolean(BEGUN, true).apply()
    val atQuestion = practice.length == NEXT_UP && practice.next != null && parts.onboarding == null
    if (kept.getBoolean(AT_QUESTION, false) != atQuestion) kept.edit().putBoolean(AT_QUESTION, atQuestion).apply()
  }
}

/** How far a page that comes over another has still to go, from 1 (not there) to 0 (there): quick at first, then slowing. */
private fun ahead(rest: Float): Float = 1f - FastOutSlowInEasing.transform(1f - rest)

/** Under a Back gesture a page shrinks by this much of its size, and keeps this far from the edge it is pulled to. */
private const val SHRINK = 0.15f
private val MARGIN = 8.dp

/** The page behind stands this far aside while the gesture lasts, and is this much darker, in light and in dark. */
private val ASIDE = 96.dp
private const val DIM_LIGHT = 0.2f
private const val DIM_DARK = 0.8f

/** How the rest of the way goes once the finger has let go: most of it at once. */
private val LET_GO = CubicBezierEasing(0.05f, 0.7f, 0.1f, 1f)

/** How much of what the gesture did to the page behind is left, from 1 while the finger is down to 0 when the page is there. */
private fun left(nav: Navigator): Float = 1f - LET_GO.transform(nav.fraction.value)

/**
 * A page under a Back gesture, as the system's own pages stand under one (measured on Android 17's Settings): the page
 * that goes shrinks towards the edge the finger pulls it to, with the corners of the display, and moves up and down
 * with the finger in the room that leaves; the page behind is as small, stands aside, and comes to its place when the
 * finger lets go, while the other fades away to the side.
 */
private fun GraphicsLayerScope.pulled(nav: Navigator, goes: Boolean, corner: Float) {
  val pull = nav.pull.value
  val f = nav.fraction.value
  val rest = left(nav)
  val small = 1f - SHRINK * pull
  val margin = MARGIN.toPx() * pull
  val room = (size.height * (1f - small) / 2f - margin).coerceAtLeast(0f)
  val far = (abs(nav.drift) / (size.height / 2f)).coerceAtMost(1f)
  val drift = sign(nav.drift) * (1f - (1f - far) * (1f - far)) * room
  if (goes) {
    scaleX = small
    scaleY = small
    translationX = (if (nav.fromRight) 0f else size.width * (1f - small) / 2f - margin) + size.width * 0.3f * (1f - rest)
    translationY = drift
    alpha = (1f - f / 0.5f).coerceIn(0f, 1f)
  } else {
    val scale = 1f - SHRINK * pull * rest
    scaleX = scale
    scaleY = scale
    translationX = -ASIDE.toPx() * rest
    translationY = drift * rest
  }
  val round = corner * (pull * 4f).coerceAtMost(1f) * (if (goes) 1f else rest)
  clip = round > 0f
  shape = if (round > 0f) RoundedCornerShape(round) else RectangleShape
}

/** The place of the page that is being drawn. */
val LocalPlace = staticCompositionLocalOf<Place?> { null }

private val hidden = Modifier.clearAndSetSemantics { hideFromAccessibility() }

/**
 * The app: the pages of the back stack, the web view where a page shows a document, and the snackbar over both.
 * `page` draws one place. It is the only thing a new page is added to.
 */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
fun PhoneApp(shell: Shell, dark: Boolean, page: @Composable (Place) -> Unit) {
  val context = LocalContext.current
  // Read again when the system changes its colours or its mode: both arrive as a new configuration.
  val configuration = LocalConfiguration.current
  val look = androidx.compose.runtime.remember(configuration, dark, Appearance.wallpaper) { lookOf(context, dark) }
  val nav = shell.nav

  TrainerTheme(look) {
    val density = LocalDensity.current
    val direction = LocalLayoutDirection.current
    val bars = WindowInsets.safeDrawing
    val below = WindowInsets.navigationBars.getBottom(density)
    val insets = with(density) {
      Insets(0f, bars.getRight(this, direction).toDp().value, below.toDp().value, bars.getLeft(this, direction).toDp().value)
    }
    LaunchedEffect(look, configuration.fontScale, insets, shell.web) { shell.look(look, configuration.fontScale, insets) }
    LaunchedEffect(shell.parts.practice, shell.parts.onboarding) { shell.remember(shell.parts.practice) }

    LaunchedEffect(shell.parts.practice == null, shell.parts.onboarding == null, nav.awaited) { shell.direct() }

    LaunchedEffect(nav.top) { nav.settle() }
    // A page with a document comes when its document is drawn.
    LaunchedEffect(nav.awaited) {
      val (_, serial) = nav.awaited ?: return@LaunchedEffect
      withTimeoutOrNull(DOCUMENT_MS) { snapshotFlow { shell.parts.document?.serial }.first { it == serial } }
      nav.admit()
    }
    PredictiveBackHandler(enabled = nav.canGoBack) { progress ->
      try {
        progress.collect { nav.peek(it.progress, it.swipeEdge == BackEventCompat.EDGE_RIGHT, it.touchY) }
        nav.back()
      } catch (stopped: CancellationException) {
        withContext(NonCancellable) { nav.unpeek() }
        throw stopped
      }
    }

    val holder = rememberSaveableStateHolder()
    // How high the snackbar is while one is there, in pixels.
    var told by androidx.compose.runtime.remember { mutableIntStateOf(0) }
    val from = nav.shown
    val to = nav.toward
    // A Back gesture leads this move: the pages stand as `pulled` says.
    val gesture = nav.gestured && to != null
    val scrim = MaterialTheme.colorScheme.scrim
    val dim = if (look.dark) DIM_DARK else DIM_LIGHT
    // The corners of the display, which a page under a gesture has. A display that names none has square ones.
    val view = LocalView.current
    val corner = androidx.compose.runtime.remember(view, configuration) {
      (if (Build.VERSION.SDK_INT >= 31) view.rootWindowInsets?.getRoundedCorner(RoundedCorner.POSITION_TOP_LEFT)?.radius else null)?.toFloat() ?: with(density) { 16.dp.toPx() }
    }
    LaunchedEffect(nav.shown, nav.toward, nav.top, nav.awaited) { shell.forget() }
    // A page that Back has left begins anew when it is opened again. A tab keeps where it was, and so does a page that
    // another lies over.
    val seen = androidx.compose.runtime.remember { mutableSetOf<Place>() }
    LaunchedEffect(nav.shown, nav.toward) {
      seen += listOfNotNull(nav.shown, nav.toward)
      if (nav.toward == null) for (left in seen.filter { !it.tab && !nav.holds(it) }) {
        holder.removeState(wire.encodeToString(Place.serializer(), left))
        seen -= left
      }
    }
    // Behind two pages that are smaller than the window is the ground of the page behind, as dark as that page is: the
    // status bar stays readable over it, as over the system's.
    val ground = MaterialTheme.colorScheme.surface
    Box(Modifier.fillMaxSize()) {
      // Keep the engine drawing at its usual size below this opaque surface when it owns no page.
      Box(Modifier.fillMaxSize().drawBehind {
        drawRect(ground)
        if (gesture) drawRect(Color.Black, alpha = dim * left(nav))
      })
      nav.sharedTab?.let { tab ->
        TabBar(shell, tab, Modifier.align(Alignment.BottomCenter).zIndex(3f).onSizeChanged { shell.tabBarHeight = it.height })
      }
      val owner = nav.documentOwner(shell.parts.document?.serial)
      // The page that lies over the other one in this move: the one that came, or the one that goes.
      val over = if (to == null) null else if (gesture) from else if (nav.move == Move.PUSH) to else if (nav.move == Move.POP) from else null
      for (place in listOfNotNull(from, to).distinct()) key(place) {
        val upper = place == over
        // A picture goes with the outgoing page, or previews the page behind a gesture. Never use it to
        // fill a new page waiting for the engine, even on a return to the same place.
        val leaving = place == from && (nav.awaited != null || nav.top != from)
        val kept = shell.pictures[place]?.takeIf { place != owner && (leaving || (gesture && place == to && nav.top == from)) }
        val accessibility = if (to != null && place != nav.top) hidden else Modifier
        Box(
          Modifier.fillMaxSize().zIndex(if (upper || to == null) 2f else if (place == to) 1f else 0f).then(accessibility).graphicsLayer {
            val f = nav.fraction.value
            when {
              gesture -> pulled(nav, goes = upper, corner)
              over == null && to != null -> {
                // A tab gives way to a tab: one fades out, then the other in.
                alpha = if (place == from) (1f - f / 0.35f).coerceIn(0f, 1f) else ((f - 0.35f) / 0.65f).coerceIn(0f, 1f)
              }
              upper -> translationX = size.width * ahead(if (nav.move == Move.PUSH) 1f - f else f)
              over != null -> translationX = -size.width * 0.2f * (1f - ahead(if (nav.move == Move.PUSH) 1f - f else f))
            }
          }.drawWithContent {
            drawContent()
            if (kept != null) drawImage(
              kept.picture, dstOffset = IntOffset(0, kept.top), dstSize = IntSize(kept.picture.width * 2, kept.picture.height * 2), filterQuality = FilterQuality.Low,
            )
            // What lies under a page that comes over it goes dark as it is covered, and the page behind a gesture is dark until it comes.
            if (gesture) {
              if (!upper) drawRect(Color.Black, alpha = dim * left(nav))
            } else if (over != null && !upper) drawRect(scrim, alpha = 0.3f * (1f - ahead(if (nav.move == Move.PUSH) 1f - nav.fraction.value else nav.fraction.value)))
          },
        ) { holder.SaveableStateProvider(wire.encodeToString(Place.serializer(), place)) { CompositionLocalProvider(LocalPlace provides place) { page(place) } } }
      }

      val web = shell.web
      if (web != null) {
        val ime = WindowInsets.ime.getBottom(density)
        val begins = shell.topOf(owner)
        val active = shell.documentActive
        // A snackbar has the bottom of the window to itself while it is there. What the document holds can grow or be
        // scrolled meanwhile, so it is measured again and again.
        LaunchedEffect(told, active, ime, below) {
          val strip = if (active && told > 0) told + maxOf(ime, below) else 0
          shell.makeRoom(strip)
          while (strip > 0) {
            delay(ROOM_MS)
            shell.makeRoom(strip)
          }
        }
        val lift by animateIntAsState(shell.documentLift, MaterialTheme.motionScheme.defaultSpatialSpec(), label = "lift")
        val z = if (owner == null || begins < 0) -1f else if (owner == over || to == null) 3f else 1.5f
        // Compose adds the AndroidView holder to its own accessibility tree. Hide that subtree too, even
        // where the page covering it has no accessible content of its own yet.
        Box(Modifier.zIndex(z).then(if (active) Modifier else hidden)) {
          AndroidView(
            factory = { web },
            modifier = Modifier
              // Under a Back gesture the document is part of its page: it shrinks and moves as the page does, about the
              // middle of the window.
              .graphicsLayer { if (gesture && owner != null) pulled(nav, goes = owner == over, corner) }
              .layout { measurable, constraints ->
                val top = begins.coerceAtLeast(0)
                val placeable = measurable.measure(Constraints.fixed(constraints.maxWidth, (constraints.maxHeight - top - ime).coerceAtLeast(0)))
                layout(constraints.maxWidth, constraints.maxHeight) { placeable.place(0, top) }
              }
              // A web view that has no frame of its page yet fills all it may draw on with its background: without
              // this, the whole window, and the bar of the page with it.
              .clipToBounds()
              .graphicsLayer {
                val f = nav.fraction.value
                translationY = -lift.toFloat()
                translationX = when {
                  owner == null || to == null || gesture -> 0f
                  owner == over -> size.width * ahead(if (nav.move == Move.PUSH) 1f - f else f)
                  over != null -> -size.width * 0.2f * (1f - ahead(if (nav.move == Move.PUSH) 1f - f else f))
                  else -> 0f
                }
              },
            update = { view ->
              if (!active) shell.cancelTouch(view)
              view.importantForAccessibility = if (active) View.IMPORTANT_FOR_ACCESSIBILITY_YES else View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
              (view.parent as? View)?.importantForAccessibility = view.importantForAccessibility
            },
          )
        }
      }
      // Over the keyboard too, where there is one.
      SnackbarHost(
        shell.snackbars,
        Modifier.align(Alignment.BottomCenter).windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime).union(WindowInsets.displayCutout)).zIndex(4f).onSizeChanged { told = it.height },
      )
    }
  }
}
