import { canFinishEarly, legacyPart } from './plan';
import type {
  Attempt, Command, Dependencies, EngineState, OptionId, Phase, QuestionPackage, RejectReason
} from './types';
import { begin, changePhase, end, initialSection, remainingMs, type Events } from './time';
import { copy, decision, isJson, option, parts, ratio, text, validOptions, validResponse } from './validation';
import { score, withScores } from './scoring';

type AnswerCommand = Extract<Command, { question: number }>;
type Work = Extract<Phase, { kind: 'question' | 'review' }>;

/** Convert an activation into an idempotent set or clear (DEC-33). */
export function choiceCommand(a: Attempt, question: number, option: OptionId): AnswerCommand {
  return a.questions[question]?.selected === option ? { type: 'clearOption', question } :
    { type: 'selectOption', question, option };
}

export function newAttempt(pack: QuestionPackage, id: string, now: number,
    { studentName, options }: Extract<Command, { type: 'startAttempt' }>): Attempt {
  return {
    id, examId: pack.exam, examHash: pack.exam_hash, studentName, options: copy(options),
    sections: {
      I: initialSection('I', pack.section1.minutes, options),
      II: initialSection('II', pack.section2.minutes, options)
    },
    questions: Object.fromEntries(pack.section1.questions.map(q =>
      [q.number, { selected: null, eliminated: [], marked: false }])),
    responses: Object.fromEntries(parts(pack).map(part =>
      [part, { v: 1, paragraphs: [{ indent: 0, runs: [] }] }])),
    annotations: {}, break: { deadline: null, ended: false, skipped: false, remainingSeconds: null },
    prefs: { eliminatorMode: false, dividerRatio: null, lineReader: false },
    decisions: {}, results: null, lastObservedNow: now
  };
}

function editQuestion(a: Attempt, phase: Work, c: AnswerCommand, events: Events): RejectReason | void {
  if (phase.section !== 'I') return 'sectionLocked';
  if (phase.kind !== 'question') return 'wrongPhase';
  const question = c.question;
  if (!Number.isInteger(question) || !Object.prototype.hasOwnProperty.call(a.questions, question)) return 'outOfRange';
  if ((c.type === 'selectOption' || c.type === 'setEliminated') && !option(c.option)) return 'invalidPayload';
  const old = a.questions[question];
  const q = { ...old };
  switch (c.type) {
    case 'selectOption':
      q.selected = c.option;
      if (q.eliminated.includes(c.option)) q.eliminated = q.eliminated.filter(id => id !== c.option);
      break;
    case 'clearOption': q.selected = null; break;
    case 'setEliminated':
      if (typeof c.eliminated !== 'boolean') return 'invalidPayload';
      if (q.eliminated.includes(c.option) === c.eliminated) return;
      q.eliminated = c.eliminated ? [...q.eliminated, c.option] : q.eliminated.filter(id => id !== c.option);
      if (c.eliminated && q.selected === c.option) q.selected = null;
      break;
    case 'setMarked':
      if (typeof c.marked !== 'boolean') return 'invalidPayload';
      q.marked = c.marked;
      break;
  }
  if (old.selected !== q.selected) events.push({ type: 'answerChanged', question });
  if (old.eliminated !== q.eliminated) events.push({ type: 'eliminationChanged', question });
  if (old.marked !== q.marked) events.push({ type: 'markChanged', question });
  a.questions = { ...a.questions, [question]: q };
}

function navigate(a: Attempt, state: EngineState, phase: Work, c: Command, events: Events): RejectReason | void {
  const { section } = phase;
  const s = a.sections[section];
  const size = Object.keys(section === 'I' ? a.questions : a.responses).length;
  if (c.type === 'openReview' || c.type === 'next') {
    if (phase.kind === 'review') return 'wrongPhase';
    if (c.type === 'openReview' || s.index === size - 1) {
      state.phase = changePhase(events, phase, { kind: 'review', section }, 'command');
      return;
    }
  }
  const index = c.type === 'goToQuestion' ? c.index : c.type === 'next' ? s.index + 1 :
    phase.kind === 'review' ? size - 1 : s.index - 1;
  if (!Number.isInteger(index) || index < 0 || index >= size) return 'outOfRange';
  if (phase.kind === 'question' && s.index === index) return;
  s.index = index;
  const to = { kind: 'question', section, index } as const;
  state.phase = phase.kind === 'review' ? changePhase(events, phase, to, 'command') : to;
  events.push({ type: 'positionChanged', section, index });
}

