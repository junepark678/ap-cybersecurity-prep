import type { ResponseDoc } from '../contracts/session';
import { modulePolicy, partAt, sameRule, type OpenVersionedExam, type Route, type RouteDecision } from './plan';
import { minute, remainingMs, seconds } from './time';
import { fields, freeze, isJson, validClock, validResponse } from './validation';

export type PlanOptions = {
  timing: 'standard' | 'extended' | 'untimed';
  allowEarlyEnd: boolean;
  clockOnExit: 'runs' | 'freezes';
};

type Response = string | boolean | ResponseDoc | null;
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

interface PlanState {
  phase: Phase;
  slot: number;
  active: string | null;
  deadline: number | null;
  now: number;
  left: boolean;
  error: boolean;
  visited: string[];
  locked: string[];
  items: Record<string, PlanItemState>;
  routes: Record<string, RouteDecision>;
}

type Pending = { routePending: true; responses: Record<string, string> };
type Checkpoint = Pending | RouteDecision;
type RouteIdentity = { attempt: string; examHash: string; source: string };

/** Persist a pending lock and compare-and-replace it with its committed decision. */
export interface RouteCheckpointPort {
  read(key: RouteIdentity): unknown;
  write(key: RouteIdentity, expected: unknown, next: Checkpoint): void;
}

export type PlanCommand =
  | { type: 'begin' | 'tick' | 'retry' | 'next' | 'back' | 'review' | 'pause' | 'continue' | 'skipBreak' | 'leave' | 'reopen' }
  | { type: 'go'; id: string }
  | { type: 'finish'; confirmed: boolean }
  | { type: 'respond'; id: string; value: Response }
  | { type: 'annotate'; id: string; payload: unknown }
  | { type: 'mark'; id: string; marked: boolean }
  | { type: 'eliminate'; id: string; option: string; eliminated: boolean };

const scored = ({ kind, pretest }: { kind: string; pretest?: boolean }) =>
  (kind === 'choice' || kind === 'numeric') && !pretest;

