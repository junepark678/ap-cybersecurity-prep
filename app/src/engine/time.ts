import { legacyPart } from './plan';
import type { Attempt, EngineEvent, Phase, PracticeOptions, SectionId, SectionState } from './types';

export const minute = 60_000;
export const seconds = (ms: number) => Math.max(0, Math.ceil(ms / 1000));

/** Adding whole minutes to a fractional reading can round the deadline up
 * by one floating-point step. Avoid an extra displayed second on subtraction.
 * A positive sub-millisecond remainder must still keep the section live. */
export function remainingMs(deadline: number, now: number): number {
  const difference = deadline - now;
  const nearest = Math.round(difference);
  return nearest > 0 && now + nearest === deadline ? nearest : difference;
}

export function initialSection(id: SectionId, minutes: number, options: PracticeOptions): SectionState {
  const duration = options.timing === 'extended' ? options.extendedMinutes[id] : minutes;
  const timed = options.timing !== 'untimed';
  return {
    status: 'notStarted', index: 0, endedBy: null, timerHidden: false,
    fiveMinuteReached: false, fiveMinuteNoticeDismissed: false,
    timer: timed ? { mode: 'frozen', remainingMs: duration * minute } : { mode: 'untimed' },
    remainingSeconds: timed ? duration * 60 : null
  };
}

export type Events = EngineEvent[];
export function changePhase(events: Events, from: Phase, to: Phase, cause: 'command' | 'timeUp' | 'restore'): Phase {
  events.push({ type: 'phaseChanged', from, to, cause });
  return to;
}

function updateSeconds(a: Attempt, id: SectionId, events: Events) {
  const s = a.sections[id];
  if (s.timer.mode !== 'deadline') return;
  const remaining = seconds(remainingMs(s.timer.deadline, a.lastObservedNow));
  if (remaining !== s.remainingSeconds) {
    s.remainingSeconds = remaining;
    events.push({ type: 'timerChanged', section: id });
  }
  // DEC-24: expiry wins over a warning missed during sleep.
  if (remaining > 0 && remaining <= 300 && !s.fiveMinuteReached) {
    s.fiveMinuteReached = true;
    s.timerHidden = false;
    events.push({ type: 'fiveMinuteReached', section: id });
  }
}

export function begin(a: Attempt, id: SectionId, from: Phase, events: Events): Phase {
  const s = a.sections[id];
  s.status = 'running';
  if (s.timer.mode === 'frozen') {
    s.timer = { mode: 'deadline', deadline: a.lastObservedNow + s.timer.remainingMs };
  }
  updateSeconds(a, id, events);
  events.push({ type: 'positionChanged', section: id, index: 0 });
  return changePhase(events, from, { kind: 'question', section: id, index: 0 }, 'command');
}

export function end(a: Attempt, from: Phase & { section: SectionId }, cause: 'command' | 'timeUp', events: Events): Phase {
  const id = from.section;
  const s = a.sections[id];
  s.status = 'ended';
  s.endedBy = cause === 'timeUp' ? 'timeUp' : 'student';
  if (cause === 'timeUp') events.push({ type: 'timeUp', section: id });
  const next = legacyPart(a.options.breakMinutes, id);
  if (next.kind !== 'break') return changePhase(events, from, { kind: 'finished' }, cause);

  if (a.prefs.eliminatorMode) {
    a.prefs.eliminatorMode = false;
    events.push({ type: 'prefChanged', key: 'eliminatorMode' });
  }
  if (a.prefs.dividerRatio !== null) {
    a.prefs.dividerRatio = null;
    events.push({ type: 'prefChanged', key: 'dividerRatio' });
  }
  const anchor = cause === 'timeUp' && s.timer.mode === 'deadline' ? s.timer.deadline : a.lastObservedNow;
  a.break.deadline = anchor + next.minutes * minute;
  const phase = changePhase(events, from, { kind: 'break', ended: false }, cause);
  return updateBreak(a, phase, events);
}

function updateBreak(a: Attempt, from: Phase, events: Events): Phase {
  const rest = a.break;
  if (rest.ended || rest.deadline === null) return from;
  rest.remainingSeconds = seconds(remainingMs(rest.deadline, a.lastObservedNow));
  if (rest.remainingSeconds > 0) return from;
  rest.ended = true;
  events.push({ type: 'breakEnded' });
  return changePhase(events, from, { kind: 'break', ended: true }, 'timeUp');
}

/** A single observation also consumes a missed break, but never starts II. */
export function reconcile(a: Attempt, phase: Phase, now: number, events: Events): Phase {
  if (phase.kind === 'break') {
    a.lastObservedNow = Math.max(now, a.lastObservedNow);
    return updateBreak(a, phase, events);
  }
  if (!('section' in phase)) return phase;
  a.lastObservedNow = Math.max(now, a.lastObservedNow);
  const s = a.sections[phase.section];
  if (s.status !== 'running') return phase;
  if (s.timer.mode === 'frozen') {
    s.timer = { mode: 'deadline', deadline: a.lastObservedNow + s.timer.remainingMs };
  }
  updateSeconds(a, phase.section, events);
  return s.remainingSeconds === 0 ? end(a, phase, 'timeUp', events) : phase;
}

/** Display an already-reconciled section or break clock. */
export function formatClock(value: number): string {
  const whole = Math.max(0, Math.ceil(value));
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`;
}
