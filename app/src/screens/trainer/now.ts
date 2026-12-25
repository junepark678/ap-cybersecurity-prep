import { useEffect, useState } from 'preact/hooks';

const TICK_MS = 60_000;

/** The time, to the minute, and at once when the window comes back into view: the timers of a hidden phone app stand still. */
export function useNow(clock: () => number): number {
  const [now, setNow] = useState(clock);
  useEffect(() => {
    const read = () => setNow(clock());
    const tick = setInterval(read, TICK_MS);
    document.addEventListener('visibilitychange', read);
    return () => { clearInterval(tick); document.removeEventListener('visibilitychange', read); };
  }, [clock]);
  return now;
}
