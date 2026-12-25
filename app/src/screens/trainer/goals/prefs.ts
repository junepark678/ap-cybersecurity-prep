import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { applyPrefs, joinPrefs, latestPrefs, prefsChange, type NewPrefs } from '../../../trainer/prefs';
import type { EventLog, Prefs } from '../../../trainer/types';

/** The goals and the way to change them. Each change is saved as it is made, and its record holds only what changed. */
export function usePrefs(log: EventLog) {
  const [, redraw] = useState(0);
  useLayoutEffect(() => log.subscribe(() => redraw(value => value + 1)), [log]);
  /** Every change that is not in the log yet, as one: it is on screen from the tap on. */
  const [open, setOpen] = useState<NewPrefs | null>(null);
  const newest = useRef<{ open: NewPrefs; event: NewPrefs } | null>(null);
  const [failed, setFailed] = useState(false);

  function save(event: NewPrefs) {
    const mine = newest.current = { open: newest.current ? joinPrefs(newest.current.open, event) : event, event };
    setOpen(mine.open);
    setFailed(false);
    // The log saves what failed before together with what comes after it, so the newest one speaks for all.
    log.append(event).then(() => true, () => false).then(saved => {
      if (newest.current !== mine) return;
      if (saved) { newest.current = null; setOpen(null); } else setFailed(true);
    });
  }
  const shown = (change: NewPrefs | null | undefined): Prefs => applyPrefs(latestPrefs(log.lines()), change ?? {});
  return {
    prefs: shown(open),
    change(next: (now: Prefs) => Prefs) {
      const now = shown(newest.current?.open), event = prefsChange(now, next(now));
      if (event) save(event);
    },
    /** Null while nothing is wrong. Appends the same object, so that it is written once. */
    retry: failed ? () => { if (newest.current) save(newest.current.event); } : null,
  };
}
