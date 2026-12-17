import type { Attempt, Command, Dependencies, Engine, EngineEvent, EngineState, RejectReason, Result, Snapshot } from './types';
import { applyCommand } from './commands';
import { regresses } from './progress';
import { changePhase, reconcile, type Events } from './time';
import { copy, freeze, record, validClock, validSnapshot } from './validation';

export type * from './types';
export { choiceCommand } from './commands';
export { criterionId, displayComposite } from './scoring';
export { isAnswered } from './validation';

// Only small clock and preference records are mutable in the draft. Edits
// replace the affected branch, sharing the rest of the frozen trees.
function draft(a: Attempt): Attempt {
  return {
    ...a, break: { ...a.break }, prefs: { ...a.prefs },
    sections: { I: { ...a.sections.I }, II: { ...a.sections.II } }
  };
}

function resumePhase(a: Attempt): Snapshot['phase'] {
  if (a.sections.I.status === 'notStarted') return { kind: 'sectionIntro', section: 'I' };
  for (const section of ['I', 'II'] as const) {
    const s = a.sections[section];
    if (s.status === 'running') return { kind: 'question', section, index: s.index };
  }
  if (a.sections.II.status === 'notStarted') return { kind: 'break', ended: a.break.ended };
  return { kind: 'finished' };
}

// Only commands tied to the expiring section lose the race. In particular,
// Exit, Skip and Resume must run against the newly reconciled state.
const sectionCommands = new Set<Command['type']>([
  'goToQuestion', 'next', 'back', 'openReview', 'endSection', 'selectOption', 'clearOption',
  'setEliminated', 'setMarked', 'setAnnotations', 'setResponse', 'setTimerHidden',
  'dismissFiveMinuteNotice', 'startUnscheduledBreak', 'endUnscheduledBreak'
]);

type Source = Extract<EngineEvent, { type: 'commandRejected' }>['command'];

