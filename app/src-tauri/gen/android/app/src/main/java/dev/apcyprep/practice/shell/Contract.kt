@file:OptIn(ExperimentalSerializationApi::class)

package dev.apcyprep.practice.shell

import kotlinx.serialization.EncodeDefault
import kotlinx.serialization.EncodeDefault.Mode.NEVER
import kotlinx.serialization.ExperimentalSerializationApi
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/*
 * The contract between the engine in the web view and the native screens (#706). Its other side is
 * src/shell/phone/contract.ts, which says what each field means. `ContractTest` reads the fixtures beside that file,
 * so change the two files and the fixtures together. Names of skills and programs come from the engine.
 */

const val CONTRACT_VERSION = 1

/** Next up among the lengths of Practice: one question after another. The others are minutes. */
const val NEXT_UP = 0
val LENGTHS = listOf(NEXT_UP, 5, 10, 20)

/** Reads what the engine sends. A field this version does not know is passed over: a newer page may send one. */
val wire = Json { ignoreUnknownKeys = true; encodeDefaults = true }

@Serializable
enum class Band {
  @SerialName("new") NEW,
  @SerialName("shaky") SHAKY,
  @SerialName("building") BUILDING,
  @SerialName("solid") SOLID,
}

@Serializable
data class ProgramRef(val id: String, val title: String)

@Serializable
data class SkillRef(val id: String, val title: String, val band: Band)

// ---- Snapshot: engine to phone ------------------------------------------------------------------------------------

@Serializable
data class PracticePart(
  val next: Next?,
  val open: Boolean,
  val length: Int,
  val today: Today,
  val week: List<Boolean>,
  val weekday: Int,
  val programs: List<Due>,
  val dates: List<Long> = emptyList(),
  val choice: Choice? = null,
) {
  /** What is practised where that is not everything: one program, or so many skills. */
  @Serializable
  data class Choice(val program: ProgramRef?, val skills: Int)

  @Serializable
  data class Next(val id: String, val title: String, val band: Band, val program: ProgramRef)

  @Serializable
  data class Today(val answers: Int, val right: Int)

  @Serializable
  /** `short`: the name under a shortcut of the launcher. What the app kept before it had one has the title there. */
  data class Due(val id: String, val title: String, val due: Int, val short: String = title)
}

@Serializable
data class QuestionPart(
  val skill: SkillRef,
  val canPass: Boolean,
  val canFlag: Boolean,
  val flagged: Boolean,
  val sheet: Boolean,
  val unsaved: Boolean,
  /** The page shows a set of its own, and not the question of Next up: it is not led away from. */
  val own: Boolean = false,
  val count: Count?,
  val trap: String? = null,
  val clock: Clock? = null,
  /** Strikeout in the menu: on or off, and null where the question has nothing to strike. */
  val strikeout: Boolean? = null,
  /** How much lies over the question in the document: the scratch paper, the whole question read from it, the calculator. Back takes one away. Open key bounds reach the WebView's gesture exclusion through Bridge. */
  val layers: Int = 0,
) {
  @Serializable
  data class Count(val n: Int, val of: Int)

  /** The clock of a focus session: the milliseconds left when it was sent, which go down while it `runs`. */
  @Serializable
  data class Clock(val left: Long, val runs: Boolean, val shown: Boolean)
}

@Serializable
data class SummaryPart(val answers: Int, val right: Int, val skills: List<Skill>) {
  /** `band` after the set, `before` it. `right` of the `answers` of the set that were on this skill. */
  @Serializable
  data class Skill(val id: String, val title: String, val band: Band, val before: Band, val answers: Int, val right: Int)
}

@Serializable
data class SkillsPart(val programs: List<ProgramRef>, val units: List<Unit>, val chosen: List<String>) {
  @Serializable
  data class Unit(val id: String, val title: String, val program: String, val skills: List<Tile>)

  /** A skill on the grid: whether it is due, starred, and can be chosen. */
  @Serializable
  data class Tile(val id: String, val title: String, val band: Band, val due: Boolean, val star: Boolean, val askable: Boolean)
}

@Serializable
data class SkillPart(
  val id: String,
  val title: String,
  val band: Band,
  val program: ProgramRef,
  val answers: Int,
  val right: Int,
  val last: List<Boolean>,
  val dueAt: Long?,
  val sheet: Boolean,
  val askable: Boolean,
  val unit: String,
  val due: Boolean,
  val star: Boolean,
  val focus: List<Int>,
  val open: Boolean,
)

@Serializable
data class ProgressPart(val programs: List<ProgramRef>, val enough: Int, val views: List<View>, val days: List<Day>) {
  @Serializable
  data class View(
    val program: String?,
    val weeks: List<Week>,
    val change: Change?,
    val weakest: List<Weak>?,
    val pace: List<Pace>,
    val mistakes: List<Mistake>?,
    val incomplete: Boolean,
  )

