import type {
  AttemptSnapshot, Decision, Dependencies, OptionId, Phase, PracticeOptions, QuestionPackage, ResponseDoc, SavedAttempt,
  SectionId, Snapshot
} from './types';
import { minute, remainingMs, seconds } from './time';

export const copy = <T>(value: T): T => JSON.parse(JSON.stringify(value));

/** Freeze just the new branches of each published state. */
export function freeze<T>(value: T): T {
  if (value && typeof value === 'object' && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) freeze(child);
    Object.freeze(value);
  }
  return value;
}

export const record = (v: unknown) => v !== null && typeof v === 'object' && Object.getPrototypeOf(v) === Object.prototype;
export function fields(value: unknown, ...names: string[]): boolean {
  return record(value) && Object.keys(value as object).length === names.length &&
    names.every(name => Object.prototype.hasOwnProperty.call(value, name));
}

// Opaque annotations must survive a JSON round trip without coercion or data loss.
export function isJson(value: unknown, ancestors = new Set<unknown>()): boolean {
  if (value === null || typeof value === 'boolean' || typeof value === 'string') return true;
  if (typeof value !== 'object') return Number.isFinite(value);
  if (ancestors.has(value) || !(Array.isArray(value) || record(value))) return false;
  if (Array.isArray(value)) {
    const keys = Object.keys(value);
    if (keys.length !== value.length || keys.some((key, i) => key !== String(i))) return false;
  }
  ancestors.add(value);
  const valid = Object.values(value).every(entry => isJson(entry, ancestors));
  ancestors.delete(value);
  return valid;
}

export const maxPlanJsonValues = 60_000;
export const maxPlanStringLength = 64_000;
export const maxTypedResponseLength = 20_000;

/** V2 portable payload budget. Leave the legacy V1 validator unchanged. */
export function isBoundedPlanJson(value: unknown, maxValues = maxPlanJsonValues): boolean {
  let entriesLeft = maxValues;
  const ancestors = new Set<unknown>();
  function visit(node: unknown, depth: number): boolean {
    if (depth > 24 || --entriesLeft < 0) return false;
    if (typeof node === 'string') return node.length <= maxPlanStringLength;
    if (node === null || typeof node === 'boolean') return true;
    if (typeof node !== 'object') return Number.isFinite(node);
    if (ancestors.has(node) || !(Array.isArray(node) || record(node))) return false;
    const keys = Object.keys(node);
    if (keys.length > entriesLeft || (Array.isArray(node) &&
        (keys.length !== node.length || keys.some((key, i) => key !== String(i))))) return false;
    ancestors.add(node);
    const valid = keys.every(key => key.length <= maxPlanStringLength && visit((node as Record<string, unknown>)[key], depth + 1));
    ancestors.delete(node);
    return valid;
  }
  return visit(value, 0);
}

export const text = (v: unknown): v is string => typeof v === 'string' && v.trim().length > 0;
const bool = (v: unknown) => typeof v === 'boolean';
export const option = (v: unknown): v is OptionId => v === 'A' || v === 'B' || v === 'C' || v === 'D';
export const decision = (v: unknown): v is Decision => v === null || v === 0 || v === 1;
export const ratio = (v: unknown) => v === null || (typeof v === 'number' && v >= 0.3 && v <= 0.7);
export const ruleId = (v: unknown): v is string => typeof v === 'string' && v.length <= 64 && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(v);
// Keep millisecond resolution even after adding a section and a break to a Date.
const maxClock = 8_640_000_000_000_000;
const milliseconds = (n: number) => Number.isFinite(n) && n >= 0 && n <= Number.MAX_SAFE_INTEGER;
export const validClock = (n: number) => milliseconds(n) && n <= maxClock;
const integer = (n: number) => Number.isSafeInteger(n) && n >= 0;
export const parts = (pack: QuestionPackage) => [...new Set(pack.section2.parts.map(p => p.part))];

