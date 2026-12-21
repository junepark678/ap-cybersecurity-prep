import { validNumericKey } from '../contracts/route-keys';
import type { ResponseDoc } from '../contracts/session';
import { isRouteScorable, LEGACY_NUMERIC_GRADER, modulePolicy, NUMERIC_GRADER, partAt, routeKeyMatches, sameRule, validRouteDecision, type NumericGrader, type OpenVersionedExam, type Route, type RouteDecision } from './plan';
import { planAnnotationOrders, planSurfaces, PLAN_ANNOTATION_LIMIT, validPlanAnnotations, type PlanAnnotations } from './plan-annotations';
import { isWritten, usableRubric } from './rubric';
import { minute, remainingMs, seconds } from './time';
import { fields, freeze, isBoundedPlanJson, maxPlanStringLength, record, validClock, validResponse } from './validation';

/** ADR 0001 section 6 and DEC-24: the five-minute state begins when 300 whole seconds or fewer remain. */
const WARNING_SECONDS = 300;

export type PlanOptions = {
  timing: 'standard' | 'extended' | 'untimed';
  allowEarlyEnd: boolean;
  clockOnExit: 'runs' | 'freezes';
};

/**
 * A response: a choice letter or a numeric entry as typed, a paper item's completion flag, the letters of a paper
 * item's written parts marked complete (#360), a typed response document, or null for no work yet.
 */
type Response = string | boolean | readonly string[] | ResponseDoc | null;
export interface PlanItemState {
  response: Response;
  marked: boolean;
  eliminated: string[];
  annotations?: unknown;
}

type Phase =
  | { kind: 'loading' } | { kind: 'finished' } | { kind: 'review' }
  | { kind: 'intro'; module: string }
  | { kind: 'item'; id: string }
  | { kind: 'unscheduledBreak'; from: { kind: 'review' } | { kind: 'item'; id: string } }
  | { kind: 'break'; deadline: number }
  | { kind: 'routePending'; source: string };

/** Self-marking judgments of a finished sitting: item id, then criterion id, then 1 (earned) or 0 (not earned). */
export type PlanDecisions = Record<string, Record<string, 0 | 1>>;

/**
 * How long a timed module took (#373): milliseconds of its allowed time used when it ended, and whether its time ran
 * out or the student finished it. Kept for a module once it locks; an untimed module has none.
 */
export interface PlanModuleTime { used: number; endedBy: 'timeUp' | 'student' }
export type PlanTimes = Record<string, PlanModuleTime>;

export interface PlanState {
  phase: Phase;
  slot: number;
  active: string | null;
  deadline: number | null;
  now: number;
  left: boolean;
  error: boolean;
  saveFailed?: boolean;
  frozen: number | null;
  tools: PlanTools;
  visited: string[];
  locked: string[];
  items: Record<string, PlanItemState>;
  routes: Record<string, RouteDecision>;
  /** Judgments are part of the attempt: saved, restored, exported and imported with it. An absent entry is unjudged. */
  decisions: PlanDecisions;
  /**
   * The numeric grader the attempt was created under (`NumericGrader`), set once and never changed. An attempt saved
   * before #372 has none and is graded by routing v1 for life: read it through `numericGraderOf`.
   */
  numericGrader?: NumericGrader;
  /**
   * Time used by each timed module the sitting has locked (#373). A new attempt starts with none recorded; an attempt
   * saved before #373 has no field, records none and shows its times as not recorded.
   */
  times?: PlanTimes;
}

/** The attempt's numeric grader: its own, or routing v1's when it was created before the field existed. */
export const numericGraderOf = (state: Pick<PlanState, 'numericGrader'>): NumericGrader =>
  state.numericGrader ?? LEGACY_NUMERIC_GRADER;

export interface CalculatorState {
  v: 1;
  angle: 'degrees' | 'radians';
  mode: 'scientific' | 'graphing';
  expressions: { id: string; text: string; visible: boolean }[];
  // The calculator UI owns the viewport and table layouts.
  viewport: unknown;
  tables: unknown;
}

export interface PlanTools { calculator?: CalculatorState }

export function validCalculator(value: unknown): value is CalculatorState {
  const c = value as CalculatorState;
  return fields(c, 'v', 'angle', 'mode', 'expressions', 'viewport', 'tables') && c.v === 1 &&
    (c.angle === 'degrees' || c.angle === 'radians') && (c.mode === 'scientific' || c.mode === 'graphing') &&
    Array.isArray(c.expressions) && c.expressions.every(row => fields(row, 'id', 'text', 'visible') &&
      typeof row.id === 'string' && !!row.id && typeof row.text === 'string' && typeof row.visible === 'boolean') &&
    new Set(c.expressions.map(row => row.id)).size === c.expressions.length && isBoundedPlanJson(c);
}

