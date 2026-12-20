import { LIMITS } from './limits';

/** Runs `task` later, without blocking the caller. Injected, so tests (and the app) choose when work happens. */
export type Scheduler = (task: () => void) => void;

/** Milliseconds from any fixed origin, never decreasing. Injected for the same reason. */
export type Clock = () => number;

export interface DriveOptions<T> {
  readonly schedule: Scheduler;
  readonly now: Clock;
  /** False once the job has been superseded or cancelled. Checked after every step. */
  readonly isCurrent: () => boolean;
  /** Called once, with the job's result, if the job finished while still current. */
  readonly onDone: (result: T) => void;
}

/** Runs a step-wise computation to the end without pausing, and returns its result. For tests, tools and small inputs. */
export function finish<T>(job: Generator<void, T>): T {
  for (let step = job.next(); ; step = job.next()) if (step.done) return step.value;
}

/**
 * Drives a step-wise computation cooperatively on the main thread (ADR 0004 section 1).
 *
 * `job` yields once per step: an evaluation step, or a unit of planning (parsing a row, linking a row).
 * A slice runs steps until one more step of the longest length seen in this slice would pass
 * `LIMITS.sliceMs` on the clock, then hands control back through `schedule`. So a slice is at most the
 * budget when its steps are about the same length, and never longer than the budget plus the amount by
 * which one step overshoots the longest earlier step of the slice (a slice always runs at least one step,
 * since a step cannot be split). The clock is read after every step, so even a single expensive row is cut
 * into slices. Whether the job is still current is checked after every step too, so a cancelled job stops at
 * its next step (microseconds, far inside the 50 ms bound) and a job that stops is never resumed, never calls
 * `onDone` and publishes nothing. The first slice is scheduled, never run inline, so the caller returns at once.
 */
export function drive<T>(job: Generator<void, T>, options: DriveOptions<T>): void {
  const { schedule, now, isCurrent, onDone } = options;
  const slice = (): void => {
    if (!isCurrent()) {
      job.return(undefined as never);
      return;
    }
    const started = now();
    let previous = started;
    let longestStep = 0;
    for (;;) {
      const step = job.next();
      if (!isCurrent()) {
        job.return(undefined as never);
        return;
      }
      if (step.done) {
        onDone(step.value);
        return;
      }
      const time = now();
      longestStep = Math.max(longestStep, time - previous);
      previous = time;
      if (time - started + longestStep > LIMITS.sliceMs) break;
    }
    schedule(slice);
  };
  schedule(slice);
}
