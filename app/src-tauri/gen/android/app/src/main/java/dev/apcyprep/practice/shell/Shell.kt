package dev.apcyprep.practice.shell

import android.content.Context
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.HapticFeedbackConstants
import android.view.View
import android.webkit.WebView
import androidx.activity.compose.PredictiveBackHandler
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animateIntAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.SnackbarResult
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.zIndex
import dev.apcyprep.practice.R
import dev.apcyprep.practice.outside.Entry
import dev.apcyprep.practice.outside.Outside
import dev.apcyprep.practice.ui.Appearance
import dev.apcyprep.practice.ui.Look
import dev.apcyprep.practice.ui.TrainerTheme
import dev.apcyprep.practice.ui.colors
import dev.apcyprep.practice.ui.lookOf
import java.time.LocalDate
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.launch
import kotlin.math.roundToInt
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
  val nav = Navigator(saved?.getString(STACK)) { place ->
    serials += 1
    bridge.send(Intent.At(place.page, place.skill, serials, place.trap))
    serials
  }

  /** What is said under everything else, as news or as a fault: a snackbar. Nothing slides in above what is read. */
  val snackbars = SnackbarHostState()

  /** Tauri's web view, once it has made it. It is the engine, and it shows the document of the place on screen. */
  var web by mutableStateOf<WebView?>(null)
    private set

  /** Whether the document has scrolled under the top bar, which then takes its other colour. */
  var documentScrolled by mutableStateOf(false)
    private set

  /**
   * Where the document begins under the bar of its page, in pixels from the top of the window. `DocumentPage` sets it.
   * Until it has, the document stays under the pages: in the first frame of the app it would lie over the bar.
   */
  var documentTop by mutableIntStateOf(-1)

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
    view.evaluateJavascript("document.body.getBoundingClientRect().bottom * devicePixelRatio") { said ->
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
    if (nav.top != Place.Question) nav.open(listOf(Place.Practice, Place.Question))
    send(if (entry is Entry.Program) Intent.StartIn(entry.id) else Intent.Start)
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
    if (nav.top != Place.Question) nav.open(listOf(Place.Practice, Place.Question))
    // A question that was answered then gives way to the next one.
    send(Intent.Start)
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

  fun attach(webView: WebView, look: Look) {
    bridge.attach(webView)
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

  /** A touch to feel: choosing, a right answer, a wrong one. */
  fun haptic(kind: String) {
    val view = web ?: return
    view.performHapticFeedback(
      when {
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
        progress.collect { nav.peek(it.progress) }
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
    val scrim = MaterialTheme.colorScheme.scrim
    Box(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.surface)) {
      // The page that lies over the other one in this move: the one that came, or the one that goes.
      val over = if (to == null) null else if (nav.move == Move.PUSH) to else if (nav.move == Move.POP) from else null
      for (place in listOfNotNull(from, to).distinct()) key(place) {
        val upper = place == over
        Box(
          Modifier.fillMaxSize().zIndex(if (upper || to == null) 2f else if (place == to) 1f else 0f).graphicsLayer {
            val f = nav.fraction.value
            when {
              over == null && to != null -> {
                // A tab gives way to a tab: one fades out, then the other in.
                alpha = if (place == from) (1f - f / 0.35f).coerceIn(0f, 1f) else ((f - 0.35f) / 0.65f).coerceIn(0f, 1f)
              }
              upper -> translationX = size.width * ahead(if (nav.move == Move.PUSH) 1f - f else f)
              over != null -> translationX = -size.width * 0.2f * (1f - ahead(if (nav.move == Move.PUSH) 1f - f else f))
            }
          }.drawWithContent {
            drawContent()
            // What lies under a page that comes over it goes dark as it is covered.
            if (over != null && !upper) drawRect(scrim, alpha = 0.3f * (1f - ahead(if (nav.move == Move.PUSH) 1f - nav.fraction.value else nav.fraction.value)))
          },
        ) { holder.SaveableStateProvider(wire.encodeToString(Place.serializer(), place)) { page(place) } }
      }

      val web = shell.web
      if (web != null) {
        // The document belongs to the page that has one. It moves with that page, and lies under every page without.
        val owner = listOfNotNull(to, from).firstOrNull { it.document }
        val both = from.document && to?.document == true
        val active = owner != null && to == null
        val ime = WindowInsets.ime.getBottom(density)
        // A snackbar has the bottom of the window to itself while it is there.
        LaunchedEffect(told, active, ime, below) { shell.makeRoom(if (active && told > 0) told + maxOf(ime, below) else 0) }
        val lift by animateIntAsState(shell.documentLift, MaterialTheme.motionScheme.defaultSpatialSpec(), label = "lift")
        AndroidView(
          factory = { web },
          modifier = Modifier
            .zIndex(if (owner == null || shell.documentTop < 0) -1f else if (both || owner == over || to == null) 3f else 1.5f)
            .layout { measurable, constraints ->
              val top = shell.documentTop.coerceAtLeast(0)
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
                owner == null || both || to == null -> 0f
                owner == over -> size.width * ahead(if (nav.move == Move.PUSH) 1f - f else f)
                over != null -> -size.width * 0.2f * (1f - ahead(if (nav.move == Move.PUSH) 1f - f else f))
                else -> 0f
              }
            },
          update = { view ->
            // A screen reader meets the document only while its page is the one on screen.
            view.importantForAccessibility = if (active) View.IMPORTANT_FOR_ACCESSIBILITY_YES else View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
            (view.parent as? View)?.importantForAccessibility = view.importantForAccessibility
          },
        )
      }
      // Over the keyboard too, where there is one.
      SnackbarHost(
        shell.snackbars,
        Modifier.align(Alignment.BottomCenter).windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime)).zIndex(4f).onSizeChanged { told = it.height },
      )
    }
  }
}
