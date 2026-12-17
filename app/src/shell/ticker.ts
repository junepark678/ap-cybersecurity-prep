import type { Engine } from '../engine';

/** What the ticker needs from the page; tests pass their own. */
export interface TickerHost {
  setInterval(callback: () => void, ms: number): unknown;
  clearInterval(handle: unknown): void;
  addEventListener(type: 'visibilitychange' | 'pageshow' | 'pagehide', listener: () => void): void;
  removeEventListener(type: 'visibilitychange' | 'pageshow' | 'pagehide', listener: () => void): void;
  hidden(): boolean;
}

export const TICK_MS = 250;

const browserHost = (): TickerHost => ({
  setInterval: (callback, ms) => window.setInterval(callback, ms),
  clearInterval: handle => window.clearInterval(handle as number),
  addEventListener: (type, listener) => (type === 'visibilitychange' ? document : window).addEventListener(type, listener),
  removeEventListener: (type, listener) => (type === 'visibilitychange' ? document : window).removeEventListener(type, listener),
  hidden: () => document.visibilityState === 'hidden',
});

/**
 * The shell's ticker (ADR 0001 section 6): `tick` about every 250 ms and again whenever the page becomes visible or is
 * shown from the back-forward cache, so remaining time is recomputed from the deadline and nothing counts ticks.
 * Visibility loss checkpoints the clock and flushes storage; `pagehide` flushes as a best effort (ADR 0002 section 4).
 * Returns the function that stops it.
 */
export function startTicker(engine: Engine, storage: { flush(): void; visibilityLost(): void }, host: TickerHost = browserHost()): () => void {
  const tick = () => { if (!engine.getState().readOnly) engine.dispatch({ type: 'tick' }); };
  const visibility = () => { if (host.hidden()) storage.visibilityLost(); else tick(); };
  const flush = () => storage.flush();
  const handle = host.setInterval(tick, TICK_MS);
  host.addEventListener('visibilitychange', visibility);
  host.addEventListener('pageshow', tick);
  host.addEventListener('pagehide', flush);
  tick();
  return () => {
    host.clearInterval(handle);
    host.removeEventListener('visibilitychange', visibility);
    host.removeEventListener('pageshow', tick);
    host.removeEventListener('pagehide', flush);
  };
}
