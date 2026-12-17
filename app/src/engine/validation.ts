import type {
  Attempt, Decision, Dependencies, OptionId, Phase, PracticeOptions, QuestionPackage, ResponseDoc, Results,
  SectionId, Snapshot, Tally
} from './types';
import { initialSection, seconds } from './time';
import { withScores } from './scoring';

export const copy = <T>(value: T): T => JSON.parse(JSON.stringify(value));

/** Freeze just the new branches of each published state. */
export function freeze<T>(value: T): T {
  if (value && typeof value === 'object' && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) freeze(child);
    Object.freeze(value);
  }
  return value;
}

const record = (v: unknown) => v !== null && typeof v === 'object' && Object.getPrototypeOf(v) === Object.prototype;
export function fields(value: unknown, ...names: string[]): boolean {
  return record(value) && Object.keys(value as object).length === names.length &&
    names.every(name => Object.prototype.hasOwnProperty.call(value, name));
}

// Opaque annotations must survive a JSON round trip without coercion or data loss.
export function isJson(value: unknown, ancestors = new Set<unknown>()): boolean {
  if (value === null || typeof value === 'boolean' || typeof value === 'string') return true;
  if (typeof value !== 'object') return Number.isFinite(value);
  if (ancestors.has(value) || !(Array.isArray(value) || record(value))) return false;
  ancestors.add(value);
  const valid = Object.values(value).every(entry => isJson(entry, ancestors));
  ancestors.delete(value);
  return valid;
}

export const text = (v: unknown): v is string => typeof v === 'string' && v.trim().length > 0;
const bool = (v: unknown) => typeof v === 'boolean';
export const option = (v: unknown): v is OptionId => v === 'A' || v === 'B' || v === 'C' || v === 'D';
export const decision = (v: unknown): v is Decision => v === null || v === 0 || v === 1;
export const ratio = (v: unknown) => v === null || (typeof v === 'number' && v >= 0.3 && v <= 0.7);
const integer = (n: number) => Number.isSafeInteger(n) && n >= 0;
export const parts = (pack: QuestionPackage) => [...new Set(pack.section2.parts.map(p => p.part))];

export function validOptions(o: PracticeOptions): boolean {
  if (!o || !bool(o.allowEarlyEnd) || !integer(o.breakMinutes) || o.breakMinutes > 60 ||
      (o.clockOnExit !== 'runs' && o.clockOnExit !== 'freezes')) return false;
  const keys = ['timing', 'breakMinutes', 'allowEarlyEnd', 'clockOnExit'];
  if (o.timing === 'extended') {
    return fields(o, ...keys, 'extendedMinutes') && fields(o.extendedMinutes, 'I', 'II') &&
      Object.values(o.extendedMinutes).every(m => integer(m) && m > 0 && Number.isSafeInteger(m * 60000));
  }
  return fields(o, ...keys) && (o.timing === 'standard' || o.timing === 'untimed');
}

const marks = ['bold', 'italic', 'underline', 'subscript', 'superscript'];
export function validResponse(doc: ResponseDoc): boolean {
  if (!fields(doc, 'v', 'paragraphs') || doc.v !== 1 || !Array.isArray(doc.paragraphs) || !doc.paragraphs.length) return false;
  let length = doc.paragraphs.length - 1;
  for (const p of doc.paragraphs) {
    if (!fields(p, 'indent', 'runs') || !integer(p.indent) || !Array.isArray(p.runs)) return false;
    for (const run of p.runs) {
      if (!fields(run, 'text', 'marks') || typeof run.text !== 'string' || !Array.isArray(run.marks) ||
          !run.marks.every(m => marks.includes(m)) || new Set(run.marks).size !== run.marks.length ||
          (run.marks.includes('subscript') && run.marks.includes('superscript'))) return false;
      length += run.text.length;
    }
  }
  return length <= 20_000;
}

export function isAnswered(doc: ResponseDoc): boolean {
  return doc.paragraphs.some(p => p.runs.some(run => /\S/.test(run.text)));
}

