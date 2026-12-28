import { LIMITS } from '../limits';
import type { CompiledFunction, PlottableFunction } from '../plot/compile';
import { LatestJob, plotJob, type PlotEntry } from '../plot/jobs';
import { pointsJob, type PointsResult } from '../plot/points';
import type { SampleSpec } from '../plot/sampler';
import type { Clock, Scheduler } from '../scheduler';
import { viewKey } from './view';

/**
 * When the graph samples (#716). The engine's jobs are used as they are (`plot/jobs.ts`); here is only the order of
 * things, so that the picture never waits for them:
 *
 * - A row is shown as soon as it is sampled, not when all rows are. What was sampled before stays on screen, placed by
 *   the view of the moment, until its row comes again.
 * - While the view moves, a running job is left to finish and the newest view waits its turn: a job started again at
 *   every frame would never get past its first rows. Changed rows, and the view that came to rest, start at once.
 * - While the view moves, slices are shorter and are run after a frame is drawn, in the time the frame has left.
 * - The points of the curves are looked for when the view rests: the chosen row first, and shown as they are found where
 *   nothing whole is there to show meanwhile (#720). What takes longer than a moment, a curve or its points, is said on the
 *   picture until the points are known.
 */

/** A slice while the view moves, in milliseconds: half of the engine's own, which is a whole frame at 120 Hz. */
const MOVING_SLICE_MS = 4;
/** Kept free at the end of a frame, in milliseconds, for the frame's own drawing to begin on time. */
const FRAME_ROOM_MS = 3;
/** Curves and points that are not there this long after they were asked for, in milliseconds, are said on the picture: at once, but no flash for what is there at once. */
const LATE_MS = 120;

/**
 * The scheduler and clock of the graph's jobs. At rest it is the engine's browser scheduler: a message turn a slice.
 * While `moving`, slices start after an animation frame and go on only while the frame has time left, and the clock
 * runs faster, so that a slice ends sooner.
 */
export class Pacer {
  private readonly channel = new MessageChannel();
  private readonly queue: (() => void)[] = [];
  private posted = false;
  private waiting = false;
  private frameAt = 0;
  private lastFrame = 0;
  private frameMs = 1000 / 60;
  private isMoving = false;

  constructor() {
    this.channel.port1.onmessage = () => {
      this.posted = false;
      this.queue.shift()?.();
      this.pump();
    };
  }

  readonly schedule: Scheduler = task => {
    this.queue.push(task);
    this.pump();
  };

  readonly now: Clock = () => performance.now() * (this.isMoving ? LIMITS.sliceMs / MOVING_SLICE_MS : 1);

  get moving(): boolean { return this.isMoving; }

  set moving(value: boolean) {
    if (value === this.isMoving) return;
    this.isMoving = value;
    this.lastFrame = 0;
    this.pump();
  }

  close(): void {
    this.queue.length = 0;
    this.channel.port1.close();
  }

  private post(): void {
    this.posted = true;
    this.channel.port2.postMessage(0);
  }

  private pump(): void {
    if (this.posted || !this.queue.length) return;
    if (!this.isMoving || performance.now() - this.frameAt < this.frameMs - MOVING_SLICE_MS - FRAME_ROOM_MS) { this.post(); return; }
    if (this.waiting) return;
    this.waiting = true;
    // Asked for after the graph's own frame, so it runs after the drawing; the slice runs once the frame is on screen.
    requestAnimationFrame(time => {
      this.waiting = false;
      if (this.lastFrame) this.frameMs = Math.min(34, Math.max(6, time - this.lastFrame));
      this.lastFrame = time;
      this.frameAt = performance.now();
      if (!this.posted && this.queue.length) this.post();
    });
  }
}

export interface Wanted {
  readonly rows: readonly CompiledFunction[];
  /** Changes when a row, the angle or a fit changes. */
  readonly signature: string;
  readonly spec: SampleSpec;
  /** True while the view moves: `spec` is then wider than the view, and no points are looked for. */
  readonly moving: boolean;
  /** The row whose points are looked for first. */
  readonly chosen?: string | null;
}

const keyOf = (wanted: Wanted): string => `${wanted.signature}|${viewKey(wanted.spec.view)}|${wanted.spec.columns}|${wanted.spec.height}|${wanted.moving ? 1 : 0}`;

/** `whole`: the search came to its end; false while it still hands over what it has. */
export interface Found { readonly result: PointsResult; readonly signature: string; readonly whole: boolean }

const unfinished = (found: Found | null): boolean => !found?.whole || found.result.notes.some(note => note.kind === 'unfinished');