export const validPlanChoice = (value: unknown, count: number): value is string =>
  typeof value === 'string' && /^[A-Z]$/.test(value) && value.charCodeAt(0) - 65 < count;

/**
 * A paper item's work (ADR 0003 section 3): its completion flag, or, for an item with written parts (#360), the letters
 * of the parts marked complete, each once and in the item's own order. Nothing else, so a saved attempt holds no
 * response text for a handwritten question.
 */
export function validPaperResponse(value: unknown, parts: readonly string[] | undefined): boolean {
  if (!parts) return typeof value === 'boolean';
  if (!Array.isArray(value)) return false;
  let previous = -1;
  return value.every(letter => {
    const at = typeof letter === 'string' ? parts.indexOf(letter) : -1;
    if (at <= previous) return false;
    previous = at;
    return true;
  });
}

/** `parts` are the item's written-part letters from the manifest, for a paper item that has them. */
export function validPlanResponse(kind: string, value: unknown, count: number, parts?: readonly string[]) {
  return value === null || (kind === 'choice' ? validPlanChoice(value, count) :
    kind === 'numeric' ? typeof value === 'string' && value.length <= maxPlanStringLength : kind === 'paper' ? validPaperResponse(value, parts) :
      validResponse(value as ResponseDoc));
}

type Pending = { routePending: true; responses: Record<string, string> };
type Checkpoint = Pending | RouteDecision;
type RouteIdentity = { attempt: string; examHash: string; source: string };

/** Persist a pending lock and compare-and-replace it with its committed decision. */
export interface RouteCheckpointPort {
  read(key: RouteIdentity): unknown;
  write(key: RouteIdentity, expected: unknown, next: Checkpoint): void | Promise<void>;
}

export type PlanCommand =
  | { type: 'begin' | 'tick' | 'flush' | 'retry' | 'next' | 'back' | 'review' | 'pause' | 'continue' | 'skipBreak' | 'leave' | 'reopen' }
  | { type: 'calculator'; value: CalculatorState }
  | { type: 'go'; id: string }
  | { type: 'judge'; id: string; criterion: string; value: 0 | 1 | null }
  | { type: 'finish'; confirmed: boolean }
  | { type: 'respond'; id: string; value: Response }
  | { type: 'annotate'; id: string; payload: unknown }
  | { type: 'mark'; id: string; marked: boolean }
  | { type: 'eliminate'; id: string; option: string; eliminated: boolean };

function pendingResponses(value: unknown, source: OpenVersionedExam['manifest']['plan']['modules'][number]) {
  const pending = value as Partial<Pending>;
  if (fields(value, 'routePending', 'responses') && pending.routePending === true && record(pending.responses) &&
      Object.entries(pending.responses!).every(([id, response]) => typeof response === 'string' &&
        source.items.some(item => item.id === id && isRouteScorable(item)))) return pending.responses!;
  throw new Error('Invalid route checkpoint');
}

/**
 * Resume a persisted route transaction for a validated attempt, without reopening its source. Responses are graded
 * under the attempt's own numeric grader, the one its results use.
 */
export async function recoverPlanRoute(
  exam: OpenVersionedExam, checkpoint: RouteCheckpointPort, identity: RouteIdentity, grader: NumericGrader
) {
  const { plan, plan_hash } = exam.manifest;
  const index = plan.slots.findIndex(slot => slot.type === 'route' && slot.source === identity.source);
  const route = plan.slots[index];
  if (identity.examHash !== plan_hash || route?.type !== 'route') throw new Error('Invalid route identity');

  const existing = checkpoint.read(identity);
  const source = plan.modules.find(module => module.id === route.source)!;
  if (validRouteDecision(plan.profile, route, source, existing)) return existing;
  const responses = pendingResponses(existing, source);
  const scorable = source.items.filter(isRouteScorable);
  let correct = 0;
  {
    const { rule, keys } = await exam.routeKeys(route.source);
    if (!sameRule(rule, route.rule) || Object.keys(keys).length !== scorable.length ||
        scorable.some(item => {
          const key = keys[item.id];
          if (!Object.prototype.hasOwnProperty.call(keys, item.id)) return true;
          return item.kind === 'numeric' ? !validNumericKey(key) : typeof key !== 'string' || !key.trim();
        }))
      throw new Error('Invalid route keys');
    for (const item of scorable) {
      if (routeKeyMatches(item.kind, keys[item.id], responses[item.id], grader)) correct++;
    }
  }
  const decision: RouteDecision = { branch: correct >= route.rule.threshold ? 'upper' : 'lower', rule: route.rule };
  if (plan.profile === 'sat/1') decision.counts = { correct, scorable: scorable.length };
  await checkpoint.write(identity, existing, decision);
  return decision;
}