export function createEngine(deps: Dependencies): Engine {
  const { clock, getQuestions } = deps;
  let state: EngineState = freeze({ phase: { kind: 'home' }, readOnly: false, attempt: null });
  const latest = new Map<string, Attempt>();
  const listeners = new Set<(event: EngineEvent) => void>();

  function on<T extends EngineEvent['type']>(type: T, handler: (event: Extract<EngineEvent, { type: T }>) => void) {
    const listener = (event: EngineEvent) => {
      if (event.type === type) handler(event as Extract<EngineEvent, { type: T }>);
    };
    listeners.add(listener);
    return () => { listeners.delete(listener); };
  }

  function publish(next: EngineState, events: Events, command: Source, reason?: RejectReason | void): Result {
    if (events.length || state.readOnly !== next.readOnly || state.attempt?.lastObservedNow !== next.attempt?.lastObservedNow) {
      const flush = events.some(e => e.type === 'phaseChanged' || e.type === 'positionChanged');
      const durable = events.some(e => {
        if (e.type !== 'timerChanged') return true;
        const before = state.attempt?.sections[e.section], after = next.attempt?.sections[e.section];
        return before?.timerHidden !== after?.timerHidden ||
          before?.fiveMinuteNoticeDismissed !== after?.fiveMinuteNoticeDismissed;
      });
      state = freeze(next);
      if (state.attempt) latest.set(state.attempt.id, state.attempt);
      events.push({ type: 'changed', durable, flush });
    }
    if (reason) events.push({ type: 'commandRejected', command, reason });
    for (const event of events) {
      freeze(event);
      for (const listener of [...listeners]) listener(event);
    }
    return reason ? { ok: false, reason } : { ok: true };
  }

  function load(value: unknown, command: 'restore' | 'continueHere'): Result {
    const reject = (reason: RejectReason) => publish(state, [], command, reason);
    if (command === 'restore' && state.readOnly) return reject('readOnly');
    if (command === 'restore' ? state.phase.kind !== 'home' : !state.readOnly) return reject('wrongPhase');
    if (!validSnapshot(value, getQuestions)) return reject('invalidPayload');
    const { phase, attempt: saved } = copy(value);
    if (command === 'continueHere' && saved?.id !== state.attempt?.id) return reject('invalidPayload');
    const previous = saved && latest.get(saved.id);
    if (previous && saved) {
      if (previous.examId !== saved.examId || previous.examHash !== saved.examHash) return reject('invalidPayload');
      // An idle window may have observed more ticks than the last durable
      // record. Catch up that clock without accepting changed locks or latches.
      if (command === 'continueHere' && phase.kind !== 'finished') {
        saved.lastObservedNow = Math.max(previous.lastObservedNow, saved.lastObservedNow);
      }
      if (regresses(previous, saved)) return reject('sectionLocked');
    }
    const attempt = saved && { ...saved, results: null };
    const events: Events = [];
    changePhase(events, state.phase, phase, 'restore');
    const now = clock.now();
    if (!validClock(now)) return reject('invalidPayload');
    const current = attempt ? reconcile(attempt, phase, now, events) : phase;
    return publish({ phase: current, attempt, readOnly: false }, events, command);
  }

  function dispatch(command: Command): Result {
    const malformed = !record(command) || typeof command.type !== 'string';
    if (state.readOnly) {
      if (!malformed && command.type === 'continueHere') return load(command.snapshot, 'continueHere');
      return publish(state, [], malformed ? 'unknown' : command.type, 'readOnly');
    }
    const now = clock.now();
    if (!validClock(now)) return publish(state, [], malformed ? 'unknown' : command.type, 'invalidPayload');
    const events: Events = [];
    const next = { ...state };
    if (state.attempt && state.phase.kind !== 'home') {
      next.attempt = draft(state.attempt);
      next.phase = reconcile(next.attempt, state.phase, now, events);
    }
    if (malformed) return publish(next, events, 'unknown', 'invalidPayload');
    const expired = events.some(e => e.type === 'timeUp');
    const reason = expired && sectionCommands.has(command.type)
      ? 'timeExpired' : applyCommand(next, command, now, events, deps);
    if (command.type === 'startAttempt' && !reason && next.attempt && latest.has(next.attempt.id)) {
      return publish(state, [], command.type, 'invalidPayload');
    }
    return publish(next, events, command.type, reason);
  }

  return {
    dispatch, on, getState: () => state,
    subscribe: listener => on('changed', listener),
    restore: value => load(value, 'restore'),
    // Listing and file validation must not start clocks, publish, or open results.
    inspectSnapshot(value) {
      const a = (value as Partial<Snapshot> | null)?.attempt;
      if (!a || typeof a.examId !== 'string' || typeof a.examHash !== 'string') return { status: 'unreadable' };
      const pack = getQuestions(a.examId);
      if (!pack || pack.exam !== a.examId) return { status: 'unknownExam' };
      if (pack.exam_hash !== a.examHash) return { status: 'examChanged' };
      if (!validSnapshot(value, getQuestions)) return { status: 'unreadable' };
      return { status: 'ready', snapshot: { ...value, attempt: a } };
    },
    canReplace(previous, next) {
      const known = latest.get(next.attempt.id);
      // Portable files have no trusted revision. They may add scores, but
      // changing or clearing an existing decision belongs to scoreCriterion.
      return [previous?.attempt, known].every(old => !old || (!regresses(old, next.attempt) &&
        Object.entries(old.decisions).every(([id, n]) => next.attempt.decisions[id] === n)));
    },
    snapshot(): Snapshot {
      const { attempt, phase } = state;
      // DEC-29 reopens the last working position after an explicit exit.
      // Scores must be rebuilt from the answer package on re-entry.
      const durable = phase.kind === 'results' ? { kind: 'finished' } as const :
        phase.kind === 'home' && attempt ? resumePhase(attempt) : phase;
      if (!attempt) return copy({ version: 1, phase: durable, attempt: null });
      const { results: _results, ...saved } = attempt;
      return copy({ version: 1, phase: durable, attempt: saved });
    }
  };
}
