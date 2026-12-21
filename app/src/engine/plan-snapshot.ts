import { LEGACY_NUMERIC_GRADER, modulePolicy, NUMERIC_GRADER, partAt, validRouteDecision, type OpenVersionedExam, type RouteDecision } from './plan';
import { planSurfaces, validAttemptAnnotations, withoutAnnotations } from './plan-annotations';
import { validCalculator, validPlanChoice, validPlanResponse, type PlanModuleTime, type PlanOptions, type PlanState } from './plan-session';
import { criterionName, isWritten } from './rubric';
import { minute } from './time';
import { fields, isBoundedPlanJson, maxPlanJsonValues, record, validClock } from './validation';

export interface PlanSnapshot {
  version: 2;
  id: string;
  examId: string;
  examHash: string;
  options: PlanOptions;
  state: PlanState;
}

export function planIdentity({ manifest }: OpenVersionedExam) {
  const { program, edition, form } = manifest.plan;
  return [program, edition, form].join('/');
}

const jsonBytes = (value: unknown) => new TextEncoder().encode(JSON.stringify(value)).length;
const emptyItemBytes = jsonBytes({ response: null, marked: false, eliminated: [] });
const longestTime: PlanModuleTime = { used: Number.MAX_SAFE_INTEGER, endedBy: 'student' };

export function fitsPlanSnapshot(snapshot: PlanSnapshot, fileBytesLeft: number, exam?: OpenVersionedExam) {
  if (!exam) return fileBytesLeft >= 0 && isBoundedPlanJson(snapshot);
  const { plan } = exam.manifest;
  const modules: Modules = new Map(plan.modules.map(module => [module.id, module]));
  const { phase, slot, visited, locked, routes, active, now, deadline, frozen, left } = snapshot.state;
  const remaining = new Set<string>();
  // Budget for the largest phase (a paused item) and replace the current
  // metadata's byte cost with a bound for its largest representation.
  const position = phase.kind === 'unscheduledBreak' ? phase.from : phase;
  const phaseValues = 1 + Object.keys(position).length + (phase.kind === 'unscheduledBreak' ? 2 : 0);
  let values = 5 - phaseValues;
  let bytes = 256 - jsonBytes({ phase, slot, active, now, deadline, frozen, left });
  let phaseIdBytes = 0;
  for (const entry of plan.slots.slice(slot)) {
    if (entry.type === 'module') remaining.add(entry.module);
    if (entry.type === 'route') {
      remaining.add(entry.lower);
      remaining.add(entry.upper);
      phaseIdBytes = Math.max(phaseIdBytes, jsonBytes(entry.source));
      if (!Object.prototype.hasOwnProperty.call(routes, entry.source)) {
        const decision: RouteDecision = { branch: 'lower', rule: entry.rule };
        values += 6;
        if (plan.profile === 'sat/1') {
          const max = plan.modules.find(module => module.id === entry.source)!.items.length;
          decision.counts = { correct: max, scorable: max };
          values += 3;
        }
        bytes += jsonBytes(entry.source) + jsonBytes(decision) + 2;
      }
    }
  }
  for (const module of plan.modules) {
    if (!remaining.has(module.id)) continue;
    const moduleBytes = jsonBytes(module.id);
    phaseIdBytes = Math.max(phaseIdBytes, moduleBytes);
    if (!locked.includes(module.id)) {
      values++;
      bytes += moduleBytes + 1;
    }
    for (const item of module.items) {
      const itemBytes = jsonBytes(item.id);
      phaseIdBytes = Math.max(phaseIdBytes, itemBytes);
      if (!visited.includes(module.id)) {
        values += 4;
        bytes += itemBytes + emptyItemBytes + 2;
      }
    }
    if (!visited.includes(module.id)) {
      values++;
      bytes += moduleBytes + 1;
    }
    // Room for the time a timed module will record when it locks (#373), in an attempt that records times.
    if (snapshot.state.times && !locked.includes(module.id) && allowedTime(modules, module.id, snapshot.options) !== null) {
      values += 3;
      bytes += moduleBytes + jsonBytes(longestTime) + 2;
    }
  }
  return fileBytesLeft >= bytes + 2 * phaseIdBytes && isBoundedPlanJson(snapshot, maxPlanJsonValues - values);
}