  @Serializable
  data class Week(val from: String, val right: Int, val answers: Int, val percent: Int?)

  @Serializable
  data class Change(val verdict: Verdict, val now: Int, val before: Int, val days: Int)

  @Serializable
  enum class Verdict {
    @SerialName("more") MORE,
    @SerialName("fewer") FEWER,
    @SerialName("same") SAME,
  }

  @Serializable
  data class Weak(val id: String, val title: String, val band: Band, val right: Int, val answers: Int, val askable: Boolean)

  @Serializable
  data class Pace(val id: String, val title: String, val seconds: Int?, val answers: Int, val before: Int?, val exam: Int, val slow: List<Slow>)

  @Serializable
  data class Slow(val id: String, val title: String, val seconds: Int)

  /** `id` and `title` are the skill's, whose sheet holds the `trap`. */
  @Serializable
  data class Mistake(val id: String, val title: String, val trap: String, val words: String, val times: Int, val chances: Int)

  @Serializable
  data class Day(val day: String, val questions: Int, val minutes: Int)
}

// Settings (#710). Its lists come only while the page that shows them is open.

// A field that the engine leaves out where it has nothing to say is not written either: `@EncodeDefault(NEVER)`.

@Serializable
data class SyncLine(
  val state: String,
  val attention: Boolean,
  @EncodeDefault(NEVER) val act: String? = null,
  @EncodeDefault(NEVER) val name: String? = null,
  @EncodeDefault(NEVER) val count: Int? = null,
  @EncodeDefault(NEVER) val at: Long? = null,
  @EncodeDefault(NEVER) val cause: String? = null,
)

@Serializable
data class SyncDevice(val name: String?, val own: Boolean, val lastAnswer: Long?, @EncodeDefault(NEVER) val answers: Int? = null)

@Serializable
data class SyncPart(
  val state: String,
  val at: Long?,
  val lines: List<SyncLine>,
  val busy: String?,
  val failed: String?,
  val review: Review?,
  val label: String?,
  val answers: Int,
  val devices: List<SyncDevice>,
  val wrote: Boolean?,
) {
  @Serializable
  data class Review(val kind: String, val label: String?, val instead: String?, val devices: List<SyncDevice>)
}

@Serializable
data class PackRow(val name: String, val questions: Int?, val refused: String?, val reason: String?, val arriving: Boolean)

@Serializable
data class SettingsPart(
  val programs: List<Program>,
  val today: String,
  val placement: List<Placement>,
  val sync: SyncPart,
  val packs: List<PackRow>,
  val stars: Int,
  val flags: Int,
  val version: String,
  @EncodeDefault(NEVER) val starred: List<Unit>? = null,
  @EncodeDefault(NEVER) val flagged: List<Flagged>? = null,
  @EncodeDefault(NEVER) val reset: Reset? = null,
  @EncodeDefault(NEVER) val licences: Licences? = null,
) {
  @Serializable
  data class Program(val id: String, val title: String, val on: Boolean, val exam: String?)

  @Serializable
  data class Placement(val id: String, val title: String, val questions: Int, val done: Int?)

  @Serializable
  data class Unit(val id: String, val title: String, val program: ProgramRef, val skills: List<Star>)

  @Serializable
  data class Star(val id: String, val title: String, val on: Boolean)

  @Serializable
  data class Flagged(val item: String, val skill: String, val reason: String, val at: Long)

  @Serializable
  data class Reset(val all: Standing, val skills: List<Skill>)

  @Serializable
  data class Standing(val answers: Int, val mocks: Int)

  @Serializable
  data class Skill(val id: String, val title: String, val program: ProgramRef, val answers: Int, val mocks: Int)

  @Serializable
  data class Licences(val failed: Boolean, val groups: List<LicenceGroup>)

  @Serializable
  data class LicenceGroup(val id: String, val packages: List<Licence>)

  @Serializable
  data class Licence(val key: String, val name: String, val version: String, val licence: String)
}

@Serializable
data class OnboardingPart(val programs: List<Program>, val placement: Int, val beginning: Boolean, val join: Join?) {
  @Serializable
  data class Program(val id: String, val title: String, val questions: Int)

  @Serializable
  data class Join(val state: State, val devices: List<Device>, val title: String?, val words: String?)

  @Serializable
  enum class State {
    @SerialName("off") OFF,
    @SerialName("busy") BUSY,
    @SerialName("holds") HOLDS,
    @SerialName("wrong") WRONG,
    @SerialName("empty") EMPTY,
    @SerialName("fault") FAULT,
  }

  @Serializable
  data class Device(val name: String, val answers: Int)
}

@Serializable
data class LevelPart(val programs: List<Program>) {
  @Serializable
  data class Program(val id: String, val title: String, val units: List<Unit>)

  @Serializable
  data class Unit(val id: String, val title: String, val answers: List<Boolean>)
}