export class Sampling {
  /** The newest sampling of every row that has one, by row id. */
  readonly entries = new Map<string, PlotEntry>();
  /** The points of the view that last rested, for the rows as they were then. */
  found: Found | null = null;
  /** True from a request until its rows and points are in. */
  busy = false;
  /** The view rests, and its curves and points have been under way for longer than a moment. */
  late = false;

  private readonly plot: LatestJob;
  private readonly points: LatestJob;
  private running: Wanted | null = null;
  private waiting: Wanted | null = null;
  private done = '';
  /** The rows as they were last plotted, and what was asked then: a search can begin again from them. */
  private plotted: { readonly wanted: Wanted; readonly entries: PlotEntry[] } | null = null;
  private timer: ReturnType<typeof setTimeout> | undefined;

  constructor(options: { readonly schedule: Scheduler; readonly now: Clock }, private readonly onChange: () => void) {
    this.plot = new LatestJob(options);
    this.points = new LatestJob(options);
  }

  want(wanted: Wanted): void {
    const key = keyOf(wanted);
    if (this.running) {
      if (keyOf(this.running) === key) { this.waiting = null; return; }
      if (this.running.moving && wanted.moving && this.running.signature === wanted.signature) { this.waiting = wanted; return; }
    } else if (this.done === key) {
      // Another row is chosen: a search that is not whole begins again, with that row first.
      const { plotted } = this;
      if (plotted && !wanted.moving && (wanted.chosen ?? null) !== (plotted.wanted.chosen ?? null) && unfinished(this.found)) this.search(wanted, plotted.entries);
      return;
    }
    this.start(wanted);
  }

  stop(): void {
    this.plot.cancel();
    this.points.cancel();
    this.running = null;
    this.waiting = null;
    this.done = '';
    this.rest();
  }

  private rest(): void {
    clearTimeout(this.timer);
    this.timer = undefined;
    this.busy = false;
    this.late = false;
  }

  private work(): void {
    this.busy = true;
    this.timer ??= setTimeout(() => {
      this.late = true;
      this.onChange();
    }, LATE_MS);
  }

  private start(wanted: Wanted): void {
    this.plot.cancel();
    this.points.cancel();
    this.rest();
    this.waiting = null;
    this.running = wanted;
    if (wanted.moving) this.busy = true; else this.work();
    // Rows that are gone leave the picture at once; the others stay until they are sampled again.
    const ids = new Set(wanted.rows.map(row => row.id));
    let dropped = false;
    for (const id of [...this.entries.keys()]) if (!ids.has(id)) dropped = this.entries.delete(id) || dropped;
    if (this.found && this.found.signature !== wanted.signature) { this.found = null; dropped = true; }
    if (dropped) this.onChange();
    this.plot.start(plotJob(wanted.rows, wanted.spec, entry => {
      this.entries.set(entry.id, entry);
      this.onChange();
    }, wanted.moving), entries => {
      this.running = null;
      this.done = keyOf(wanted);
      const next = this.waiting;
      if (next) { this.start(next); return; }
      if (wanted.moving) { this.busy = false; this.onChange(); return; }
      this.search(wanted, entries);
    });
  }

  private search(wanted: Wanted, entries: PlotEntry[]): void {
    this.points.cancel();
    this.plotted = { wanted, entries };
    this.work();
    const { rows, signature } = wanted;
    // What is found is shown as it comes, unless the points of an earlier view are whole and stay until these are.
    const stream = unfinished(this.found);
    this.points.start(pointsJob(
      rows.filter((row): row is PlottableFunction => row.ok), entries, wanted.spec, rows.flatMap(row => (!row.ok && row.relation ? [row.relation] : [])),
      {
        chosen: wanted.chosen, paths: rows.flatMap(row => (!row.ok && row.path ? [row.path] : [])),
        each: result => {
          if (!stream) return;
          this.found = { result, signature, whole: false };
          this.onChange();
        }
      }
    ), result => {
      this.found = { result, signature, whole: true };
      this.rest();
      this.onChange();
    });
    this.onChange();
  }
}

/** Runs one job at a time; one asked for meanwhile waits, and only the newest waits. For the value under a moving finger. */
export class Turns {
  /** A job is under way. */
  running = false;
  private readonly job: LatestJob;
  private next: (() => void) | null = null;

  constructor(options: { readonly schedule: Scheduler; readonly now: Clock }) { this.job = new LatestJob(options); }

  run<T>(make: () => Generator<void, T>, done: (result: T) => void): void {
    const begin = (): void => {
      this.running = true;
      this.job.start(make(), result => {
        this.running = false;
        done(result);
        const next = this.next;
        this.next = null;
        next?.();
      });
    };
    if (this.running) this.next = begin; else begin();
  }

  cancel(): void {
    this.job.cancel();
    this.running = false;
    this.next = null;
  }
}