/**
 * Judgments belong to a finished sitting and to written items it visited. The criterion ids are checked against the
 * answers when results open: the snapshot has only the plan, which does not name them.
 */
function validPlanDecisions(value: unknown, phase: string, expected: readonly { id: string; kind: string; pretest?: boolean }[]) {
  if (value === undefined) return true;
  if (!record(value)) return false;
  const entries = Object.entries(value as Record<string, unknown>);
  if (entries.length && phase !== 'finished') return false;
  const written = new Set(expected.filter(isWritten).map(item => item.id));
  return entries.every(([id, criteria]) => written.has(id) && record(criteria) && Object.keys(criteria as object).length > 0 &&
    Object.entries(criteria as Record<string, unknown>).every(([criterion, decision]) =>
      criterionName.test(criterion) && (decision === 0 || decision === 1)));
}

type Modules = ReadonlyMap<string, OpenVersionedExam['manifest']['plan']['modules'][number]>;

/** A module's allowed time in milliseconds under the attempt's options, or null when it is untimed. */
function allowedTime(modules: Modules, id: string, options: PlanOptions) {
  const minutes = modulePolicy(modules.get(id)!, modules, options, null).minutes;
  return minutes === null ? null : minutes * minute;
}

/**
 * Time used (#373) is kept only for a timed module the sitting has locked: whole milliseconds within its allowed time,
 * all of it when the time ran out. A module locked without a time (a route recovered from its checkpoint) is allowed.
 */
function validPlanTimes(value: unknown, locked: readonly string[], modules: Modules, options: PlanOptions) {
  if (!record(value)) return false;
  return Object.entries(value as Record<string, unknown>).every(([id, entry]) => {
    if (!locked.includes(id) || !fields(entry, 'used', 'endedBy')) return false;
    const allowed = allowedTime(modules, id, options);
    const { used, endedBy } = entry as PlanModuleTime;
    return allowed !== null && Number.isSafeInteger(used) && used >= 0 && used <= allowed &&
      (endedBy === 'student' || (endedBy === 'timeUp' && used === allowed));
  });
}

