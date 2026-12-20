import { evaluateRow, type Binding, type EvalContext } from './evaluator';
import { LIMITS } from './limits';
import { parseRow, type ParseOutcome } from './parser';
import { buildRowModel, type RowModel } from './row-model';
import type { Angle, RowInput, RowOutput } from './types';

/** Called each time a row's result is (re)computed. Lets tests, and later the UI, observe incremental work. */
export interface EngineHooks { readonly onRowComputed?: (id: string) => void }

/** What the engine remembers of one row between requests. */
interface CachedRow {
  readonly text: string;
  /** Whether the row was past the row limit; moving a row across the limit changes its result. */
  readonly overLimit: boolean;
  readonly output: RowOutput;
  readonly binding: Binding | null;
}

interface Snapshot {
  readonly model: RowModel;
  readonly angle: Angle;
  readonly rows: ReadonlyMap<string, CachedRow>;
  readonly parses: ReadonlyMap<string, ParseOutcome>;
}

/**
 * The incremental row evaluator. `plan` works out which rows a new request invalidates; running the planned
 * job recomputes exactly those rows, in dependency order, and `commit` makes its results the cache. Rows
 * the request does not invalidate keep their cached results and are never evaluated.
 *
 * A row is invalidated when its text changes, when a row it uses (directly or through other rows) is
 * invalidated, when a name it uses starts or stops being defined, and, for rows that call trigonometric
 * functions, when the angle mode changes. Results are a pure function of the rows, so repeating a request
 * gives identical output. The one exception is `budgetExceeded`, which depends on how much work the same
 * job did before the row (ADR 0004: 100,000 steps per job), so it can differ between a full and an
 * incremental job.
 */
export class RowEngine {
  private snapshot: Snapshot | null = null;
  private version = 0;

  constructor(private readonly hooks: EngineHooks = {}) {}

  /** The results of the last committed job, in row order. */
  get outputs(): readonly RowOutput[] {
    return this.snapshot ? this.snapshot.model.rows.map(row => this.snapshot!.rows.get(row.id)!.output) : [];
  }

  /** Parses and analyses `rows` and decides what to recompute. Does not evaluate anything. */
  plan(rows: readonly RowInput[], angle: Angle = 'radians'): RecomputeJob {
    const previous = this.snapshot;
    const parses = new Map<string, ParseOutcome>();
    const model = buildRowModel(rows, text => {
      let outcome = parses.get(text) ?? previous?.parses.get(text);
      if (!outcome) outcome = parseRow(text);
      parses.set(text, outcome);
      return outcome;
    });
    const dirty = previous ? invalidated(model, angle, previous) : new Set(model.rows.map(row => row.index));
    const recompute = model.order.filter(index => dirty.has(index));
    return new RecomputeJob(model, angle, recompute, previous, parses, this.hooks, this.version, snapshot => {
      if (this.version !== snapshot.baseVersion) throw new Error('This calculator job was planned from an older state.');
      this.version += 1;
      this.snapshot = snapshot.state;
    });
  }
}

/** Indexes of the rows of `model` whose cached result from `previous` can no longer be trusted. */
function invalidated(model: RowModel, angle: Angle, previous: Snapshot): Set<number> {
  const seeds = new Set<number>();
  for (const row of model.rows) {
    const cached = previous.rows.get(row.id);
    if (!cached || cached.text !== row.text || cached.overLimit !== (row.index >= LIMITS.maxRows)) seeds.add(row.index);
    else if (angle !== previous.angle && row.usesAngle) seeds.add(row.index);
  }
  // A name that gains, loses or changes its defining rows changes every row that uses it, even though
  // no edge to a definition existed before (or exists now).
  const before = definersByName(previous.model);
  const after = definersByName(model);
  for (const name of new Set([...before.keys(), ...after.keys()])) {
    if (before.get(name) === after.get(name)) continue;
    for (const row of model.rows) if (row.references.some(reference => reference.name === name)) seeds.add(row.index);
  }
  return model.withDependents(seeds);
}

function definersByName(model: RowModel): Map<string, string> {
  const result = new Map<string, string>();
  for (const [name, indexes] of model.definers) result.set(name, indexes.map(index => model.rows[index]!.id).sort().join('\u0000'));
  return result;
}

interface Committable { readonly baseVersion: number; readonly state: Snapshot }

/** One planned recomputation. Run it (possibly in slices), then commit it if it is still wanted. */
export class RecomputeJob {
  private result: Committable | null = null;

  constructor(
    private readonly model: RowModel,
    private readonly angle: Angle,
    private readonly recomputeIndexes: readonly number[],
    private readonly previous: Snapshot | null,
    private readonly parses: ReadonlyMap<string, ParseOutcome>,
    private readonly hooks: EngineHooks,
    private readonly baseVersion: number,
    private readonly install: (snapshot: Committable) => void
  ) {}

  /** Ids of the rows this job recomputes, in the order it computes them (each after the rows it depends on). */
  get recomputed(): string[] {
    return this.recomputeIndexes.map(index => this.model.rows[index]!.id);
  }

  /**
   * Computes the invalidated rows. Yields once per evaluation step and once after each row; returns the
   * snapshot of every row, cached rows included. The step budget (ADR 0004) is shared by the whole job.
   */
  *run(): Generator<void, readonly RowOutput[]> {
    const { model, angle } = this;
    const fresh = new Map<string, CachedRow>();
    const cached = this.previous?.rows;
    const ctx: EvalContext = {
      angle,
      budget: { remaining: LIMITS.maxSteps },
      bindingFor: name => {
        const definers = model.definers.get(name);
        if (definers?.length !== 1) return undefined;
        const id = model.rows[definers[0]!]!.id;
        return (fresh.get(id) ?? cached?.get(id))?.binding ?? undefined;
      }
    };
    for (const index of this.recomputeIndexes) {
      const row = model.rows[index]!;
      const computed = yield* evaluateRow(row, ctx);
      fresh.set(row.id, {
        text: row.text, overLimit: row.index >= LIMITS.maxRows, binding: computed.binding,
        output: { id: row.id, kind: row.kind, result: computed.result }
      });
      this.hooks.onRowComputed?.(row.id);
      yield;
    }
    const rows = new Map<string, CachedRow>();
    for (const row of model.rows) rows.set(row.id, fresh.get(row.id) ?? cached!.get(row.id)!);
    this.result = { baseVersion: this.baseVersion, state: { model, angle, rows, parses: this.parses } };
    return model.rows.map(row => rows.get(row.id)!.output);
  }

  /** Makes this job's results the engine's cache. Only a finished job planned from the current state can commit. */
  commit(): void {
    if (!this.result) throw new Error('A calculator job can only be committed after it has finished.');
    this.install(this.result);
  }
}
