package dev.apcyprep.practice.shell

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
) {
  @Serializable
  data class Next(val id: String, val title: String, val band: Band, val program: ProgramRef)

  @Serializable
  data class Today(val answers: Int, val right: Int)

  @Serializable
  data class Due(val id: String, val title: String, val due: Int)
}

@Serializable
data class QuestionPart(
  val skill: SkillRef,
  val canPass: Boolean,
  val canFlag: Boolean,
  val flagged: Boolean,
  val sheet: Boolean,
  val unsaved: Boolean,
)

@Serializable
data class SkillsPart(val programs: List<ProgramRef>, val units: List<Unit>, val chosen: List<String>) {
  @Serializable
  data class Unit(val id: String, val title: String, val program: String, val skills: List<SkillRef>)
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

@Serializable
data class SettingsPart(val programs: List<Program>, val sync: Sync, val version: String) {
  @Serializable
  data class Program(val id: String, val title: String, val on: Boolean, val exam: String?)

  @Serializable
  data class Sync(val state: String, val at: Long?)
}

@Serializable
data class OnboardingPart(val programs: List<ProgramRef>, val placement: Int)

@Serializable
data class DocumentPart(val serial: Int)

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

  /** What a tap could not do: `open` the learner's record, `start` a set, `save` an answer. */
  @Serializable
  @SerialName("fault")
  data class Fault(val kind: String) : Signal
}

// ---- Intents: phone to engine -------------------------------------------------------------------------------------

@Serializable
data class Insets(val top: Float, val right: Float, val bottom: Float, val left: Float)

@Serializable
sealed interface Intent {
  @Serializable
  @SerialName("at")
  data class At(val page: String, val skill: String?, val serial: Int) : Intent

  @Serializable
  @SerialName("look")
  data class Look(val dark: Boolean, val colors: Map<String, String>, val insets: Insets) : Intent

  @Serializable
  @SerialName("length")
  data class Length(val length: Int) : Intent

  @Serializable
  @SerialName("start")
  data object Start : Intent

  /** "Try again", after a fault. */
  @Serializable
  @SerialName("retry")
  data object Retry : Intent

  @Serializable
  @SerialName("practise")
  data class Practise(val program: String?, val skills: List<String>) : Intent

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

  @Serializable
  @SerialName("begin")
  data class Begin(val programs: List<String>, val exams: List<ExamDate>, val placement: Boolean) : Intent

  @Serializable
  data class ExamDate(val program: String, val date: String)
}