function validResults(r: Results, pack: QuestionPackage): boolean {
  const tally = (v: Tally) => fields(v, 'correct', 'total') && integer(v.correct) && integer(v.total) && v.correct <= v.total;
  if (!fields(r, 'mcq', 'byUnit', 'bySkill', 'bySkillCategory', 'criteria', 'frqPoints', 'composite') ||
      !tally(r.mcq) || r.mcq.total !== pack.section1.questions.length || !record(r.criteria) ||
      !Object.values(r.criteria).every(decision) ||
      Object.keys(r.criteria).length !== pack.section2.parts.reduce((n, p) => n + p.points, 0)) return false;
  for (const group of [r.byUnit, r.bySkill, r.bySkillCategory]) {
    if (!record(group) || !Object.values(group).every(tally)) return false;
    for (const key of ['correct', 'total'] as const) {
      if (Object.values(group).reduce((n, t) => n + t[key], 0) !== r.mcq[key]) return false;
    }
  }
  const calculated = withScores(r, r.criteria);
  return r.composite === calculated.composite && r.frqPoints === calculated.frqPoints;
}

function validSection(a: Attempt, pack: QuestionPackage, id: SectionId, expected: string): boolean {
  const s = a.sections[id];
  if (!fields(s, 'status', 'index', 'timer', 'remainingSeconds', 'timerHidden', 'fiveMinuteReached',
      'fiveMinuteNoticeDismissed', 'endedBy') || s.status !== expected ||
      !integer(s.index) || s.index >= (id === 'I' ? pack.section1.questions.length : parts(pack).length) ||
      !bool(s.timerHidden) || !bool(s.fiveMinuteReached) || !bool(s.fiveMinuteNoticeDismissed) ||
      (s.fiveMinuteReached ? s.timerHidden : s.fiveMinuteNoticeDismissed)) return false;
  if (expected === 'ended' ? s.endedBy !== 'student' && s.endedBy !== 'timeUp' : s.endedBy !== null) return false;
  const t = s.timer;
  if (!record(t)) return false;
  const initial = initialSection(id, id === 'I' ? pack.section1.minutes : pack.section2.minutes, a.options);
  if (expected === 'notStarted' && (s.index !== 0 || s.fiveMinuteReached || s.timerHidden ||
      s.remainingSeconds !== initial.remainingSeconds || t.mode !== initial.timer.mode)) return false;
  if (a.options.timing === 'untimed') {
    return fields(t, 'mode') && t.mode === 'untimed' && s.remainingSeconds === null && s.endedBy !== 'timeUp' &&
      !s.fiveMinuteReached && !s.timerHidden;
  }
  if (s.remainingSeconds === null || !integer(s.remainingSeconds) || s.remainingSeconds > initial.remainingSeconds! ||
      (s.remainingSeconds === 0) !== (s.endedBy === 'timeUp')) return false;
  if (expected === 'running' && s.fiveMinuteReached !== (s.remainingSeconds <= 300)) return false;
  if (t.mode === 'frozen') {
    return fields(t, 'mode', 'remainingMs') && integer(t.remainingMs) && seconds(t.remainingMs) === s.remainingSeconds &&
      (expected === 'notStarted' || (expected === 'running' && a.options.clockOnExit === 'freezes'));
  }
  return t.mode === 'deadline' && fields(t, 'mode', 'deadline') && integer(t.deadline) &&
    (expected === 'ended' || seconds(t.deadline - a.lastObservedNow) === s.remainingSeconds);
}

