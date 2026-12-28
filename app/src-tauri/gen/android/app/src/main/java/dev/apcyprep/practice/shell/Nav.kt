package dev.apcyprep.practice.shell

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshots.Snapshot
import androidx.compose.ui.MotionDurationScale
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.ListSerializer

/**
 * Where the learner is. `page` is the name the contract gives it. A place with a `document` shows the web view under
 * its top bar. The three `tab`s are the pages of the navigation bar: one of them is always at the bottom of the stack.
 */
@Serializable
sealed interface Place {
  val page: String
  val skill: String? get() = null
  val trap: String? get() = null
  val document: Boolean get() = false
  val tab: Boolean get() = false

  @Serializable
  @SerialName("practice")
  data object Practice : Place {
    override val page get() = "practice"
    override val tab get() = true
  }

  @Serializable
  @SerialName("skills")
  data object Skills : Place {
    override val page get() = "skills"
    override val tab get() = true
  }

  @Serializable
  @SerialName("progress")
  data object Progress : Place {
    override val page get() = "progress"
    override val tab get() = true
  }

  @Serializable
  @SerialName("question")
  data object Question : Place {
    override val page get() = "question"
    override val document get() = true
  }

  /** What the set that has just ended came to. */
  @Serializable
  @SerialName("summary")
  data object Summary : Place {
    override val page get() = "summary"
  }

  @Serializable
  @SerialName("skill")
  data class Skill(val id: String) : Place {
    override val page get() = "skill"
    override val skill get() = id
  }

  /** The sheet of a skill, as a document. `trap`: the trap of the sheet it opens at, as "Read about it" after a wrong answer does. */
  @Serializable
  @SerialName("sheet")
  data class Sheet(val id: String, override val trap: String? = null) : Place {
    override val page get() = "sheet"
    override val skill get() = id
    override val document get() = true
  }

  @Serializable
  @SerialName("settings")
  data object Settings : Place {
    override val page get() = "settings"
  }

  @Serializable
  @SerialName("onboarding")
  data object Onboarding : Place {
    override val page get() = "onboarding"
  }

  /** What the set that finds the level found. */
  @Serializable
  @SerialName("level")
  data object Level : Place {
    override val page get() = "level"
  }

  // Settings (#710): the sync folder, and the pages behind the other rows.

  @Serializable
  @SerialName("sync")
  data object Sync : Place {
    override val page get() = "sync"
  }

  @Serializable
  @SerialName("packs")
  data object Packs : Place {
    override val page get() = "packs"
  }

  @Serializable
  @SerialName("stars")
  data object Stars : Place {
    override val page get() = "stars"
  }

  @Serializable
  @SerialName("flags")
  data object Flags : Place {
    override val page get() = "flags"
  }

  @Serializable
  @SerialName("reset")
  data object Reset : Place {
    override val page get() = "reset"
  }

  @Serializable
  @SerialName("licences")
  data object Licences : Place {
    override val page get() = "licences"
  }

  /** Something to read, as a document: how sync is set up (`sync`), or the licence with this key, under its name. */
  @Serializable
  @SerialName("read")
  data class Read(val what: String, val title: String? = null) : Place {
    override val page get() = "read"
    override val document get() = true
  }
}

/** How one place gives way to another: a page comes over the one below, goes back off it, or a tab takes a tab's place. */
enum class Move { PUSH, POP, TAB }

/** How long a page takes to come or go. */
private const val MOVE_MS = 380

/** How long the rest of the way back takes once a Back gesture is let go, and the way out of one that is taken back. */
private const val LET_GO_MS = 300
private const val TAKEN_BACK_MS = 200

/** How the system's own pages follow a Back gesture: most of the way at its beginning, the rest slowly. */
private val GESTURE = CubicBezierEasing(0.1f, 0.1f, 0f, 1f)

/**
 * The one back stack of the app (#706), and the move between two places while it lasts. The engine hears of each place
 * that is reached through `tell`, which returns the serial of what it said. `over`: the question page lies under that
 * place, as under a sheet that is read over a question. The stack says so, also after the system had closed the app.
 *
 * A page calls `go` and `back`. The rest is for the shell, which draws the move.
 */