export function validOptions(o: PracticeOptions): boolean {
  if (!o || !bool(o.allowEarlyEnd) || !integer(o.breakMinutes) || o.breakMinutes > 60 ||
      (o.clockOnExit !== 'runs' && o.clockOnExit !== 'freezes')) return false;
  const keys = ['timing', 'breakMinutes', 'allowEarlyEnd', 'clockOnExit'];
  if (o.timing === 'extended') {
    return fields(o, ...keys, 'extendedMinutes') && fields(o.extendedMinutes, 'I', 'II') &&
      Object.values(o.extendedMinutes).every(m => integer(m) && m > 0 && m * minute <= Number.MAX_SAFE_INTEGER - maxClock - 60 * minute);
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
          ![...run.marks].every(m => marks.includes(m)) || new Set(run.marks).size !== run.marks.length ||
          (run.marks.includes('subscript') && run.marks.includes('superscript'))) return false;
      length += run.text.length;
    }
  }
  return length <= maxTypedResponseLength;
}

export function isAnswered(doc: ResponseDoc): boolean {
  return doc.paragraphs.some(p => p.runs.some(run => /\S/.test(run.text)));
}

// Rule names arrive with the answer package. Until then, check the visible
// part/subpart, the rule id grammar and the available number of points.
function validDecisions(a: SavedAttempt, pack: QuestionPackage | undefined, done: boolean): boolean {
  if (!record(a.decisions)) return false;
  const available = pack && new Map(pack.section2.parts.map(p => [[p.part, p.sub].filter(Boolean).join('.'), p.points]));
  for (const [id, value] of Object.entries(a.decisions)) {
    const dot = id.lastIndexOf('.');
    const part = id.slice(0, dot);
    if (!done || (value !== 0 && value !== 1) || dot < 1 || !ruleId(id.slice(dot + 1))) return false;
    if (!available) {
      if (!/^[A-Z](\.(i|ii|iii|iv|v|vi))?$/.test(part) || !a.responses[part[0]]) return false;
      continue;
    }
    const points = available.get(part);
    if (!points) return false;
    available.set(part, points - 1);
  }
  return true;
}

function sectionMinutes(a: SavedAttempt, pack: QuestionPackage | undefined, id: SectionId) {
  if (a.options.timing === 'extended') return a.options.extendedMinutes[id];
  return id === 'I' ? pack?.section1.minutes : pack?.section2.minutes;
}

function validSection(a: SavedAttempt, pack: QuestionPackage | undefined, id: SectionId, expected: string): boolean {
  const s = a.sections[id];
  if (!fields(s, 'status', 'index', 'timer', 'remainingSeconds', 'timerHidden', 'fiveMinuteReached',
      'fiveMinuteNoticeDismissed', 'endedBy') || s.status !== expected ||
      !integer(s.index) || s.index >= Object.keys(id === 'I' ? a.questions : a.responses).length ||
      !bool(s.timerHidden) || !bool(s.fiveMinuteReached) || !bool(s.fiveMinuteNoticeDismissed) ||
      (s.fiveMinuteReached ? s.timerHidden : s.fiveMinuteNoticeDismissed)) return false;
  if (expected === 'ended' ? s.endedBy !== 'student' && s.endedBy !== 'timeUp' : s.endedBy !== null) return false;
  const t = s.timer;
  if (!record(t)) return false;
  if (expected === 'notStarted' && (s.index !== 0 || s.fiveMinuteReached || s.timerHidden)) return false;
  if (a.options.timing === 'untimed') {
    return fields(t, 'mode') && t.mode === 'untimed' && s.remainingSeconds === null && s.endedBy !== 'timeUp' &&
      !s.fiveMinuteReached && !s.timerHidden;
  }
  if (s.endedBy === 'student' && !a.options.allowEarlyEnd) return false;
  const minutes = sectionMinutes(a, pack, id);
  if (s.remainingSeconds === null || !integer(s.remainingSeconds) ||
      (minutes !== undefined && s.remainingSeconds > minutes * 60) ||
      (s.remainingSeconds === 0) !== (s.endedBy === 'timeUp')) return false;
  if (expected === 'notStarted' && (t.mode !== 'frozen' || s.remainingSeconds % 60 !== 0 ||
      (minutes !== undefined && s.remainingSeconds !== minutes * 60))) return false;
  if ((expected === 'running' || s.endedBy === 'student') && s.fiveMinuteReached !== (s.remainingSeconds <= 300)) return false;
  if (t.mode === 'frozen') {
    return fields(t, 'mode', 'remainingMs') && milliseconds(t.remainingMs) &&
      seconds(t.remainingMs) === s.remainingSeconds && (expected === 'notStarted'
        ? t.remainingMs === s.remainingSeconds * 1000
        : expected === 'running' && a.options.clockOnExit === 'freezes');
  }
  if (t.mode !== 'deadline' || !fields(t, 'mode', 'deadline') || !milliseconds(t.deadline)) return false;
  // Section I's final display is fixed at the break anchor. A finished
  // attempt stops observing time as soon as Section II locks.
  if (id === 'I' && expected === 'ended') {
    if (a.break.deadline === null) return false;
    const offset = a.options.breakMinutes * minute;
    if (s.endedBy === 'timeUp') return a.break.deadline === t.deadline + offset;
    return seconds(remainingMs(t.deadline + offset, a.break.deadline)) === s.remainingSeconds;
  }
  return seconds(remainingMs(t.deadline, a.lastObservedNow)) === s.remainingSeconds;
}