@Serializable
data class DocumentPart(val serial: Int, val skill: String? = null, val title: String? = null)

/** What happens once and is no state. */
@Serializable
sealed interface Signal {
  @Serializable
  @SerialName("haptic")
  data class Haptic(val kind: String) : Signal

  @Serializable
  @SerialName("drawn")
  data object Drawn : Signal

  @Serializable
  @SerialName("leave")
  data object Leave : Signal

  /** The first run is over, and its question is there. */
  @Serializable
  @SerialName("begun")
  data object Begun : Signal

  /** The set that finds the level is over. */
  @Serializable
  @SerialName("placed")
  data object Placed : Signal

  /** The set on the question page is over, and `summary` says what it came to. */
  @Serializable
  @SerialName("ended")
  data object Ended : Signal

  /** What a tap could not do: `open` the learner's record, `start` a set, `save` an answer. */
  @Serializable
  @SerialName("fault")
  data class Fault(val kind: String) : Signal

  /** The document leads on to another page, which the phone opens over the one on screen. */
  @Serializable
  @SerialName("open")
  data class Open(val page: String) : Signal
}

// ---- Intents: phone to engine -------------------------------------------------------------------------------------

@Serializable
data class Insets(val top: Float, val right: Float, val bottom: Float, val left: Float)

@Serializable
sealed interface Intent {
  @Serializable
  @SerialName("at")
  data class At(val page: String, val skill: String?, val serial: Int, val trap: String? = null, val over: Boolean = false) : Intent

  @Serializable
  @SerialName("look")
  data class Look(val dark: Boolean, val colors: Map<String, String>, val insets: Insets) : Intent

  /** The system had closed the app, and it is open again where it was. */
  @Serializable
  @SerialName("restored")
  data object Restored : Intent

  @Serializable
  @SerialName("length")
  data class Length(val length: Int) : Intent

  @Serializable
  @SerialName("start")
  data object Start : Intent

  /** A program's launcher shortcut. */
  @Serializable
  @SerialName("start-in")
  data class StartIn(val program: String) : Intent

  /** "Try again", after a fault. */
  @Serializable
  @SerialName("retry")
  data object Retry : Intent

  @Serializable
  @SerialName("practise")
  data class Practise(val program: String?, val skills: List<String>, val now: Boolean = false) : Intent

  /** A set on one skill, begun on its page. */
  @Serializable
  @SerialName("drill")
  data class Drill(val skill: String) : Intent

  /** `minutes` null: the session that was left open. */
  @Serializable
  @SerialName("focus")
  data class Focus(val skill: String, val minutes: Int?) : Intent

  /** Shows the clock of a focus session, or puts it away. */
  @Serializable
  @SerialName("clock")
  data class Clock(val shown: Boolean) : Intent

  @Serializable
  @SerialName("pass")
  data object Pass : Intent

  @Serializable
  @SerialName("flag")
  data class Flag(val reason: String, val on: Boolean) : Intent

  @Serializable
  @SerialName("program")
  data class Program(val program: String, val on: Boolean) : Intent

  @Serializable
  @SerialName("exam")
  data class Exam(val program: String, val date: String?) : Intent

  /** Finds the level in this program, or in those that are on: begins it, or goes on with its open one. Then go to `Place.Question`. */
  @Serializable
  @SerialName("placement")
  data class Placement(val program: String?) : Intent

  @Serializable
  @SerialName("begin")
  data class Begin(val programs: List<String>, val exams: List<ExamDate>, val placement: Boolean) : Intent

  /** Each choice of a question shows its button for striking it out, or no longer does. */
  @Serializable
  @SerialName("strikeout")
  data class Strikeout(val on: Boolean) : Intent

  /**
   * Back while something lies over the question (`QuestionPart.layers`). `pull`: the gesture is held, `by` so much of
   * its way. `done`: what lies on top goes. `stop`: the gesture was taken back.
   */
  @Serializable
  @SerialName("back")
  data class Back(val move: String, val by: Float) : Intent

  @Serializable
  data class ExamDate(val program: String, val date: String)

  // Settings (#710).

  /** The sync folder: `choose`, `accept`, `stop`, `write`, `retry`. The first run sends the first three too. */
  @Serializable
  @SerialName("sync")
  data class Sync(val act: String) : Intent

  @Serializable
  @SerialName("rename")
  data class Rename(val name: String) : Intent

  @Serializable
  @SerialName("star")
  data class Star(val skill: String, val on: Boolean) : Intent

  @Serializable
  @SerialName("unflag")
  data class Unflag(val item: String) : Intent

  /** `all`, or the id of one skill. */
  @Serializable
  @SerialName("reset")
  data class Reset(val scope: String) : Intent

  /** What the `read` page shows: `sync`, or the key of a licence. `licences` reads their list again. */
  @Serializable
  @SerialName("read")
  data class Read(val what: String) : Intent
}
