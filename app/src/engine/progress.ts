import { remainingMs } from './time';
import type { SavedAttempt, SectionId, Timer } from './types';

// Compare validated JSON independently of object key order. Only used on
// restore, never on ticks or edits.
function same(a: unknown, b: unknown): boolean {
  if (a === b) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  return Object.keys(a).length === Object.keys(b).length && Object.entries(a).every(([key, value]) =>
    Object.prototype.hasOwnProperty.call(b, key) && same(value, (b as Record<string, unknown>)[key]));
}

function notes(a: SavedAttempt, section: SectionId) {
  return Object.fromEntries(Object.entries(a.annotations).filter(([key]) => key.startsWith(section + ':')));
}

function left(timer: Timer, now: number) {
  if (timer.mode === 'deadline') return remainingMs(timer.deadline, now);
  return timer.mode === 'frozen' ? timer.remainingMs : 0;
}

/** Preserve facts already known in this engine. The adapter owns revision
 * ordering between windows, including conflicting edits to unlocked work. */
export function regresses(previous: SavedAttempt, next: SavedAttempt, source?: 'owner'): boolean {
  // The owner may have finished or stopped observing a shared deadline
  // before this window's last tick. Compare at one instant without changing
  // the recorded final display or relaxing the checks for ordinary restores.
  const now = source === 'owner' ? Math.max(previous.lastObservedNow, next.lastObservedNow) : next.lastObservedNow;
  if (previous.id !== next.id || previous.examId !== next.examId || previous.examHash !== next.examHash) return true;
  if (!same(previous.options, next.options) || previous.studentName !== next.studentName ||
      previous.lastObservedNow > now) return true;
  if (previous.break.deadline !== null && previous.break.deadline !== next.break.deadline) return true;
  if (previous.break.ended && !next.break.ended) return true;
  if (previous.sections.II.status !== 'notStarted' && !same(previous.break, next.break)) return true;

  for (const id of ['I', 'II'] as const) {
    const before = previous.sections[id];
    const after = next.sections[id];
    if (before.status === 'notStarted') continue;
    if (before.status === 'ended') {
      const work = id === 'I' ? 'questions' : 'responses';
      if (!same(before, after) || !same(previous[work], next[work]) ||
          !same(notes(previous, id), notes(next, id))) return true;
      continue;
    }
    if (after.status === 'notStarted' || (before.fiveMinuteNoticeDismissed && !after.fiveMinuteNoticeDismissed)) return true;
    const from = before.timer, to = after.timer;
    const shared = from.mode === 'deadline' && to.mode === 'deadline';
    if (shared && from.deadline !== to.deadline) return true;
    // A warning derived from a stale tick can be absent from the owner.
    // Reconciliation will latch it on live work. A dismissal is user input.
    if (before.fiveMinuteReached && !after.fiveMinuteReached && !(source === 'owner' && shared)) return true;
    if (left(to, now) > left(from, previous.lastObservedNow)) return true;
  }
  return false;
}
