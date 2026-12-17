import type { Engine } from '../engine';

export type TickerHost = {
  setInterval(callback: () => void, ms: number): unknown;
  clearInterval(handle: unknown): void;
};

export const TICK_MS = 250;

// The storage binding handles page visibility, ownership checks and lifecycle
// flushes together. Registering a second listener here would write twice.
export function startTicker(engine: Engine, host: TickerHost = window): () => void {
  const tick = () => { if (!engine.getState().readOnly) engine.dispatch({ type: 'tick' }); };
  const handle = host.setInterval(tick, TICK_MS);
  tick();
  return () => host.clearInterval(handle);
}
