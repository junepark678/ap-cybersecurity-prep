import type { Engine } from '../engine';

export type TickerHost = {
  setInterval(callback: () => void, ms: number): unknown;
  clearInterval(handle: unknown): void;
};

export const TICK_MS = 250;

// The storage binding handles page visibility, ownership checks and lifecycle
// flushes together. Registering a second listener here would write twice.
// `beforeTick` runs first on every tick: the shell passes `commitResponseInput`, so a response typed before a
// deadline reaches the engine before the tick that observes the deadline (docs/app/editor.md, Time-up).
export function startTicker(engine: Engine, host: TickerHost = window, beforeTick?: () => void): () => void {
  const tick = () => {
    if (engine.getState().readOnly) return;
    beforeTick?.();
    engine.dispatch({ type: 'tick' });
  };
  const handle = host.setInterval(tick, TICK_MS);
  tick();
  return () => host.clearInterval(handle);
}