/** Whether `payload` can replace item `id`'s annotations: its orders unused by every other item, and 400 records at most. */
function fitsAttemptAnnotations(items: Readonly<Record<string, PlanItemState>>, id: string, payload: PlanAnnotations) {
  const orders = planAnnotationOrders(payload);
  const taken = new Set(orders);
  if (taken.size !== orders.length) return false;
  for (const [other, { annotations }] of Object.entries(items)) {
    if (other === id || annotations === undefined) continue;
    for (const order of planAnnotationOrders(annotations as PlanAnnotations)) {
      if (taken.has(order)) return false;
      taken.add(order);
    }
  }
  return taken.size <= PLAN_ANNOTATION_LIMIT;
}

export function createPlanSession({ exam, id, options, clock, checkpoint, persistence, calculator: calculatorSession }: {
  exam: OpenVersionedExam; id: string; options: PlanOptions;
  clock: { now(): number }; checkpoint?: RouteCheckpointPort;
  persistence?: {
    initial?: PlanState;
    save(state: PlanState): void;
    fitsEdit?(state: PlanState): boolean;
    flushClock?(now: number): void;
    owns(): boolean;
    transact?<T>(operation: () => T): T | Promise<T>;
  };
  /** Calculator lifecycle hooks for losing access and entering a part. */
  calculator?: { cancel(): void; reset(): void };
}) {
  const { plan, plan_hash, profile } = exam.manifest;
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  const prompts = new Map<string, Awaited<ReturnType<typeof exam.questions>>>();
  const listeners = new Set<() => void>();
  let job: Promise<boolean> | undefined;
  const initial: PlanState = persistence?.initial ?? {
    phase: { kind: 'loading' }, slot: 0, active: null, deadline: null, now: clock.now(), left: false,
    error: false, frozen: null, tools: {}, visited: [], locked: [], items: {}, routes: {}, decisions: {},
    // A new attempt is graded by the shared response grader for life (#372).
    numericGrader: NUMERIC_GRADER,
    // A new attempt records the time each timed module takes (#373).
    times: {}
  };
  let state: PlanState = freeze({ ...initial, decisions: initial.decisions ?? {}, saveFailed: false });

  const transact = <T>(operation: () => T) => persistence?.transact ? persistence.transact(operation) : operation();
  let observedNow = state.now;
  let savedNow = persistence?.initial?.now;
  let dispatchDepth = 0;
  // Confirmed finishes whose save has not settled, by slot. Each closes calculator access until it settles.
  const finishing: number[] = [];

  function notify() {
    for (const listener of listeners) listener();
  }

  function publish(next: PlanState) {
    state = freeze(next);
    syncCalculator();
    if (!dispatchDepth) notify();
  }

  function save(next: PlanState, keepOnFailure = false) {
    try {
      if (!validClock(next.now) || (next.deadline !== null && !validClock(next.deadline)) ||
          (next.phase.kind === 'break' && !validClock(next.phase.deadline)))
        throw new Error('Attempt clock is out of range');
      persistence?.save(next);
      savedNow = next.now;
      publish({ ...next, saveFailed: false });
    } catch (error) {
      publish({ ...(keepOnFailure ? next : state), saveFailed: true });
      throw error;
    }
  }

  function update(delta: Partial<PlanState>) {
    save({ ...state, ...delta });
  }

  const routeIdentity = (source: string) => ({ attempt: id, examHash: plan_hash, source });
  const decisionFor = (source: string) => Object.prototype.hasOwnProperty.call(state.routes, source) ? state.routes[source] : undefined;

  function policy() {
    const module = state.active && modules.get(state.active);
    if (!module) return null;
    const { phase } = state;
    const position = phase.kind === 'item' || phase.kind === 'review' ? phase : null;
    const access = modulePolicy(module, modules, options, position);
    return {
      ...access,
      // Expiry and a confirmed finish withdraw the part's tools at once, ahead of any save: the calculator (#350) and
      // the reference sheet (#377) alike. After expiry they stay withdrawn while a failed save waits for Retry; a
      // finish whose save fails does not take effect, so its tools come back with the part (see `runCommand`).
      tools: calculatorClosed()
        ? { ...access.tools, calculator: { ...access.tools.calculator, mode: 'off' as const }, reference: false }
        : access.tools,
      review: access.review?.map(item => ({
        ...item, number: prompts.get(item.module)?.items.find(prompt => prompt.id === item.id)?.number ?? 0
      })) ?? null
    };
  }

  async function openPart() {
    const slot = plan.slots[state.slot];
    const decision = slot?.type === 'route' ? decisionFor(slot.source) : undefined;
    const part = partAt(plan.slots, state.slot, decision);
    const module = part.kind === 'module' ? modules.get(part.module)! : undefined;
    // `clear` empties the calculator on entering a part that offers one. A part that is `off` leaves the saved state
    // as it is, whatever its `onEnter`, for the next part that offers a calculator to keep or clear (docs/contracts.md).
    const clears = module?.tools.calculator.onEnter === 'clear' && module.tools.calculator.mode !== 'off';
    if (clears) calculatorSession?.reset();
    else if (module?.tools.calculator.mode === 'off') calculatorSession?.cancel();
    if (persistence && savedNow === undefined) await transact(() => save(state));
    switch (part.kind) {
      case 'finished':
        await transact(() => update({ phase: part, active: null, deadline: null }));
        break;
      case 'break': {
        const start = state.deadline ?? state.now;
        await transact(() => update({ phase: { kind: 'break', deadline: start + part.minutes * minute }, active: null, deadline: null }));
        break;
      }
      case 'module': {
        const module = modules.get(part.module)!;
        for (const mid of [...module.includes, module.id]) {
          if (!prompts.has(mid)) prompts.set(mid, await exam.questions(mid));
        }
        const nextSlot = plan.slots[state.slot + 1];
        const existing = nextSlot?.type === 'route' ? checkpoint?.read(routeIdentity(module.id)) ?? null : null;
        const responses = record(existing) && Object.prototype.hasOwnProperty.call(existing, 'routePending')
          ? pendingResponses(existing, module) : {};
        const items = Object.fromEntries(module.items.map(({ id }) =>
          [id, { response: responses[id] ?? null, marked: false, eliminated: [] }]));
        if (nextSlot?.type === 'route' && existing !== null) {
          await transact(() => update({
            phase: { kind: 'routePending', source: module.id }, slot: state.slot + 1,
            active: null, deadline: null, visited: [...state.visited, module.id],
            locked: [...state.locked, module.id], items: { ...state.items, ...items }
          }));
          await openRoute(nextSlot);
          break;
        }
        await transact(() => update({
          phase: { kind: 'intro', module: module.id }, active: module.id, deadline: null,
          visited: [...state.visited, module.id], items: { ...state.items, ...items },
          tools: clears ? {} : state.tools
        }));
        break;
      }
      case 'routePending':
        throw new Error('Route requires a committed decision');
    }
  }

  function pendingFor(route: Route): Pending {
    const responses: Pending['responses'] = {};
    for (const item of modules.get(route.source)!.items.filter(isRouteScorable)) {
      const response = state.items[item.id]?.response;
      if (typeof response === 'string') responses[item.id] = response;
    }
    return { routePending: true, responses };
  }

  async function commitRoute(route: Route) {
    if (!state.locked.includes(route.source)) throw new Error('Route source is open');
    const identity = routeIdentity(route.source);
    if (persistence) {
      // The pending phase and its locked responses are already saved together.
      // Compare against that same record when committing the route.
      const pending = pendingFor(route);
      await recoverPlanRoute(exam, {
        read: () => pending,
        write: (_identity, _expected, decision) => transact(() => {
          if ('routePending' in decision) throw new Error('Expected a route decision');
          update({ routes: { ...state.routes, [route.source]: decision } });
        })
      }, identity, numericGraderOf(state));
    } else if (checkpoint) {
      if (checkpoint.read(identity) === null) await checkpoint.write(identity, null, pendingFor(route));
      const decision = await recoverPlanRoute(exam, checkpoint, identity, numericGraderOf(state));
      update({ routes: { ...state.routes, [route.source]: decision } });
    } else throw new Error('Missing route storage');
  }

  async function openRoute(route: Route) {
    if (persistence && !persistence.owns()) throw new Error('Attempt ownership changed');
    if (!decisionFor(route.source)) await commitRoute(route);
    await openPart();
  }

  function load(): Promise<boolean> {
    if (job) return job;
    job = Promise.resolve().then(async () => {
      const slot = plan.slots[state.slot];
      if (state.phase.kind !== 'loading' && state.phase.kind !== 'routePending') {
        const visible = state.active ? modules.get(state.active)! : null;
        for (const module of visible ? [...visible.includes, visible.id] : []) {
          if (!prompts.has(module)) prompts.set(module, await exam.questions(module));
        }
      } else if (slot?.type === 'route') await openRoute(slot);
      else await openPart();
      publish({ ...state, error: false });
      return true;
    }).catch(() => {
      publish({ ...state, error: !state.saveFailed || state.error });
      return false;
    }).finally(() => { job = undefined; });
    return job;
  }

  const expiredAt = (now: number) => {
    const { left, phase, deadline } = state;
    return !left && deadline !== null && now >= deadline &&
      (phase.kind === 'item' || phase.kind === 'review' || phase.kind === 'unscheduledBreak');
  };

  /**
   * Calculator access is derived from the session state, so it matches what reloading the saved attempt
   * would give. The only difference is a boundary observed but not yet saved: the deadline has passed on
   * this slot (it stays closed until the advance is saved, so a failed save cannot reopen it) or a
   * confirmed finish is waiting on its save (it reopens if the finish does not take effect).
   */
  const calculatorClosed = () => finishing.includes(state.slot) || expiredAt(observedNow);

  // Queued calculator work is invalidated on each open-to-closed edge, whichever change caused it.
  let closed = false;
  function syncCalculator() {
    const now = calculatorClosed();
    if (now && !closed) calculatorSession?.cancel();
    closed = now;
  }

  // Close access synchronously, ahead of any persistence await.
  function closeCalculator(boundary: () => void) {
    const open = !closed;
    boundary();
    if (open) publish({ ...state });
  }

  function observeCalculatorExpiry(now: number) {
    if (!expiredAt(now)) return false;
    closeCalculator(() => { observedNow = now; });
    return true;
  }

  /**
   * The time a timed module used when it ends at `anchor` (#373): its allowed time less what was left on its clock.
   * The deadline already carries any frozen time away, so that is not counted. Null for an untimed module, or an
   * attempt saved before times were recorded.
   */
  function timeAt(anchor: number): PlanTimes | null {
    const module = state.active && modules.get(state.active);
    if (!state.times || !module || state.deadline === null) return null;
    const minutes = modulePolicy(module, modules, options, null).minutes;
    if (minutes === null) return null;
    const allowed = minutes * minute;
    const endedBy = anchor >= state.deadline ? 'timeUp' : 'student';
    const used = endedBy === 'timeUp' ? allowed : Math.min(allowed, Math.max(0, allowed - (state.deadline - anchor)));
    return { ...state.times, [module.id]: { used, endedBy } };
  }

  function advance(anchor: number) {
    const slot = state.slot + 1;
    const next = plan.slots[slot];
    const phase: Phase = next?.type === 'route' ? { kind: 'routePending', source: next.source } : { kind: 'loading' };
    const active = state.active;
    const times = timeAt(anchor);
    if (!calculatorClosed()) calculatorSession?.cancel();
    update({
      phase, slot, deadline: anchor, active: null, locked: active ? [...state.locked, active] : state.locked,
      ...(times ? { times } : {})
    });
    return job ? job.then(load) : load();
  }

  const accept = () => Promise.resolve(true);
  const reject = () => Promise.resolve(false);

  const pendingEdits = new Set<Promise<boolean>>();
  type CommandTransaction = { result: Promise<boolean> };
  const pendingClock = new Map<string, CommandTransaction | Promise<CommandTransaction>>();

  function dispatch(command: PlanCommand, onEditAccepted?: () => void) {
    const result = runCommand(command, onEditAccepted);
    if (command.type === 'respond' || command.type === 'annotate' || command.type === 'mark' ||
        command.type === 'eliminate' || command.type === 'calculator' || command.type === 'judge') {
      pendingEdits.add(result);
      void result.then(() => pendingEdits.delete(result));
    }
    return result;
  }

  async function runCommand(command: PlanCommand, onEditAccepted?: () => void): Promise<boolean> {
    const observed = clock.now();
    if (validClock(observed)) {
      const now = Math.max(observedNow, observed);
      observeCalculatorExpiry(now);
      if (command.type === 'flush' && !state.left && (state.deadline !== null || state.phase.kind === 'break')) {
        observedNow = now;
        try { if (observedNow !== savedNow) persistence?.flushClock?.(observedNow); }
        catch { /* The regular save below can still persist the clock. */ }
      }
    }
    const finishingSlot = command.type === 'finish' && command.confirmed && !state.left &&
      !state.error && !state.saveFailed && !job && policy()?.finish ? state.slot : undefined;
    if (finishingSlot !== undefined) closeCalculator(() => { finishing.push(finishingSlot); });
    // Keep the lock over synchronous state changes only. Asset loads can wait
    // independently, including while a deadline advances to a new slot.
    const clockCommand = command.type === 'tick' || command.type === 'flush';
    try {
      const pending = pendingClock.get(command.type);
      if (pending) return await (await pending).result;
      const transaction = transact(() => {
        const before = state;
        dispatchDepth++;
        try {
          if (persistence && !persistence.owns()) {
            publish({ ...state });
            return { result: reject() };
          }
          return { result: apply(command, onEditAccepted) };
        } finally {
          dispatchDepth--;
          if (!dispatchDepth && before !== state) notify();
        }
      });
      if (clockCommand) pendingClock.set(command.type, transaction);
      let result: Promise<boolean>;
      try {
        ({ result } = await transaction);
      } finally {
        if (clockCommand) pendingClock.delete(command.type);
      }
      return await result;
    } catch {
      if (!state.saveFailed) publish({ ...state, saveFailed: true });
      return false;
    } finally {
      // The finish saved, or it did not take effect (a queued command won, or the save failed) and the
      // student is still on this slot: access follows the state again unless the deadline has passed.
      if (finishingSlot !== undefined) {
        finishing.splice(finishing.indexOf(finishingSlot), 1);
        if (state.slot === finishingSlot) publish({ ...state });
      }
    }
  }

  function edit(delta: Partial<PlanState>, onAccepted?: () => void) {
    const next = { ...state, ...delta };
    if (persistence?.fitsEdit?.(next) === false) return reject();
    onAccepted?.();
    save(next, true);
    return accept();
  }

  /**
   * The section timer's view state (#435): whether the student hid the digits, and whether the five-minute notice was
   * dismissed, for the part on the clock. These belong to this window's view of the sitting, like the legacy frame's
   * open panels; they are not part of the attempt, so the v2 snapshot, its exports and imports (#340) are unchanged. A
   * new part opens shown with its notice not yet dismissed.
   */
  let timerView = { module: null as string | null, hidden: false, dismissed: false };
  function timerState() {
    if (timerView.module !== state.active) timerView = { module: state.active, hidden: false, dismissed: false };
    return timerView;
  }

  /** The timer the frame draws, or null where no part clock runs on screen: untimed, between parts, or left. */
  function timer() {
    const { phase, deadline, left, active } = state;
    if (left || !active || deadline === null || (phase.kind !== 'item' && phase.kind !== 'review')) return null;
    const remainingSeconds = seconds(remainingMs(deadline, state.now));
    const view = timerState();
    // ADR 0001 section 6 and DEC-24: from 5:00 the digits show in red and cannot be hidden.
    const warning = remainingSeconds <= WARNING_SECONDS;
    return { remainingSeconds, hidden: view.hidden && !warning, warning, noticeOpen: warning && !view.dismissed && remainingSeconds > 0 };
  }

  // The criteria each finished item can be judged on, learnt from the answers that `results()` loads.
  const rubrics = new Map<string, Set<string>>();

  /** Judge one criterion of a finished sitting. Only a criterion the answers name, on an item the sitting visited. */
  function judge(command: Extract<PlanCommand, { type: 'judge' }>, onEditAccepted?: () => void) {
    const { id, criterion, value } = command;
    if (state.phase.kind !== 'finished' || !(value === 0 || value === 1 || value === null) ||
        !rubrics.get(id)?.has(criterion)) return reject();
    const { [id]: current = {}, ...others } = state.decisions;
    const { [criterion]: _previous, ...rest } = current;
    const judged = value === null ? rest : { ...rest, [criterion]: value };
    const decisions: PlanDecisions = Object.keys(judged).length ? { ...others, [id]: judged } : others;
    return edit({ decisions }, onEditAccepted);
  }

  function apply(command: PlanCommand, onEditAccepted?: () => void): Promise<boolean> {
    const observed = clock.now();
    if (!validClock(observed)) return reject();
    const now = observedNow = Math.max(observedNow, observed);
    const { phase, deadline } = state;
    if (state.left) {
      if (command.type === 'flush') return accept();
      if (command.type !== 'reopen') return reject();
      update({ left: false, now, deadline: state.frozen === null ? deadline : now + state.frozen, frozen: null });
      return dispatch({ type: 'tick' });
    }
    const expired = observeCalculatorExpiry(now);
    if (now !== state.now) publish({ ...state, now });
    const retryingSave = command.type === 'retry' && state.saveFailed;
    if (retryingSave) save(state);
    if (command.type === 'flush' && !state.saveFailed && now !== savedNow &&
        (deadline !== null || phase.kind === 'break')) save(state);
    if (state.saveFailed && !(command.type === 'respond' || command.type === 'annotate' || command.type === 'mark' ||
        command.type === 'eliminate' || command.type === 'calculator' || command.type === 'judge')) return reject();
    const working = phase.kind === 'item' || phase.kind === 'review' || phase.kind === 'unscheduledBreak';
    if (expired && deadline !== null) {
      const advancing = advance(deadline);
      return command.type === 'tick' || command.type === 'flush' || command.type === 'retry' ? advancing : advancing.then(() => false);
    }
    if (command.type === 'tick' || command.type === 'flush') return accept();
    if (job) return reject();
    if (command.type === 'retry') {
      if (state.error || (retryingSave && (phase.kind === 'loading' || phase.kind === 'routePending'))) return load();
      return retryingSave ? accept() : reject();
    }
    if (command.type === 'leave') {
      calculatorSession?.cancel();
      const frozen = working && options.clockOnExit === 'freezes' && deadline !== null ? remainingMs(deadline, now) : null;
      update({ left: true, frozen });
      return accept();
    }
    if (state.error) return reject();
    if (command.type === 'judge') return judge(command, onEditAccepted);
    if (phase.kind === 'break' && (command.type === 'skipBreak' || (command.type === 'continue' && now >= phase.deadline)))
      return advance(now);
    const access = policy();
    if (!access) return reject();
    if (phase.kind === 'intro' && command.type === 'begin') {
      update({
        phase: { kind: 'item', id: access.items[0].id },
        deadline: access.minutes === null ? null : now + access.minutes * minute
      });
      return accept();
    }
    if (phase.kind === 'unscheduledBreak' && command.type === 'continue') {
      update({ phase: phase.from });
      return accept();
    }
    if (phase.kind !== 'item' && phase.kind !== 'review') return reject();
    if (command.type === 'pause') {
      calculatorSession?.cancel();
      update({ phase: { kind: 'unscheduledBreak', from: phase } });
      return accept();
    }
    if (command.type === 'finish' && command.confirmed && access.finish)
      return advance(now);
    if (command.type === 'review' && access.review && phase.kind === 'item') {
      update({ phase: { kind: 'review' } });
      return accept();
    }
    if (command.type === 'go' || command.type === 'next' || command.type === 'back') {
      const destination = command.type === 'go' ? access.jumps.find(item => item.id === command.id) :
        command.type === 'next' ? access.next : access.previous;
      if (!destination) {
        if (command.type === 'next' && access.nextReview) return dispatch({ type: 'review' });
        return reject();
      }
      update({ phase: { kind: 'item', id: destination.id } });
      return accept();
    }
    if (command.type === 'calculator') {
      const { mode } = access.tools.calculator;
      if (!validCalculator(command.value) || mode === 'off' || (mode !== 'switchable' && mode !== command.value.mode))
        return reject();
      return edit({ tools: { calculator: structuredClone(command.value) } }, onEditAccepted);
    }
    if (command.type !== 'respond' && command.type !== 'mark' && command.type !== 'eliminate' && command.type !== 'annotate') return reject();
    if (phase.kind !== 'item' || phase.id !== command.id) return reject();
    const item = access.current;
    if (!item?.writable) return reject();
    const saved = state.items[item.id];
    const next = { ...saved };
    const validChoice = (value: unknown) => validPlanChoice(value, profile.option_count);
    if (command.type === 'annotate') {
      // ADR 0007: a valid v1 payload for the open item's own surfaces, whose orders no other item uses, within the
      // attempt's 400 records. Only `annotations` changes; an edit or a removal at the limit still fits.
      // The passage surface (#373) is the item's where its loaded question or its plan record has one.
      const question = prompts.get(item.module)?.items.find(prompt => prompt.id === item.id) as { passage?: unknown } | undefined;
      const planned = modules.get(item.module)?.items.find(entry => entry.id === item.id) as { passage?: unknown } | undefined;
      const surfaces = planSurfaces({ kind: item.kind, passage: question?.passage ?? planned?.passage }, profile.option_count);
      if (!isBoundedPlanJson(command.payload) || !validPlanAnnotations(command.payload, surfaces) ||
          !fitsAttemptAnnotations(state.items, item.id, command.payload)) return reject();
      next.annotations = structuredClone(command.payload);
    } else if (command.type === 'mark') {
      if (typeof command.marked !== 'boolean') return reject();
      next.marked = command.marked;
    } else if (command.type === 'eliminate') {
      if (item.kind !== 'choice' || !validChoice(command.option) || typeof command.eliminated !== 'boolean') return reject();
      next.eliminated = command.eliminated ? [...new Set([...saved.eliminated, command.option])] :
        saved.eliminated.filter(option => option !== command.option);
      if (command.eliminated && next.response === command.option) next.response = null;
    } else {
      const { value } = command;
      const parts = modules.get(item.module)?.items.find(entry => entry.id === item.id)?.parts;
      if (!validPlanResponse(item.kind, value, profile.option_count, parts)) return reject();
      next.response = structuredClone(value);
      next.eliminated = saved.eliminated.filter(option => option !== value);
    }
    return edit({ items: { ...state.items, [item.id]: next } }, onEditAccepted);
  }

  return {
    id, title: plan.title, dispatch, owns: () => persistence?.owns() ?? true, ready: load(), getState: () => state, policy,
    timer,
    /** The options the attempt was begun with, as saved with it: a restored or imported attempt keeps its own. */
    options: Object.freeze({ ...options }) as Readonly<PlanOptions>,
    /** Hide or show the digits (DEC-23). Refused in the five-minute state, where the timer stays shown (DEC-24). */
    setTimerHidden(hidden: boolean) {
      const shown = timer();
      if (!shown || shown.warning || typeof hidden !== 'boolean') return false;
      timerState().hidden = hidden;
      publish({ ...state });
      return true;
    },
    /** Close the five-minute notice for this part (UI-TIMER-22); the red digits stay. */
    dismissFiveMinuteNotice() {
      if (!timer()?.noticeOpen) return false;
      timerState().dismissed = true;
      publish({ ...state });
      return true;
    },
    /** A visited module's loaded questions, for drawing the open part and the earlier parts it includes. */
    questions(module: string) {
      return state.left ? undefined : prompts.get(module);
    },
    async stateAfterEdits() {
      await Promise.all(pendingEdits);
      return state;
    },
    question(itemId: string) {
      if (state.left || state.phase.kind !== 'item' || state.phase.id !== itemId) return undefined;
      const visible = policy()?.items.find(item => item.id === itemId);
      return visible && prompts.get(visible.module)?.items.find(item => item.id === itemId);
    },
    remaining() {
      const deadline = state.phase.kind === 'break' ? state.phase.deadline : state.active ? state.deadline : null;
      return deadline === null ? null : seconds(remainingMs(deadline, state.now));
    },
    async results() {
      if (state.left || state.phase.kind !== 'finished') return null;
      const answers = await Promise.all(state.visited.map(async mid => [mid, await exam.answers(mid)] as const));
      rubrics.clear();
      // Only what the results model would show: a written, non-pretest item of a visited module with a usable rubric.
      for (const [mid, { items }] of answers) {
        for (const { id: item, ...planned } of plan.modules.find(module => module.id === mid)?.items ?? []) {
          const criteria = isWritten(planned) ? usableRubric(items[item]) : null;
          if (criteria) rubrics.set(item, new Set(criteria.map(criterion => criterion.id)));
        }
      }
      return answers;
    },
    /** The prompts of the modules the finished sitting visited, for showing each response beside its rubric. */
    async reviewQuestions() {
      if (state.left || state.phase.kind !== 'finished') return null;
      return Promise.all(state.visited.map(async mid => {
        const loaded = prompts.get(mid) ?? await exam.questions(mid);
        prompts.set(mid, loaded);
        return [mid, loaded] as const;
      }));
    },
    manifest: exam.manifest,
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    }
  };
}

export type PlanSession = ReturnType<typeof createPlanSession>;