class Navigator(saved: String?, private val tell: (place: Place, over: Boolean) -> Int) {
  private val stack = mutableStateListOf<Place>().apply {
    val kept = saved?.let { runCatching { wire.decodeFromString(ListSerializer(Place.serializer()), it) }.getOrNull() }
    addAll(kept?.takeIf { it.firstOrNull()?.tab == true || it == listOf(Place.Onboarding) } ?: listOf(Place.Practice))
  }

  val top: Place get() = stack.last()
  val canGoBack: Boolean get() = below != null

  /** The place Back leads to. Null: Back leaves the app. */
  val below: Place?
    get() = when {
      stack.size > 1 -> stack[stack.size - 2]
      top == Place.Practice || top == Place.Onboarding -> null
      else -> Place.Practice
    }

  /** The place on screen, or the one a move began at. */
  var shown by mutableStateOf(top)
    private set

  /** Where the move on screen leads, while there is one. */
  var toward by mutableStateOf<Place?>(null)
    private set
  var move by mutableStateOf(Move.PUSH)
    private set

  /** From 0 at `shown` to 1 at `toward`. */
  val fraction = Animatable(0f)

  /**
   * A Back gesture leads this move: `toward` is where Back goes, and the two pages stand as the system's own do under
   * the gesture (`Shell.kt`). `pull` is how far the gesture has come, from 0 to 1, eased as the system eases it.
   * `fromRight`: it began at the right edge. `drift`: how far the finger has moved up or down since, in pixels.
   * `fraction` stays 0 while the finger is down, and goes to 1 once it has let go.
   */
  var gestured by mutableStateOf(false)
    private set

  val pull = Animatable(0f)
  var fromRight by mutableStateOf(false)
    private set
  var drift by mutableFloatStateOf(0f)
    private set
  private var touched = 0f

  /** A single bar at rest and through a change of tab. A gesture moves two complete pages instead. */
  internal val sharedTab: Place?
    get() = (toward ?: shown).takeIf { shown.tab && it.tab && !gestured }

  /** A place with a document that waits for it to be drawn, and the serial that says so. */
  var awaited by mutableStateOf<Pair<Place, Int>?>(null)
    private set

  /** Only a request for another document displaces the last one. On a move to a native page the engine
   * keeps the outgoing document and its serial until that page has covered it. */
  private var document by mutableStateOf<Pair<Place, Int>?>(null)

  private fun say(place: Place, under: List<Place> = stack.dropLast(1)): Int {
    val serial = tell(place, !place.tab && Place.Question in under)
    if (place.document) document = place to serial
    return serial
  }

  init { say(top) }

  internal fun documentOwner(drawn: Int?): Place? {
    val (place, serial) = document ?: return null
    return place.takeIf { drawn == serial && awaited == null && (place == shown || place == toward && place == top) }
  }

  /** Only the settled page takes input, even while another page still shows its live document. */
  internal fun documentActive(drawn: Int?): Boolean = toward == null && documentOwner(drawn) == top

  fun save(): String = wire.encodeToString(ListSerializer(Place.serializer()), stack.toList())

  /** Whether that page is open, on top or under another. */
  fun holds(place: Place): Boolean = place in stack

  /** Opens a page over this one, or changes to a tab. A page with a document comes once the document is drawn. */
  fun go(place: Place) {
    if (place == top || awaited != null) return
    val serial = say(place, instead ?: stack)
    if (place.document) awaited = place to serial else arrive(place)
  }

  /** Opens a page in the place of this one: Back then leads to `under`, which is what is below this one if nothing is said. */
  fun replace(place: Place, under: List<Place> = stack.dropLast(1)) {
    if (awaited != null || place == top) return
    instead = under
    go(place)
  }

  /** The stack that the page on its way comes over, where that is not this one. */
  private var instead: List<Place>? = null