export function createPlanSession({ exam, id, options, clock, checkpoint }: {
  exam: OpenVersionedExam; id: string; options: PlanOptions;
  clock: { now(): number }; checkpoint: RouteCheckpointPort;
}) {
  const { plan, plan_hash, profile } = exam.manifest;
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  const prompts = new Map<string, Awaited<ReturnType<typeof exam.questions>>>();
  const listeners = new Set<() => void>();
  let job: Promise<boolean> | undefined;
  let frozen: number | null = null;
  let state: PlanState = freeze({
    phase: { kind: 'loading' }, slot: 0, active: null, deadline: null, now: clock.now(), left: false,
    error: false, visited: [], locked: [], items: {}, routes: {}
  });

  function update(delta: Partial<PlanState>) {
    state = freeze({ ...state, ...delta });
    for (const listener of listeners) listener();
  }

  function policy() {
    const module = state.active && modules.get(state.active);
    if (!module) return null;
    const { phase } = state;
    const position = phase.kind === 'item' || phase.kind === 'review' ? phase : null;
    const access = modulePolicy(module, modules, options, position);
    return {
      ...access,
      review: access.review?.map(item => ({
        ...item, number: prompts.get(item.module)!.items.find(prompt => prompt.id === item.id)!.number
      })) ?? null
    };
  }

  async function openPart() {
    const slot = plan.slots[state.slot];
    const decision = slot?.type === 'route' ? state.routes[slot.source] : undefined;
    const part = partAt(plan.slots, state.slot, decision);
    switch (part.kind) {
      case 'finished':
        update({ phase: part, active: null, deadline: null });
        break;
      case 'break': {
        const start = state.deadline ?? state.now;
        update({ phase: { kind: 'break', deadline: start + part.minutes * minute }, active: null, deadline: null });
        break;
      }
      case 'module': {
        const module = modules.get(part.module)!;
        if (!prompts.has(module.id)) prompts.set(module.id, await exam.questions(module.id));
        const items = Object.fromEntries(module.items.map(({ id }) => [id, { response: null, marked: false, eliminated: [] }]));
        update({
          phase: { kind: 'intro', module: module.id }, active: module.id, deadline: null,
          visited: [...state.visited, module.id], items: { ...state.items, ...items }
        });
        break;
      }
      case 'routePending':
        throw new Error('Route requires a committed decision');
    }
  }

  function pendingFor(route: Route): Pending {
    const responses: Pending['responses'] = {};
    for (const item of modules.get(route.source)!.items.filter(scored)) {
      const response = state.items[item.id]?.response;
      if (typeof response === 'string') responses[item.id] = response;
    }
    return { routePending: true, responses };
  }

  async function commitRoute(route: Route) {
    if (!state.locked.includes(route.source)) throw new Error('Route source is open');
    const identity = { attempt: id, examHash: plan_hash, source: route.source };
    const existing = checkpoint.read(identity);
    if (fields(existing, 'branch', 'rule') && partAt(plan.slots, state.slot, existing).kind === 'module') {
      const decision = { branch: (existing as RouteDecision).branch, rule: route.rule };
      update({ routes: { ...state.routes, [route.source]: decision } });
      return;
    }
    const pending = pendingFor(route);
    if (existing === null) checkpoint.write(identity, null, pending);
    else if (JSON.stringify(existing) !== JSON.stringify(pending)) throw new Error('Invalid route checkpoint');

    let correct = 0;
    {
      const { rule, keys } = await exam.routeKeys(route.source);
      const scorable = modules.get(route.source)!.items.filter(scored);
      if (!sameRule(rule, route.rule) || Object.keys(keys).length !== scorable.length ||
          scorable.some(item => !Object.prototype.hasOwnProperty.call(keys, item.id) || typeof keys[item.id] !== 'string' || !keys[item.id].trim()))
        throw new Error('Invalid route keys');
      for (const item of scorable) {
        // Numeric keys use exact text after trimming outer whitespace. Input remains verbatim.
        const response = pending.responses[item.id]?.trim();
        if (response && response === keys[item.id].trim()) correct++;
      }
    }
    const decision: RouteDecision = { branch: correct >= route.rule.threshold ? 'upper' : 'lower', rule: route.rule };
    checkpoint.write(identity, pending, decision);
    update({ routes: { ...state.routes, [route.source]: decision } });
  }

  function load(): Promise<boolean> {
    if (job) return job;
    job = Promise.resolve().then(async () => {
      update({ error: false });
      const slot = plan.slots[state.slot];
      if (slot?.type === 'route' && !state.routes[slot.source]) await commitRoute(slot);
      await openPart();
      return true;
    }).catch(() => {
      update({ error: true });
      return false;
    }).finally(() => { job = undefined; });
    return job;
  }

  function advance(anchor: number) {
    const slot = state.slot + 1;
    const next = plan.slots[slot];
    const phase: Phase = next?.type === 'route' ? { kind: 'routePending', source: next.source } : { kind: 'loading' };
    const active = state.active;
    update({ phase, slot, deadline: anchor, active: null, locked: active ? [...state.locked, active] : state.locked });
    return load();
  }

  const accept = () => Promise.resolve(true);
  const reject = () => Promise.resolve(false);

  function dispatch(command: PlanCommand): Promise<boolean> {
    const observed = clock.now();
    if (!validClock(observed)) return reject();
    const now = Math.max(state.now, observed);
    const { phase, deadline } = state;
    if (state.left) {
      if (command.type !== 'reopen') return reject();
      update({ left: false, now, deadline: frozen === null ? deadline : now + frozen });
      frozen = null;
      return dispatch({ type: 'tick' });
    }
    if (now !== state.now) update({ now });
    const working = phase.kind === 'item' || phase.kind === 'review' || phase.kind === 'unscheduledBreak';
    if (working && deadline !== null && now >= deadline) {
      const advancing = advance(deadline);
      return command.type === 'tick' ? advancing : advancing.then(() => false);
    }
    if (command.type === 'tick') return accept();
    if (job) return reject();
    if (command.type === 'retry' && state.error) return load();
    if (command.type === 'leave') {
      if (working && options.clockOnExit === 'freezes' && deadline !== null) frozen = remainingMs(deadline, now);
      update({ left: true });
      return accept();
    }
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
    if (command.type !== 'respond' && command.type !== 'mark' && command.type !== 'eliminate' && command.type !== 'annotate') return reject();
    if (phase.kind !== 'item' || phase.id !== command.id) return reject();
    const item = access.current;
    if (!item?.writable) return reject();
    const saved = state.items[item.id];
    const next = { ...saved };
    const validChoice = (value: unknown) => typeof value === 'string' &&
      /^[A-Z]$/.test(value) && value.charCodeAt(0) - 65 < profile.option_count;
    if (command.type === 'annotate') {
      if (!isJson(command.payload)) return reject();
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
      const valid = value === null || (item.kind === 'choice' ? validChoice(value) :
        item.kind === 'numeric' ? typeof value === 'string' : item.kind === 'paper' ? typeof value === 'boolean' : typeof value === 'object' && validResponse(value));
      if (!valid) return reject();
      next.response = structuredClone(value);
      next.eliminated = saved.eliminated.filter(option => option !== value);
    }
    update({ items: { ...state.items, [item.id]: next } });
    return accept();
  }

  return {
    id, title: plan.title, dispatch, ready: load(), getState: () => state, policy,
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
      return Promise.all(state.visited.map(async mid => [mid, await exam.answers(mid)] as const));
    },
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    }
  };
}
