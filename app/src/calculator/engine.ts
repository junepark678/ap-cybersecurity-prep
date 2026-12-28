import { evaluateRow, type Binding, type EvalContext } from './evaluator';
import { LIMITS } from './limits';
import type { Names } from './names';
import { parseRow, type ParseOutcome } from './parser';
import { assertUniqueIds, planRowModel, type AnalyzedRow, type RowModel } from './row-model';
import { finish } from './scheduler';
import { isFailure, type Angle, type RowInput, type RowOutput } from './types';

/** Called each time a row's result is (re)computed. Lets tests, and later the UI, observe incremental work. */
export interface EngineHooks { readonly onRowComputed?: (id: string) => void }

/** What the engine remembers of one row between requests. */
interface CachedRow {
  /**
   * The text of a row the calculator parsed; null for a row past the row limit or over the character limit,
   * whose result depends on its length alone. Such a row's text is never compared, so it costs nothing.
   */
  readonly text: string | null;
  readonly length: number;
  /** Whether the row was past the row limit; moving a row across the limit changes its result. */
  readonly overLimit: boolean;
  readonly output: RowOutput;
  readonly binding: Binding | null;
}

interface Snapshot {
  readonly model: RowModel;
  readonly angle: Angle;
  readonly rows: ReadonlyMap<string, CachedRow>;
  readonly outputs: readonly RowOutput[];
  readonly parses: ReadonlyMap<string, ParseOutcome>;
  /** True when a row of this snapshot failed with `budgetExceeded`, a failure that belongs to the job, not the row. */
  readonly budgetLimited: boolean;
}

/** The text a row is compared by, or null when only its length matters (see `CachedRow.text`). */
const comparedText = (row: AnalyzedRow): string | null =>
  row.index >= LIMITS.maxRows || row.text.length > LIMITS.maxCharacters ? null : row.text;

/** Whether the cached result of `row` can no longer be trusted because the row itself changed. */
const changed = (row: AnalyzedRow, cached: CachedRow | undefined): boolean =>
  !cached || cached.length !== row.text.length || cached.text !== comparedText(row)
  || cached.overLimit !== (row.index >= LIMITS.maxRows);

/**
 * The incremental row evaluator. `plan` works out which rows a new request invalidates; running the planned
 * job recomputes exactly those rows, in dependency order, and `commit` makes its results the cache. Rows
 * the request does not invalidate keep their cached results and are never evaluated.
 *
 * A row is invalidated when its text changes, when a row it uses (directly or through other rows) is
 * invalidated, when a name it uses starts or stops being defined, and, for rows that call trigonometric
 * functions, when the angle mode changes. Results are a pure function of the rows, so repeating a request
 * gives identical output. The exception is `budgetExceeded`: it depends on how much work the same job did
 * before the row (ADR 0004: 100,000 steps per job), so a row that failed that way is not a fact about the
 * row. When the last job had such a failure the next request recomputes every row in one fresh job, which
 * is exactly a from-scratch evaluation (the failure may be gone, or may land on a different row). Without
 * one, an incremental job can still succeed where a full job would run out of steps.
 *
 * Planning is cooperative too (`planSteps`): only the first `LIMITS.maxRows` rows are parsed and linked,
 * rows past the limit are marked `limitExceeded` without reading their text, and every unit of work yields.
 */
export class RowEngine {
  private snapshot: Snapshot | null = null;
  private version = 0;

  constructor(private readonly hooks: EngineHooks = {}) {}

  /** The results of the last committed job, in row order. */
  get outputs(): readonly RowOutput[] {
    return this.snapshot?.outputs ?? [];
  }

  /** Parses and analyses `rows` and decides what to recompute, in one go. Does not evaluate anything. */
  plan(rows: readonly RowInput[], angle: Angle = 'radians'): RecomputeJob {
    return finish(this.planSteps(rows, angle));
  }

  /**
   * The same as `plan`, as a step-wise computation for a scheduler to drive. Throws `TypeError` at once, not
   * on the first step, when two of the first `LIMITS.maxRows` rows share an id (rows past the limit are only
   * marked, so their ids are never used as keys).
   */
  planSteps(rows: readonly RowInput[], angle: Angle = 'radians'): Generator<void, RecomputeJob> {
    assertUniqueIds(rows);
    return this.planning(rows, angle, this.snapshot, this.version);
  }

  private *planning(rows: readonly RowInput[], angle: Angle, snapshot: Snapshot | null, version: number): Generator<void, RecomputeJob> {
    const previous = snapshot && !snapshot.budgetLimited ? snapshot : null;
    const parses = new Map<string, ParseOutcome>();
    let known: boolean | undefined;
    const model = yield* planRowModel(rows, (text, names) => {
      // What a text means depends on the names there are, so the parses are kept only while those are the same.
      known ??= !!previous && sameNames(names, previous.model.names);
      // A row over the character limit fails at once; its text is never used as a key.
      if (text.length > LIMITS.maxCharacters) return parseRow(text, names);
      let outcome = parses.get(text) ?? (known ? previous?.parses.get(text) : undefined);
      if (!outcome) outcome = parseRow(text, names);
      parses.set(text, outcome);
      return outcome;
    });
    const recompute = previous ? yield* invalidated(model, angle, previous) : model.order;
    return new RecomputeJob(model, angle, recompute, previous, parses, this.hooks, version, committed => {
      if (this.version !== committed.baseVersion) throw new Error('This calculator job was planned from an older state.');
      this.version += 1;
      this.snapshot = committed.state;
    });
  }
}