  /** The document of the awaited place is there, or was waited for long enough. */
  fun admit() {
    val (place) = awaited ?: return
    awaited = null
    arrive(place)
  }

  /** How the top of the stack was last reached. */
  private var reached = Move.PUSH

  private fun arrive(place: Place) {
    reached = if (place.tab) Move.TAB else Move.PUSH
    val under = instead ?: stack.toList()
    instead = null
    // In one go: whoever reads the stack never finds it empty.
    Snapshot.withMutableSnapshot {
      stack.clear()
      if (!place.tab) stack += under
      stack += place
    }
  }

  /** One step back. False when there is none, and the system then puts the app away. */
  fun back(): Boolean {
    val to = below ?: return false
    awaited = null
    instead = null
    reached = if (top.tab) Move.TAB else Move.POP
    // Tell while the page that goes can still have its picture taken.
    say(to, stack.dropLast(2))
    if (stack.size > 1) stack.removeAt(stack.size - 1) else stack[0] = to
    return true
  }

  /**
   * The engine says that the document's page is over: the phone goes back from it. A page that still waits for its
   * document, as the question of a set that could not be started, does not come, and the engine hears where the phone is.
   */
  fun leave() {
    if (top.document) {
      back()
      return
    }
    if (awaited == null) return
    awaited = null
    instead = null
    say(top)
  }

  /** An outside start can change the question without changing the page. Ask for a new serial either way. */
  internal fun startQuestion(start: () -> Unit) {
    start()
    open(if (top == Place.Question) stack.toList() else listOf(Place.Practice, Place.Question))
  }

  /** Puts `places` in the place of the stack without a move, as when the app opens at a question. */
  fun open(places: List<Place>) {
    awaited = null
    instead = null
    say(places.last(), places.dropLast(1))
    stack.clear()
    stack += places
    shown = top
    toward = null
    gestured = false
  }

  /** Draws the move to the top of the stack. Called by the shell whenever the top changes. */
  suspend fun settle() {
    val to = top
    if (to == shown && toward == null) return
    if (currentCoroutineContext()[MotionDurationScale]?.scaleFactor == 0f) {
      shown = to
      toward = null
      gestured = false
      pull.snapTo(0f)
      fraction.snapTo(0f)
      return
    }
    // A gesture may have begun this move already: it goes on from where the finger left it.
    if (toward != to || !gestured || pull.isRunning) {
      gestured = false
      move = reached
      toward = to
      pull.snapTo(0f)
      fraction.snapTo(0f)
    }
    try {
      fraction.animateTo(1f, tween(((if (gestured) LET_GO_MS else MOVE_MS) * (1 - fraction.value)).toInt().coerceAtLeast(1), easing = LinearEasing))
    } finally {
      // A new move may already own both animations. Resetting either would cancel it.
      if (toward == to) {
        shown = to
        toward = null
        gestured = false
      }
      if (toward == null) {
        withContext(NonCancellable) {
          fraction.snapTo(0f)
          pull.snapTo(0f)
        }
      }
    }
  }

  /**
   * The Back gesture as far as it has gone, from 0 to 1 as the system counts it: the page follows it from its first
   * pixel. `right`: it began at the right edge. `y`: where the finger is, in pixels from the top.
   */
  suspend fun peek(progress: Float, right: Boolean, y: Float) {
    val to = below ?: return
    // A page is on its way, or the gesture is let go already: this one shows nothing, and goes back at its end.
    if (top != shown || (toward != null && (!gestured || fraction.value > 0f))) return
    if (!gestured || pull.isRunning) {
      move = if (shown.tab) Move.TAB else Move.POP
      toward = to
      fromRight = right
      touched = y
      gestured = true
    }
    drift = y - touched
    pull.snapTo(GESTURE.transform(progress.coerceIn(0f, 1f)))
  }

  /** The gesture was taken back. */
  suspend fun unpeek() {
    if (!gestured || top != shown) return
    pull.animateTo(0f, tween(TAKEN_BACK_MS))
    if (!gestured || top != shown) return
    toward = null
    gestured = false
  }
}
