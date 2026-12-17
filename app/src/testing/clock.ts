// A clock tests move by hand. The engine reads only `now()`; nothing here counts ticks.
export class FakeClock {
  constructor(private time: number) {}
  now(): number { return this.time; }
  /** Move forward (or backward, with a negative step) by `ms`. */
  advance(ms: number): void { this.time += ms; }
  set(time: number): void { this.time = time; }
}

/** Manual timers for the persistence coalescer: nothing runs until `runDue` is called. */
export class FakeTimers {
  private nextId = 1;
  private pending = new Map<number, { at: number; fn: () => void }>();
  constructor(private readonly clock: FakeClock) {}
  schedule = (fn: () => void, ms: number): number => {
    const id = this.nextId++;
    this.pending.set(id, { at: this.clock.now() + ms, fn });
    return id;
  };
  cancel = (id: unknown): void => { this.pending.delete(id as number); };
  get size(): number { return this.pending.size; }
  /** Run every timer whose time has come, in order. */
  runDue(): void {
    const due = [...this.pending.entries()].filter(([, t]) => t.at <= this.clock.now()).sort((a, b) => a[1].at - b[1].at);
    for (const [id, timer] of due) {
      this.pending.delete(id);
      timer.fn();
    }
  }
}