/** Indexes of the rows of `model` to recompute, in evaluation order: those `previous` cannot answer for. */
function* invalidated(model: RowModel, angle: Angle, previous: Snapshot): Generator<void, readonly number[]> {
  const evaluated = Math.min(model.rows.length, LIMITS.maxRows);
  const seeds = new Set<number>();
  for (let index = 0; index < evaluated; index += 1) {
    const row = model.rows[index]!;
    if (changed(row, previous.rows.get(row.id))) seeds.add(index);
    else if (angle !== previous.angle && row.usesAngle) seeds.add(index);
    yield;
  }
  // A name that gains, loses or changes its defining rows changes every row that uses it, even though
  // no edge to a definition existed before (or exists now).
  const before = definersByName(previous.model);
  const after = definersByName(model);
  const old = new Map(previous.model.rows.slice(0, LIMITS.maxRows).map(row => [row.id, row]));
  const uses = (row: AnalyzedRow | undefined, name: string): boolean => row?.references.some(reference => reference.name === name && !reference.shadowed) === true;
  for (const name of new Set([...before.keys(), ...after.keys()])) {
    if (before.get(name) === after.get(name)) continue;
    for (let index = 0; index < evaluated; index += 1) {
      const row = model.rows[index]!;
      // Without `ab = 2`, `ab` is a product: the row used the name before and does not now. A row that cannot be read names nothing.
      if (uses(row, name) || uses(old.get(row.id), name) || row.kind === 'invalid') seeds.add(index);
    }
    yield;
  }
  const dirty = model.withDependents(seeds);
  const recompute: number[] = [];
  for (const index of model.order) {
    const row = model.rows[index]!;
    if (index < evaluated ? dirty.has(index) : changed(row, previous.rows.get(row.id))) recompute.push(index);
    yield;
  }
  return recompute;
}

const sameNames = (a: Names, b: Names): boolean => a.size === b.size && [...a].every(([name, kind]) => b.get(name) === kind);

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
   * Computes the invalidated rows. Yields once per evaluation step (every visit, application and unwind is
   * its own constant-cost step, which cannot be preempted: see scheduler.ts) and once after each row; returns
   * the snapshot of every row, cached rows included. The step budget (ADR 0004) is shared by the whole job.
   */
  *run(): Generator<void, readonly RowOutput[]> {
    const { model, angle } = this;
    const byIndex = new Map<number, CachedRow>();
    const byId = new Map<string, CachedRow>(); // the rows that can define a name, to resolve bindings
    const cached = this.previous?.rows;
    const ctx: EvalContext = {
      angle,
      shown: true,
      budget: { remaining: LIMITS.maxSteps },
      nesting: { depth: 0 },
      bindingFor: name => {
        const definers = model.definers.get(name);
        if (definers?.length !== 1) return undefined;
        const id = model.rows[definers[0]!]!.id;
        return (byId.get(id) ?? cached?.get(id))?.binding ?? undefined;
      }
    };
    for (const index of this.recomputeIndexes) {
      const row = model.rows[index]!;
      const computed = yield* evaluateRow(row, ctx);
      const entry: CachedRow = {
        text: comparedText(row), length: row.text.length, overLimit: row.index >= LIMITS.maxRows, binding: computed.binding,
        output: { id: row.id, kind: row.kind, result: computed.result }
      };
      byIndex.set(index, entry);
      if (index < LIMITS.maxRows) byId.set(row.id, entry);
      this.hooks.onRowComputed?.(row.id);
      yield;
    }
    const rows = new Map<string, CachedRow>();
    const outputs: RowOutput[] = [];
    let budgetLimited = false;
    for (const row of model.rows) {
      const entry = byIndex.get(row.index) ?? cached!.get(row.id)!;
      // A row past the limit never replaces the entry of a row that is evaluated.
      if (row.index < LIMITS.maxRows || !rows.has(row.id)) rows.set(row.id, entry);
      outputs.push(entry.output);
      if (isFailure(entry.output.result) && entry.output.result.code === 'budgetExceeded') budgetLimited = true;
      yield;
    }
    this.result = { baseVersion: this.baseVersion, state: { model, angle, rows, outputs, parses: this.parses, budgetLimited } };
    return outputs;
  }

  /** Makes this job's results the engine's cache. Only a finished job planned from the current state can commit. */
  commit(): void {
    if (!this.result) throw new Error('A calculator job can only be committed after it has finished.');
    this.install(this.result);
  }
}