function work(a: Attempt, state: EngineState, phase: Work, c: Command, events: Events): RejectReason | void {
  const { section } = phase;
  const s = a.sections[section];
  switch (c.type) {
    case 'goToQuestion': case 'next': case 'back': case 'openReview':
      return navigate(a, state, phase, c, events);
    case 'endSection':
      if (phase.kind !== 'review') return 'wrongPhase';
      if (!canFinishEarly(a.options)) return 'notAllowedByOptions';
      if (c.confirmed !== true) return 'needsConfirmation';
      state.phase = end(a, phase, 'command', events);
      return;
    case 'startUnscheduledBreak':
      if (c.confirmed !== true) return 'needsConfirmation';
      state.phase = changePhase(events, phase, { kind: 'unscheduledBreak', section, returnTo: phase.kind }, 'command');
      return;
    case 'exitToHome':
      if (c.confirmed !== true) return 'needsConfirmation';
      if (a.options.clockOnExit === 'freezes' && s.timer.mode === 'deadline') {
        s.timer = { mode: 'frozen', remainingMs: remainingMs(s.timer.deadline, a.lastObservedNow) };
      }
      state.phase = changePhase(events, phase, { kind: 'home' }, 'command');
      return;
    case 'selectOption': case 'clearOption': case 'setEliminated': case 'setMarked':
      return editQuestion(a, phase, c, events);
    case 'setAnnotations': {
      if (phase.kind !== 'question') return 'wrongPhase';
      if (!text(c.scope) || c.scope === '__proto__' || !isJson(c.payload)) return 'invalidPayload';
      const scope = /^II?:/.test(c.scope) ? c.scope : section + ':' + c.scope;
      if (!text(scope.slice(scope.indexOf(':') + 1))) return 'invalidPayload';
      if (!scope.startsWith(section + ':')) return 'sectionLocked';
      a.annotations = { ...a.annotations, [scope]: copy(c.payload) };
      events.push({ type: 'annotationsChanged', scope });
      return;
    }
    case 'setResponse':
      if (phase.kind !== 'question' || section !== 'II') return 'wrongPhase';
      if (typeof c.part !== 'string' || !Object.prototype.hasOwnProperty.call(a.responses, c.part)) return 'outOfRange';
      if (!validResponse(c.doc)) return 'invalidPayload';
      a.responses = { ...a.responses, [c.part]: copy(c.doc) };
      events.push({ type: 'responseChanged', part: c.part });
      return;
    case 'setTimerHidden':
      if (typeof c.hidden !== 'boolean') return 'invalidPayload';
      if (s.timer.mode === 'untimed' || (c.hidden && s.fiveMinuteReached)) return 'notAllowedByOptions';
      if (s.timerHidden === c.hidden) return;
      s.timerHidden = c.hidden;
      events.push({ type: 'timerChanged', section });
      return;
    case 'dismissFiveMinuteNotice':
      if (!s.fiveMinuteReached) return 'wrongPhase';
      if (s.fiveMinuteNoticeDismissed) return;
      s.fiveMinuteNoticeDismissed = true;
      events.push({ type: 'timerChanged', section });
      return;
    case 'setPref':
      if (c.key === 'eliminatorMode' && section !== 'I') return 'sectionLocked';
      if (c.key === 'dividerRatio') {
        if (!ratio(c.value)) return 'invalidPayload';
      } else if ((c.key !== 'eliminatorMode' && c.key !== 'lineReader') || typeof c.value !== 'boolean') {
        return 'invalidPayload';
      }
      if (a.prefs[c.key] === c.value) return;
      a.prefs = { ...a.prefs, [c.key]: c.value };
      events.push({ type: 'prefChanged', key: c.key });
      return;
    default: return 'wrongPhase';
  }
}