// A snapshot stores the displayed break second, not the precise skip instant.
// Replay the two monotone clock calculations to find a possible instant.
// Inverting rounded deadlines by subtraction can lose the last tick of a break.
function possibleSkip(end: number, displayed: number, now: number, duration: number,
    deadline: number, canPause: boolean): boolean {
  let low = 0;
  let high = Math.min(end, now);
  for (;;) {
    const at = low + (high - low) / 2;
    const remaining = seconds(remainingMs(end, at));
    const finish = at + duration;
    if (remaining === displayed && (canPause ? finish <= deadline : finish === deadline)) return true;
    if (at === low || at === high) {
      return [low, high].some(t => seconds(remainingMs(end, t)) === displayed &&
        (canPause ? t + duration <= deadline : t + duration === deadline));
    }
    if (remaining > displayed || (!canPause && finish < deadline)) low = at;
    else high = at;
  }
}

function validProgress(a: SavedAttempt, phase: Phase, pack?: QuestionPackage): boolean {
  const active = phase.kind === 'question' || phase.kind === 'review' || phase.kind === 'unscheduledBreak';
  const done = phase.kind === 'finished';
  if (active && phase.section !== 'I' && phase.section !== 'II') return false;
  switch (phase.kind) {
    case 'sectionIntro': if (phase.section !== 'I' || !fields(phase, 'kind', 'section')) return false; break;
    case 'question': if (!fields(phase, 'kind', 'section', 'index') || phase.index !== a.sections[phase.section]?.index) return false; break;
    case 'unscheduledBreak': if (!fields(phase, 'kind', 'section', 'returnTo') ||
      (phase.returnTo !== 'question' && phase.returnTo !== 'review')) return false; break;
    case 'review': if (!fields(phase, 'kind', 'section')) return false; break;
    case 'break': if (!fields(phase, 'kind', 'ended') || phase.ended !== a.break.ended) return false; break;
    case 'finished': break;
    default: return false;
  }
  if (done && !fields(phase, 'kind')) return false;
  if (!validDecisions(a, pack, done)) return false;
  const first = phase.kind === 'sectionIntro' ? 'notStarted' : active && phase.section === 'I' ? 'running' : 'ended';
  const second = done ? 'ended' : active && phase.section === 'II' ? 'running' : 'notStarted';
  if (!validSection(a, pack, 'I', first) || !validSection(a, pack, 'II', second)) return false;
  if (first === 'notStarted' && (Object.values(a.questions).some(q => q.selected || q.marked || q.eliminated.length) ||
      Object.keys(a.annotations).length || a.prefs.eliminatorMode || a.prefs.lineReader || a.prefs.dividerRatio !== null)) return false;
  if (second === 'notStarted' && (Object.keys(a.annotations).some(k => k.startsWith('II:')) ||
      Object.values(a.responses).some(doc => doc.paragraphs.length !== 1 ||
        doc.paragraphs[0].indent !== 0 || doc.paragraphs[0].runs.length !== 0))) return false;
  if (active && a.sections[phase.section].timer.mode === 'frozen' && phase.kind !== 'question') return false;
  const b = a.break;
  if (!bool(b.ended) || !bool(b.skipped) || (b.ended && b.skipped)) return false;
  if (first !== 'ended') return b.deadline === null && !b.ended && !b.skipped && b.remainingSeconds === null;
  if (b.deadline === null || !milliseconds(b.deadline) || b.remainingSeconds === null || !integer(b.remainingSeconds) ||
      b.remainingSeconds > a.options.breakMinutes * 60 || b.ended !== (b.remainingSeconds === 0) ||
      a.prefs.eliminatorMode) return false;
  const duration = a.options.breakMinutes * minute;
  const anchor = b.deadline - duration;
  if (anchor < 0 || b.deadline > a.lastObservedNow + duration) return false;
  if (phase.kind === 'break') {
    return !b.skipped && a.prefs.dividerRatio === null && b.remainingSeconds === seconds(remainingMs(b.deadline, a.lastObservedNow));
  }
  if ((!b.ended && !b.skipped) || (b.ended && b.deadline > a.lastObservedNow)) return false;
  const two = a.sections.II.timer;
  if (b.remainingSeconds < seconds(remainingMs(b.deadline, a.lastObservedNow))) return false;
  if (two.mode !== 'untimed') {
    const minutes = sectionMinutes(a, pack, 'II');
    if (minutes === undefined) return true; // A recovery export has no standard duration to check.
    // A pause can only move the effective start later. The rounded break
    // display bounds the earliest possible skip, even after multiple pauses.
    const deadline = two.mode === 'deadline' ? two.deadline : a.lastObservedNow + two.remainingMs;
    if (!b.skipped) return deadline >= b.deadline + minutes * minute;
    return possibleSkip(b.deadline, b.remainingSeconds, a.lastObservedNow, minutes * minute,
      deadline, a.options.clockOnExit === 'freezes');
  }
  return true;
}

