import { RecomputeJob, RowEngine } from './engine';
import { drive, type Clock, type Scheduler } from './scheduler';
import type { Angle, RowInput, RowOutput } from './types';

/** A published result. `generation` is the token of the request it answers. */
export interface SessionUpdate { readonly generation: number; readonly rows: readonly RowOutput[] }

export interface SessionOptions {
  readonly schedule: Scheduler;
  readonly now: Clock;
  readonly onResult: (update: SessionUpdate) => void;
  readonly onRowComputed?: (id: string) => void;
}

/**
 * One calculator's asynchronous front: turns "here are the rows" requests into cooperative jobs.
 *
 * Every request gets a generation token. A new request (or `cancel`) makes every older job stale: the job
 * stops at its next evaluation step, is never resumed, never commits to the cache and never calls
 * `onResult`, so a stale number cannot reach the display. Only the newest request's results are published.
 */
export class CalculatorSession {
  private engine: RowEngine;
  private current = 0;

  constructor(private readonly options: SessionOptions) {
    this.engine = new RowEngine({ onRowComputed: options.onRowComputed });
  }

  /** Token of the newest request; it advances on every request and every cancel. */
  get generation(): number {
    return this.current;
  }

  /** The last published rows. */
  get rows(): readonly RowOutput[] {
    return this.engine.outputs;
  }

  /**
   * Starts computing `rows`, abandoning any job still running, and returns this request's token. Work
   * begins on a later scheduler turn, not inside this call: parsing, linking and evaluating are all slices of
   * the one job, so an oversized or cancelled request costs nothing past its next step. Throws `TypeError`
   * for duplicate ids among the first `LIMITS.maxRows` rows.
   */
  request(rows: readonly RowInput[], angle: Angle = 'radians'): number {
    const generation = this.advance();
    const planning = this.engine.planSteps(rows, angle);
    let job: RecomputeJob | null = null;
    const work = function* (): Generator<void, readonly RowOutput[]> {
      job = yield* planning;
      return yield* job.run();
    };
    drive(work(), {
      schedule: this.options.schedule,
      now: this.options.now,
      isCurrent: () => generation === this.current,
      onDone: output => {
        job!.commit();
        this.options.onResult({ generation, rows: output });
      }
    });
    return generation;
  }

  /** Abandons the running job (calculator hidden or access lost). Nothing is published for it. */
  cancel(): void {
    this.advance();
  }

  /** Clears the published rows and cached calculator state, invalidating pending work. */
  reset(): void {
    const generation = this.advance();
    this.engine = new RowEngine({ onRowComputed: this.options.onRowComputed });
    this.options.onResult({ generation, rows: this.rows });
  }

  private advance(): number {
    this.current += 1;
    return this.current;
  }
}