function validProgress(a: Attempt, phase: Phase, pack: QuestionPackage): boolean {
  const active = phase.kind === 'question' || phase.kind === 'review' || phase.kind === 'unscheduledBreak';
  const done = phase.kind === 'finished' || phase.kind === 'results';
  if (active && phase.section !== 'I' && phase.section !== 'II') return false;
  switch (phase.kind) {
    case 'sectionIntro': if (phase.section !== 'I' || !fields(phase, 'kind', 'section')) return false; break;
    case 'question': if (!fields(phase, 'kind', 'section', 'index') || phase.index !== a.sections[phase.section]?.index) return false; break;
    case 'unscheduledBreak': if (!fields(phase, 'kind', 'section', 'returnTo') ||
      (phase.returnTo !== 'question' && phase.returnTo !== 'review')) return false; break;
    case 'review': if (!fields(phase, 'kind', 'section')) return false; break;
    case 'break': if (!fields(phase, 'kind', 'ended') || phase.ended !== a.break.ended) return false; break;
    case 'results': if (a.results === null) return false; break;
    case 'finished': break;
    default: return false;
  }
  if (done && !fields(phase, 'kind')) return false;
  if (a.results !== null && (!done || !validResults(a.results, pack))) return false;
  const first = phase.kind === 'sectionIntro' ? 'notStarted' : active && phase.section === 'I' ? 'running' : 'ended';
  const second = done ? 'ended' : active && phase.section === 'II' ? 'running' : 'notStarted';
  if (!validSection(a, pack, 'I', first) || !validSection(a, pack, 'II', second)) return false;
  const b = a.break;
  if (!bool(b.ended) || !bool(b.skipped) || (b.ended && b.skipped)) return false;
  if (first !== 'ended') return b.deadline === null && !b.ended && !b.skipped && b.remainingSeconds === null;
  if (b.deadline === null || !integer(b.deadline) || b.remainingSeconds === null || !integer(b.remainingSeconds) ||
      b.ended !== (b.remainingSeconds === 0) || a.prefs.eliminatorMode) return false;
  return phase.kind === 'break' ? !b.skipped && b.remainingSeconds === seconds(b.deadline - a.lastObservedNow) :
    b.ended || b.skipped;
}

/** Validate before replacing live state. The loader owns the question package. */
export function validSnapshot(value: unknown, getQuestions: Dependencies['getQuestions']): value is Snapshot {
  if (!fields(value, 'version', 'phase', 'attempt') || !isJson(value)) return false;
  const { version, attempt: a, phase } = value as Snapshot;
  if (version !== 1 || !record(phase)) return false;
  if (a === null) return (phase.kind === 'home' && fields(phase, 'kind')) ||
    (phase.kind === 'setup' && fields(phase, 'kind', 'examId') && text(phase.examId) && !!getQuestions(phase.examId));
  if (!fields(a, 'id', 'examId', 'examHash', 'studentName', 'options', 'sections', 'questions', 'annotations',
      'responses', 'break', 'prefs', 'results', 'lastObservedNow') || !text(a.id) || !text(a.studentName) ||
      !text(a.examId) || !validOptions(a.options) || !integer(a.lastObservedNow)) return false;
  const pack = getQuestions(a.examId);
  if (!pack || pack.exam !== a.examId || pack.exam_hash !== a.examHash ||
      !fields(a.sections, 'I', 'II') || !fields(a.break, 'deadline', 'ended', 'skipped', 'remainingSeconds') ||
      !fields(a.prefs, 'eliminatorMode', 'lineReader', 'dividerRatio') || !bool(a.prefs.lineReader) ||
      !bool(a.prefs.eliminatorMode) || !ratio(a.prefs.dividerRatio)) return false;
  if (!fields(a.questions, ...pack.section1.questions.map(q => String(q.number)))) return false;
  for (const q of Object.values(a.questions)) {
    if (!fields(q, 'selected', 'eliminated', 'marked') || !bool(q.marked) ||
        !Array.isArray(q.eliminated) || !q.eliminated.every(option) || new Set(q.eliminated).size !== q.eliminated.length ||
        (q.selected !== null && (!option(q.selected) || q.eliminated.includes(q.selected)))) return false;
  }
  return fields(a.responses, ...parts(pack)) && Object.values(a.responses).every(validResponse) &&
    record(a.annotations) && Object.keys(a.annotations).every(k => /^II?:./.test(k)) && validProgress(a, phase, pack);
}