/** Validate before replacing live state. The loader owns the question package. */
export function validSnapshot(value: unknown, getQuestions: Dependencies['getQuestions']): value is Snapshot {
  const a = (value as Partial<Snapshot> | null)?.attempt;
  if (a !== null) {
    if (!text(a?.examId)) return false;
    const pack = getQuestions(a.examId);
    return !!pack && validAttemptSnapshot(value, pack);
  }
  if (!fields(value, 'version', 'phase', 'attempt') || !isJson(value)) return false;
  const { version, phase } = value as Snapshot;
  if (version !== 1 || !record(phase)) return false;
  return (phase.kind === 'home' && fields(phase, 'kind')) ||
    (phase.kind === 'setup' && fields(phase, 'kind', 'examId') && text(phase.examId) && getQuestions(phase.examId)?.exam === phase.examId);
}

/** Without a matching package, only establish readability for recovery export. */
export function validAttemptSnapshot(value: unknown, pack?: QuestionPackage): value is AttemptSnapshot {
  if (!fields(value, 'version', 'phase', 'attempt') || !isJson(value)) return false;
  const { version, attempt: a, phase } = value as Snapshot;
  if (version !== 1 || !record(phase) || !a) return false;
  if (!fields(a, 'id', 'examId', 'examHash', 'studentName', 'options', 'sections', 'questions', 'annotations',
      'responses', 'break', 'prefs', 'decisions', 'lastObservedNow') || !text(a.id) || !text(a.studentName) ||
      !text(a.examId) || !text(a.examHash) || !validOptions(a.options) || !validClock(a.lastObservedNow)) return false;
  if (!fields(a.sections, 'I', 'II') || !fields(a.break, 'deadline', 'ended', 'skipped', 'remainingSeconds') ||
      !fields(a.prefs, 'eliminatorMode', 'lineReader', 'dividerRatio') || !bool(a.prefs.lineReader) ||
      !bool(a.prefs.eliminatorMode) || !ratio(a.prefs.dividerRatio)) return false;
  if (a.break.deadline !== null && !milliseconds(a.break.deadline)) return false;
  if (pack) {
    if (pack.exam !== a.examId || pack.exam_hash !== a.examHash ||
        !fields(a.questions, ...pack.section1.questions.map(q => String(q.number))) ||
        !fields(a.responses, ...parts(pack))) return false;
  } else if (!record(a.questions) || !Object.keys(a.questions).every((key, i) => key === String(i + 1)) ||
      !record(a.responses) || !Object.keys(a.responses).every(key => /^[A-Z]$/.test(key))) return false;
  for (const q of Object.values(a.questions)) {
    if (!fields(q, 'selected', 'eliminated', 'marked') || !bool(q.marked) ||
        !Array.isArray(q.eliminated) || !q.eliminated.every(option) || new Set(q.eliminated).size !== q.eliminated.length ||
        (q.selected !== null && (!option(q.selected) || q.eliminated.includes(q.selected)))) return false;
  }
  return Object.values(a.responses).every(validResponse) &&
    record(a.annotations) && Object.keys(a.annotations).every(k => /^II?:/.test(k) && text(k.slice(k.indexOf(':') + 1))) && validProgress(a, phase, pack);
}