export function validPlanSnapshot(value: unknown, exam: OpenVersionedExam): value is PlanSnapshot {
  if (!fields(value, 'version', 'id', 'examId', 'examHash', 'options', 'state') || !isBoundedPlanJson(value)) return false;
  const { version, id, examId, examHash, options, state } = value as PlanSnapshot;
  const { plan, profile, plan_hash } = exam.manifest;
  if (version !== 2 || typeof id !== 'string' || !id.trim() || examId !== planIdentity(exam) || examHash !== plan_hash ||
      !fields(options, 'timing', 'allowEarlyEnd', 'clockOnExit') || !['standard', 'extended', 'untimed'].includes(options.timing) ||
      typeof options.allowEarlyEnd !== 'boolean' || !['runs', 'freezes'].includes(options.clockOnExit)) return false;
  // A sitting saved before judgments existed has no `decisions`: it reads as nothing judged yet.
  if (!record(state)) return false;
  const names = ['phase', 'slot', 'active', 'deadline', 'now', 'left', 'error', 'frozen', 'tools', 'visited', 'locked', 'items', 'routes'];
  const judged = Object.prototype.hasOwnProperty.call(state, 'decisions');
  // A sitting saved before #372 has no `numericGrader`: it keeps routing v1's numeric grading (`numericGraderOf`).
  const graded = Object.prototype.hasOwnProperty.call(state, 'numericGrader');
  // A sitting saved before #373 has no `times`: it records none, and its results say so.
  const timed = Object.prototype.hasOwnProperty.call(state, 'times');
  if (!fields(state, ...names, ...(judged ? ['decisions'] : []), ...(graded ? ['numericGrader'] : []),
    ...(timed ? ['times'] : []))) return false;
  if (graded && state.numericGrader !== LEGACY_NUMERIC_GRADER && state.numericGrader !== NUMERIC_GRADER) return false;
  const { phase, slot, active, deadline, now, left, error, frozen, tools, visited, locked, items, routes } = state;
  if (!record(phase) || !Number.isSafeInteger(slot) || slot < 0 || slot > plan.slots.length ||
      !validClock(now) || (deadline !== null && !validClock(deadline)) || typeof left !== 'boolean' || typeof error !== 'boolean' ||
      !record(routes) || !record(items) || !Array.isArray(visited) || !Array.isArray(locked)) return false;
  const calculator: unknown = tools?.calculator;
  if (!fields(tools) && (!fields(tools, 'calculator') || (!validCalculator(calculator) &&
      !(record(calculator) && Number.isSafeInteger((calculator as { v?: number }).v) && (calculator as { v?: number }).v !== 1)))) return false;

  const modules = new Map(plan.modules.map(module => [module.id, module]));
  const expectedVisited: string[] = [];
  const expectedLocked: string[] = [];
  const expectedRoutes: string[] = [];
  for (let i = 0; i <= slot; i++) {
    const entry = plan.slots[i];
    const route = entry?.type === 'route' ? entry : undefined;
    const decision = route && Object.prototype.hasOwnProperty.call(routes, route.source) ? routes[route.source] : undefined;
    const part = partAt(plan.slots, i, decision);
    if (decision !== undefined) {
      if (!route || !validRouteDecision(plan.profile, route, modules.get(route.source)!, decision,
        id => items[id]?.response)) return false;
      expectedRoutes.push(route.source);
    }
    if (i < slot) {
      if (part.kind === 'routePending') return false;
      if (part.kind === 'module') {
        expectedVisited.push(part.module);
        expectedLocked.push(part.module);
      }
      continue;
    }
    const opened = part.kind === 'module' && phase.kind !== 'loading' && phase.kind !== 'routePending';
    if (opened && part.kind === 'module') expectedVisited.push(part.module);
    if (active !== (opened && part.kind === 'module' ? part.module : null)) return false;
    if (phase.kind === 'routePending') {
      if (!route || !fields(phase, 'kind', 'source') || phase.source !== route.source) return false;
    } else if (route && !opened) return false;
    else if (phase.kind === 'loading') {
      if (!fields(phase, 'kind') || (deadline === null ? i !== 0 : deadline > now || i === 0)) return false;
    } else if (part.kind === 'finished') {
      if (phase.kind !== 'finished' || !fields(phase, 'kind') || deadline !== null) return false;
    } else if (part.kind === 'break') {
      if (phase.kind !== 'break' || !fields(phase, 'kind', 'deadline') || !validClock(phase.deadline) ||
          phase.deadline < part.minutes * minute || phase.deadline > now + part.minutes * minute || deadline !== null) return false;
    } else if (opened && active) {
      const module = modules.get(active)!;
      const position = phase.kind === 'unscheduledBreak' ? phase.from : phase;
      if (!record(position) || (phase.kind === 'unscheduledBreak' && !fields(phase, 'kind', 'from'))) return false;
      const policy = modulePolicy(module, modules, options, null);
      if (position.kind === 'intro') {
        if (phase.kind !== 'intro' || !fields(position, 'kind', 'module') || position.module !== active || deadline !== null) return false;
      } else {
        if (position.kind === 'review' ? !fields(position, 'kind') || !policy.review :
            position.kind !== 'item' || !fields(position, 'kind', 'id') || !policy.items.some(item => item.id === position.id)) return false;
        if (policy.minutes === null ? deadline !== null : deadline === null || deadline > now + policy.minutes * minute) return false;
        if (left && options.clockOnExit === 'freezes' && deadline !== null) {
          if (frozen === null || frozen <= 0 || frozen !== deadline - now) return false;
        } else if (frozen !== null) return false;
      }
    } else return false;
  }

  if (phase.kind === 'routePending' && (deadline === null || deadline > now)) return false;
  if (frozen !== null && (!validClock(frozen) || !active || phase.kind === 'intro')) return false;
  if (visited.length !== expectedVisited.length || visited.some((id, i) => id !== expectedVisited[i]) ||
      locked.length !== expectedLocked.length || locked.some((id, i) => id !== expectedLocked[i]) ||
      !fields(routes, ...expectedRoutes)) return false;
  const expectedItems = expectedVisited.flatMap(id => modules.get(id)!.items);
  const choice = (value: unknown) => validPlanChoice(value, profile.option_count);
  const unstarted = phase.kind === 'intro' && active ? new Set(modules.get(active)!.items.map(item => item.id)) : null;
  if (!validPlanDecisions(state.decisions, phase.kind, expectedItems)) return false;
  if (timed && !validPlanTimes(state.times, locked, modules, options)) return false;
  return fields(items, ...expectedItems.map(item => item.id)) && expectedItems.every(({ id, kind, parts }) => {
    const item = items[id];
    return fields(item, 'response', 'marked', 'eliminated', ...(Object.prototype.hasOwnProperty.call(item ?? {}, 'annotations') ? ['annotations'] : [])) &&
      typeof item.marked === 'boolean' && Array.isArray(item.eliminated) &&
      (kind === 'choice' ? item.eliminated.every(choice) && new Set(item.eliminated).size === item.eliminated.length &&
        !item.eliminated.some(option => option === item.response) : item.eliminated.length === 0) &&
      validPlanResponse(kind, item.response, profile.option_count, parts) && (!unstarted?.has(id) ||
        (item.response === null && !item.marked && !item.eliminated.length && item.annotations === undefined));
  });
}

