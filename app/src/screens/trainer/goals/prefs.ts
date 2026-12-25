import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { EventLog, Line, Prefs } from '../../../trainer/types';

/** The preferences the log holds, which are there even in a build without questions. */
export function latestPrefs(lines: readonly Line[]): Prefs {
  const last = lines.filter(({ type, v }) => type === 'prefs' && v === 1).pop();
  if (last) {
    const { programs, minutes, stars } = JSON.parse(last.raw) as Prefs;
    return { programs, minutes, stars };
  }
  const on = () => ({ on: true, exam: null });
  return { programs: { cy: on(), bc: on(), 'sat-rw': on(), 'sat-math': on() }, minutes: 5, stars: [] };
}

/** Whether the learner has set goals, here or on a device whose records have arrived. */
export const hasPrefs = (lines: readonly Line[]): boolean => lines.some(({ type }) => type === 'prefs');

/**
 * The preferences and the way to change them. A record holds all of them, so each change starts from the latest one the
 * log holds, wherever it was made, or from the change before it if that is not saved yet.
 */
export function usePrefs(log: EventLog) {
  const [, redraw] = useState(0);
  useLayoutEffect(() => log.subscribe(() => redraw(value => value + 1)), [log]);
  /** What was chosen and is not in the log yet. Trying again appends the same object, so that it is written once. */
  const [chosen, setChosen] = useState<Prefs & { type: 'prefs' } | null>(null);
  const newest = useRef(chosen);
  const [failed, setFailed] = useState(false);

  function save(event: Prefs & { type: 'prefs' }) {
    newest.current = event;
    setChosen(event);
    setFailed(false);
    log.append(event).then(() => true, () => false).then(saved => {
      if (newest.current !== event) return;
      if (saved) { newest.current = null; setChosen(null); } else setFailed(true);
    });
  }
  return {
    prefs: chosen ?? latestPrefs(log.lines()),
    change(next: (now: Prefs) => Prefs) {
      const { programs, minutes, stars } = next(newest.current ?? latestPrefs(log.lines()));
      save({ type: 'prefs', programs, minutes, stars });
    },
    /** Null while nothing is wrong. */
    retry: failed && chosen ? () => save(chosen) : null,
  };
}
