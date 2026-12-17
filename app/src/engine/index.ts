import type { Attempt, Command, Dependencies, Engine, EngineEvent, EngineState, Phase, RejectReason, Result, Snapshot } from './types';
import { applyCommand } from './commands';
import { changePhase, reconcile, type Events } from './time';
import { copy, freeze, validSnapshot } from './validation';

export type * from './types';
export { choiceCommand } from './commands';
export { criterionId, displayComposite } from './scoring';
export { isAnswered } from './validation';

function randomId(): string {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, '0')).join('');
}

// Only small clock and preference records are mutable in the draft. Edits
// replace the affected branch, sharing the rest of the frozen trees.
function draft(a: Attempt): Attempt {
  return {
    ...a, break: { ...a.break }, prefs: { ...a.prefs },
    sections: { I: { ...a.sections.I }, II: { ...a.sections.II } }
  };
}

function resumePhase(a: Attempt): Phase {
  for (const section of ['I', 'II'] as const) {
    const s = a.sections[section];
    if (s.status === 'running') return { kind: 'question', section, index: s.index };
  }
  return { kind: 'finished' };
}

function regresses(previous: Attempt, next: Attempt): boolean {
  return (['I', 'II'] as const).some(id => {
    const before = previous.sections[id].status;
    const after = next.sections[id].status;
    return (before === 'ended' && after !== 'ended') || (before === 'running' && after === 'notStarted');
  });
}

export function createEngine({ clock = Date, newId = randomId, getQuestions }: Dependencies): Engine {
  const deps = { clock, newId, getQuestions };
  let state: EngineState = freeze({ phase: { kind: 'home' }, readOnly: false, attempt: null });
  const listeners = new Set<(event: EngineEvent) => void>();

  function on<T extends EngineEvent['type']>(type: T, handler: (event: Extract<EngineEvent, { type: T }>) => void) {
    const listener = (event: EngineEvent) => {
      if (event.type === type) handler(event as Extract<EngineEvent, { type: T }>);
    };
    listeners.add(listener);
    return () => { listeners.delete(listener); };
  }

  function publish(next: EngineState, events: Events, command: Command['type'] | 'restore', reason?: RejectReason | void): Result {
    if (events.length || state.readOnly !== next.readOnly || state.attempt?.lastObservedNow !== next.attempt?.lastObservedNow) {
      state = freeze(next);
      events.push({ type: 'changed' });
    }
    if (reason) events.push({ type: 'commandRejected', command, reason });
    for (const event of events) for (const listener of [...listeners]) listener(event);
    return reason ? { ok: false, reason } : { ok: true };
  }

  function load(value: unknown, command: 'restore' | 'continueHere'): Result {
    const reject = (reason: RejectReason) => publish(state, [], command, reason);
    if (command === 'restore' && state.readOnly) return reject('readOnly');
    if (command === 'restore' ? state.phase.kind !== 'home' : !state.readOnly) return reject('wrongPhase');
    if (!validSnapshot(value, getQuestions)) return reject('invalidPayload');
    const { phase, attempt } = copy(value);
    const previous = state.attempt;
    if (command === 'continueHere' && attempt?.id !== previous?.id) return reject('invalidPayload');
    if (attempt && previous?.id === attempt.id) {
      if (previous.examId !== attempt.examId || previous.examHash !== attempt.examHash) return reject('invalidPayload');
      if (regresses(previous, attempt)) return reject('sectionLocked');
      attempt.lastObservedNow = Math.max(attempt.lastObservedNow, previous.lastObservedNow);
    }
    const events: Events = [];
    changePhase(events, state.phase, phase, 'restore');
    const current = attempt ? reconcile(attempt, phase, clock.now(), events) : phase;
    return publish({ phase: current, attempt, readOnly: false }, events, command);
  }

  function dispatch(command: Command): Result {
    if (command.type === 'continueHere') return load(command.snapshot, 'continueHere');
    if (state.readOnly) return publish(state, [], command.type, 'readOnly');
    const now = clock.now();
    const events: Events = [];
    const next = { ...state };
    if (state.attempt && state.phase.kind !== 'home') {
      next.attempt = draft(state.attempt);
      next.phase = reconcile(next.attempt, state.phase, now, events);
    }
    const expired = events.some(e => e.type === 'timeUp');
    const reason = expired && command.type !== 'tick' && command.type !== 'setReadOnly'
      ? 'timeExpired' : applyCommand(next, command, now, events, deps);
    return publish(next, events, command.type, reason);
  }

  return {
    dispatch, on, getState: () => state,
    subscribe: listener => on('changed', listener),
    restore: value => load(value, 'restore'),
    snapshot(): Snapshot {
      const { attempt, phase } = state;
      // Home can still flush the just-exited attempt. DEC-29 reopens the
      // question or part even if the student exited from review.
      const durable = phase.kind === 'home' && attempt ? resumePhase(attempt) : phase;
      return copy({ version: 1, phase: durable, attempt });
    }
  };
}
