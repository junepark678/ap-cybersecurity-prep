import { useEffect, useRef, useState } from 'preact/hooks';
import type { Scheduler } from '../scheduler';
import { CalculatorSession } from '../session';
import type { Angle, RowOutput } from '../types';
import type { CalculatorExpression } from './state';

/** The newest published results, and whether they answer the inputs shown now. */
export interface Evaluation {
  readonly outputs: ReadonlyMap<string, RowOutput>;
  /**
   * False while a newer request is still computing. Until then every shown result may be stale (a changed row can
   * change any row that uses its name), so the workspace marks all of them busy rather than present one as current.
   */
  readonly current: boolean;
}

/**
 * A scheduler that runs each task on its own macrotask through a message channel, which, unlike a zero timeout, is
 * not throttled to 4 ms after a few nested calls. `close` drops whatever is still queued.
 */
export function channelScheduler(): { schedule: Scheduler; close: () => void } {
  if (typeof MessageChannel === 'undefined') {
    let open = true;
    return { schedule: task => { setTimeout(() => { if (open) task(); }, 0); }, close: () => { open = false; } };
  }
  const channel = new MessageChannel();
  const queue: (() => void)[] = [];
  channel.port1.onmessage = () => { queue.shift()?.(); };
  return {
    schedule: task => { queue.push(task); channel.port2.postMessage(null); },
    close: () => { queue.length = 0; channel.port1.onmessage = null; channel.port1.close(); channel.port2.close(); }
  };
}

const EMPTY: ReadonlyMap<string, RowOutput> = new Map();

/** The inputs a request depends on: the angle unit and each row's id and text, in order (visibility does not count). */
export const inputsKey = (expressions: readonly CalculatorExpression[], angle: Angle): string =>
  JSON.stringify([angle, expressions.map(({ id, text }) => [id, text])]);

/**
 * Evaluates the expressions through one `CalculatorSession` for as long as the workspace is mounted (ADR 0004
 * section 1: cooperative slices on the main thread, generation tokens, stale results discarded). Each change of the
 * inputs is a new request, which abandons the one before it. Unmounting cancels the running job at once, so a hidden
 * calculator does no work and publishes nothing.
 */
export function useEvaluation(expressions: readonly CalculatorExpression[], angle: Angle): Evaluation {
  const key = inputsKey(expressions, angle);
  const [published, setPublished] = useState<{ key: string; outputs: ReadonlyMap<string, RowOutput> } | null>(null);
  const live = useRef<{ session: CalculatorSession; keys: Map<number, string> } | null>(null);

  useEffect(() => {
    const scheduler = channelScheduler();
    const keys = new Map<number, string>();
    const session = new CalculatorSession({
      schedule: scheduler.schedule,
      now: () => performance.now(),
      onResult: update => {
        const answered = keys.get(update.generation);
        // Forget this request and any older one; a newer request keeps its key until it is answered.
        for (const generation of [...keys.keys()]) if (generation <= update.generation) keys.delete(generation);
        if (answered !== undefined) setPublished({ key: answered, outputs: new Map(update.rows.map(row => [row.id, row])) });
      }
    });
    live.current = { session, keys };
    return () => {
      session.cancel();
      scheduler.close();
      live.current = null;
    };
  }, []);

  useEffect(() => {
    const current = live.current;
    if (!current) return;
    const generation = current.session.request(expressions.map(({ id, text }) => ({ id, text })), angle);
    current.keys.set(generation, key);
    // `key` captures exactly the inputs used here.
  }, [key]);

  return { outputs: published?.outputs ?? EMPTY, current: published?.key === key };
}