/** Runs only on a private draft, after reconciling the clock. */
export function applyCommand(state: EngineState, c: Command, now: number, events: Events,
    deps: Dependencies): RejectReason | void {
  const { phase, attempt: a } = state;
  if (c.type === 'tick') return;
  if (c.type === 'setReadOnly') {
    if (!a || phase.kind === 'home') return 'wrongPhase';
    if (typeof c.readOnly !== 'boolean') return 'invalidPayload';
    state.readOnly = c.readOnly;
    return;
  }
  if (phase.kind === 'home') {
    if (c.type !== 'openSetup') return 'wrongPhase';
    if (!text(c.examId) || deps.getQuestions(c.examId)?.exam !== c.examId) return 'invalidPayload';
    state.attempt = null;
    state.phase = changePhase(events, phase, { kind: 'setup', examId: c.examId }, 'command');
    return;
  }
  if (phase.kind === 'setup') {
    if (c.type === 'cancelSetup') {
      state.phase = changePhase(events, phase, { kind: 'home' }, 'command');
      return;
    }
    if (c.type !== 'startAttempt') return 'wrongPhase';
    const pack = deps.getQuestions(phase.examId);
    if (!pack || pack.exam !== phase.examId || !text(c.studentName) || !validOptions(c.options)) return 'invalidPayload';
    const id = deps.newId();
    if (!text(id)) return 'invalidPayload';
    state.attempt = newAttempt(pack, id, now, c);
    state.phase = changePhase(events, phase, { kind: 'sectionIntro', section: 'I' }, 'command');
    return;
  }
  if (!a) return 'wrongPhase';
  if (c.type === 'skipBreak' || c.type === 'resumeAfterBreak') {
    const next = legacyPart(a.options.breakMinutes, 'break');
    if (next.kind !== 'module' || a.sections[next.module].status !== 'notStarted') return;
    if (phase.kind !== 'break' || (c.type === 'resumeAfterBreak' && !phase.ended)) return 'wrongPhase';
    a.break.skipped = !phase.ended;
    state.phase = begin(a, next.module, phase, events);
    return;
  }
  if (c.type === 'exitToHome' && (phase.kind === 'sectionIntro' ||
      (phase.kind === 'break' && events.some(e => e.type === 'timeUp')))) {
    if (c.confirmed !== true) return 'needsConfirmation';
    state.phase = changePhase(events, phase, { kind: 'home' }, 'command');
    return;
  }
  if (phase.kind === 'sectionIntro' && c.type === 'beginSection') {
    const first = legacyPart(a.options.breakMinutes);
    if (first.kind === 'module') state.phase = begin(a, first.module, phase, events);
    return;
  }
  if (phase.kind === 'unscheduledBreak' && c.type === 'endUnscheduledBreak') {
    const section = phase.section;
    state.phase = changePhase(events, phase, phase.returnTo === 'review' ? { kind: 'review', section } :
      { kind: 'question', section, index: a.sections[section].index }, 'command');
    return;
  }
  if (phase.kind === 'question' || phase.kind === 'review') return work(a, state, phase, c, events);
  if ((phase.kind === 'finished' || phase.kind === 'results') && c.type === 'exitToHome') {
    a.results = null;
    state.phase = changePhase(events, phase, { kind: 'home' }, 'command');
    return;
  }
  if (phase.kind === 'finished' && c.type === 'openResults') {
    const pack = deps.getQuestions(a.examId);
    if (!pack || pack.exam !== a.examId || pack.exam_hash !== a.examHash) return 'invalidPayload';
    const results = score(a, c.answers, pack);
    if (!results) return 'invalidPayload';
    a.results = results;
    state.phase = changePhase(events, phase, { kind: 'results' }, 'command');
    events.push({ type: 'scoreChanged' });
    return;
  }
  if (phase.kind === 'results' && c.type === 'scoreCriterion' && a.results) {
    if (!text(c.criterion) || !Object.prototype.hasOwnProperty.call(a.results.criteria, c.criterion)) return 'outOfRange';
    if (!decision(c.value)) return 'invalidPayload';
    if (a.results.criteria[c.criterion] === c.value) return;
    a.decisions = { ...a.decisions };
    if (c.value === null) delete a.decisions[c.criterion];
    else a.decisions[c.criterion] = c.value;
    a.results = withScores(a.results, { ...a.results.criteria, [c.criterion]: c.value });
    events.push({ type: 'scoreChanged' });
    return;
  }
  return 'wrongPhase';
}
