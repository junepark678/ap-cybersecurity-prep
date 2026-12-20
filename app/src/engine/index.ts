import type { AnswersData, Attempt, Command, Dependencies, Engine, EngineEvent, EngineState, RejectReason, Result, SavedAttempt, Snapshot } from './types';
import { applyCommand } from './commands';
import { legacyPart } from './plan';
import { regresses } from './progress';
import { score } from './scoring';
import { changePhase, reconcile, type Events } from './time';
import { copy, freeze, record, validAttemptSnapshot, validClock, validSnapshot } from './validation';

export type * from './types';
export { choiceCommand } from './commands';
export { criterionId } from './criterion';
export { displayComposite } from './scoring';
export { isAnswered, parts as partLetters } from './validation';

// Only small clock and preference records are mutable in the draft. Edits
// replace the affected branch, sharing the rest of the frozen trees.
function draft(a: Attempt): Attempt {
  return {
    ...a, break: { ...a.break }, prefs: { ...a.prefs },
    sections: { I: { ...a.sections.I }, II: { ...a.sections.II } }
  };
}

function resumePhase(a: Attempt): Snapshot['phase'] {
  const { breakMinutes } = a.options;
  const first = legacyPart(breakMinutes);
  if (first.kind === 'module' && a.sections[first.module].status === 'notStarted')
    return { kind: 'sectionIntro', section: 'I' };
  const afterBreak = legacyPart(breakMinutes, 'break');
  for (const part of [first, afterBreak]) {
    if (part.kind !== 'module') continue;
    const section = a.sections[part.module];
    if (section.status === 'running') return { kind: 'question', section: part.module, index: section.index };
    if (section.status === 'notStarted') return { kind: 'break', ended: a.break.ended };
  }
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
  // Local progress guards ordinary restores, including memory-only sittings.
  // Only a validated storage read or accepted write establishes which locks
  // and deadlines must also hold when yielding to another owner.
  const latest = new Map<string, SavedAttempt>();
  const checkpoints = new Map<string, SavedAttempt>();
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
      if (state.attempt && !state.readOnly) latest.set(state.attempt.id, state.attempt);
      events.push({ type: 'changed', durable, flush });
    }
    if (reason) events.push({ type: 'commandRejected', command, reason });
    for (const event of events) {
      freeze(event);
      for (const listener of [...listeners]) listener(event);
    }
    return reason ? { ok: false, reason } : { ok: true };
  }

  function load(value: unknown, command: 'restore' | 'continueHere', source?: 'stored' | 'owner', answers?: AnswersData): Result {
    const reject = (reason: RejectReason) => publish(state, [], command, reason);
    if (command === 'restore' && state.readOnly) return reject('readOnly');
    if (command === 'restore' ? state.phase.kind !== 'home' : !state.readOnly) return reject('wrongPhase');
    if (!validSnapshot(value, getQuestions)) return reject('invalidPayload');
    const { phase, attempt: saved } = copy(value);
    if (command === 'continueHere' && saved?.id !== state.attempt?.id) return reject('invalidPayload');
    const known = saved ? latest.get(saved.id) : undefined;
    const owner = source === 'owner';
    const previous = owner && saved ? checkpoints.get(saved.id) ?? known : known;
    if (previous && saved) {
      if (previous.examId !== saved.examId || previous.examHash !== saved.examHash) return reject('invalidPayload');
      if (regresses(previous, saved, owner ? known : undefined)) return reject('sectionLocked');
    }
    const attempt = saved && draft({ ...saved, results: null });
    const events: Events = [];
    // Rebuild an open Results view before publishing the restore. Its synchronous
    // save can fail and revoke ownership before another command could run.
    const target = changePhase(events, state.phase, answers ? { kind: 'results' } : phase, 'restore');
    if (answers) {
      if (state.phase.kind !== 'results' || phase.kind !== 'finished' || !attempt) return reject('wrongPhase');
      const pack = getQuestions(attempt.examId);
      const results = pack && score(attempt, answers, pack);
      if (!results) return reject('invalidPayload');
      attempt.results = results;
      events.push({ type: 'scoreChanged' });
    }
    const now = clock.now();
    if (!validClock(now)) return reject('invalidPayload');
    // Apply the highest observation, including expiry during a failed
    // claim, to the owner's validated answers before accepting input.
    const observed = owner ? Math.max(now, known?.lastObservedNow ?? 0,
      command === 'continueHere' ? state.attempt!.lastObservedNow : 0) : now;
    // A resume or takeover can observe a durable lock and then fail to
    // save. Keep the validated record separate from the reconciled draft.
    if (saved && source) checkpoints.set(saved.id, freeze(saved));
    const current = attempt ? reconcile(attempt, target, observed, events) : target;
    return publish({ phase: current, attempt, readOnly: false }, events, command);
  }

  function dispatch(command: Command): Result {
    const malformed = !record(command) || typeof command.type !== 'string';
    if (state.readOnly) {
      if (!malformed && command.type === 'continueHere') return load(command.snapshot, 'continueHere', 'owner', command.answers);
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
    restore: (value, source) => load(value, 'restore', source),
    recordSaved({ attempt }) {
      checkpoints.set(attempt.id, freeze(attempt));
      latest.set(attempt.id, attempt);
    },
    // Listing and file validation must not start clocks, publish, or open results.
    inspectSnapshot(value, source) {
      const a = (value as Partial<Snapshot> | null)?.attempt;
      if (!a || typeof a.examId !== 'string' || typeof a.examHash !== 'string') return { status: 'unreadable' };
      const pack = getQuestions(a.examId);
      if (!pack || pack.exam !== a.examId || pack.exam_hash !== a.examHash) {
        if (!validAttemptSnapshot(value)) return { status: 'unreadable' };
        const status = !pack || pack.exam !== a.examId ? 'unknownExam' : 'examChanged';
        return { status, snapshot: value };
      }
      if (!validAttemptSnapshot(value, pack)) return { status: 'unreadable' };
      // The general engine also supports test clocks and custom allowances.
      // A portable sitting must be one that Practice Setup could start.
      if (source === 'import') {
        const o = a.options;
        if (o.clockOnExit !== 'runs' || o.breakMinutes !== pack.break_minutes ||
            (o.timing === 'untimed' && !o.allowEarlyEnd) || (o.timing === 'extended' &&
              (o.extendedMinutes.I !== Math.ceil(pack.section1.minutes * 1.5) ||
               o.extendedMinutes.II !== Math.ceil(pack.section2.minutes * 1.5)))) return { status: 'unreadable' };
      }
      return { status: 'ready', snapshot: value };
    },
    canReplace(previous, next) {
      const known = latest.get(next.attempt.id);
      // Revision order alone cannot authorize changing locked work or
      // clearing a judgment. Those edits belong to scoreCriterion.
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