function hasPlanClockHeadroom(exam: OpenVersionedExam, snapshot: PlanSnapshot) {
  const { plan } = exam.manifest;
  const { phase, slot, now, frozen, routes } = snapshot.state;
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  const minutes = (id: string) => modulePolicy(modules.get(id)!, modules, snapshot.options, null).minutes ?? 0;
  let longest = frozen ?? 0;
  const needsClock = phase.kind === 'intro' || phase.kind === 'loading' || phase.kind === 'routePending';
  for (const entry of plan.slots.slice(slot + (needsClock ? 0 : 1))) {
    if (entry.type === 'break') longest = Math.max(longest, entry.minutes * minute);
    else if (entry.type === 'module') longest = Math.max(longest, minutes(entry.module) * minute);
    else {
      const decision = Object.prototype.hasOwnProperty.call(routes, entry.source) ? routes[entry.source] : undefined;
      const duration = decision ? minutes(entry[decision.branch]) : Math.max(minutes(entry.lower), minutes(entry.upper));
      longest = Math.max(longest, duration * minute);
    }
  }
  return validClock(now + longest);
}

/**
 * Whether every item's highlights and notes in a snapshot are valid v1 within the attempt's limits (ADR 0007). An item's
 * surfaces come from its record in the plan: the manifest names its kind (a choice has the profile's option letters)
 * and, where #373's optional field is present, its passage.
 */
export function validSnapshotAnnotations(exam: OpenVersionedExam, items: PlanState['items']): boolean {
  const { plan, profile } = exam.manifest;
  const planned = new Map(plan.modules.flatMap(module => module.items.map(item => [item.id, item] as const)));
  return validAttemptAnnotations(items, id => {
    const item = planned.get(id);
    return item ? planSurfaces(item as { kind: string; passage?: unknown }, profile.option_count) : null;
  });
}

/**
 * Check a stored or imported snapshot and read it as this build can sit it. Unsupported calculator settings are reset
 * (`calculatorReset`). So are highlights and notes (ADR 0007): if any item's payload is not valid v1, or the attempt
 * breaks its limits, every item's `annotations` is removed and `annotationsReset` is set; answers, marks and strikes
 * are kept. Either reset is saved the next time the attempt is opened.
 */
export function inspectPlanSnapshot(exam: OpenVersionedExam, value: unknown, { importing = false } = {}) {
  if (!validPlanSnapshot(value, exam) || (importing && !hasPlanClockHeadroom(exam, value))) throw new Error('Invalid attempt file');
  const calculatorReset = !!value.state.tools.calculator && !validCalculator(value.state.tools.calculator);
  const annotationsReset = !validSnapshotAnnotations(exam, value.state.items);
  const reset = calculatorReset || annotationsReset ? {
    ...value, state: {
      ...value.state,
      ...(calculatorReset ? { tools: {} } : {}),
      ...(annotationsReset ? { items: withoutAnnotations(value.state.items) } : {}),
    },
  } : value;
  const snapshot = reset.state.decisions ? reset : { ...reset, state: { ...reset.state, decisions: {} } };
  return { snapshot, calculatorReset, annotationsReset };
}
