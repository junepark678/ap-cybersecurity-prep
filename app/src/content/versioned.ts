import { validateVersionedPlanShape } from './generated/validators';
import { EXAM_PROFILES } from './generated/profiles';
import type { VersionedPlan } from './generated/versioned-plan';

export interface VersionedProblem { code: string; path: string }

/** Defensive runtime checks for v2 plans; Python remains authoritative during compilation. */
export function checkVersionedPlan(value: unknown): VersionedProblem[] {
  if (!validateVersionedPlanShape(value)) {
    const error = validateVersionedPlanShape.errors?.[0];
    return [{ code: 'schema.invalid', path: error?.instancePath.replace(/\//g, '.') || '$' }];
  }
  const plan = value as VersionedPlan;
  const problems: VersionedProblem[] = [];
  const profile = EXAM_PROFILES[plan.profile as keyof typeof EXAM_PROFILES];
  if (!profile) return [{ code: 'profile.unknown', path: 'profile' }];
  if (plan.form.startsWith('exam-')) problems.push({ code: 'form.reserved', path: 'form' });
  const itemCount = plan.modules.reduce((count, module) => count + module.items.length, 0);
  if (itemCount > profile.max_form_items) problems.push({ code: 'profile.form-size', path: 'modules' });
  for (const module of plan.modules) for (const [index, item] of module.items.entries()) {
    if (item.kind === 'choice' && item.options?.length !== profile.option_count)
      problems.push({ code: 'profile.option-count', path: `modules.${module.id}.items[${index}].options` });
    if (item.subject && !(profile.subjects as readonly string[]).includes(item.subject))
      problems.push({ code: 'profile.subject', path: `modules.${module.id}.items[${index}].subject` });
  }
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  if (modules.size !== plan.modules.length) problems.push({ code: 'module.duplicate-id', path: 'modules' });
  const uses = new Map<string, number>();
  const itemIds = new Set<string>();
  const routeAlternatives = new Set<string>();
  for (const slot of plan.slots) {
    const ids = slot.type === 'module' ? [slot.module] : slot.type === 'route' ? [slot.lower, slot.upper] : [];
    for (const id of ids) uses.set(id, (uses.get(id) ?? 0) + 1);
    if (slot.type === 'route') { routeAlternatives.add(slot.lower); routeAlternatives.add(slot.upper); }
  }
  for (const module of plan.modules) {
    if (uses.get(module.id) !== 1) problems.push({ code: uses.has(module.id) ? 'module.duplicate' : 'module.orphan', path: `modules.${module.id}` });
    for (const [index, item] of module.items.entries()) {
      const expectedId = new RegExp(`^${plan.form}-${module.id}-q[0-9]{2,3}$`);
      if (!expectedId.test(item.id)) problems.push({ code: 'item.id', path: `modules.${module.id}.items[${index}].id` });
      if (itemIds.has(item.id)) problems.push({ code: 'item.duplicate', path: `modules.${module.id}.items[${index}].id` });
      itemIds.add(item.id);
    }
  }
  for (const [index, slot] of plan.slots.entries()) {
    if (slot.type !== 'route') continue;
    const source = modules.get(slot.source);
    const lower = modules.get(slot.lower);
    const upper = modules.get(slot.upper);
    if (!source || !lower || !upper) { problems.push({ code: 'module.unknown', path: `slots[${index}]` }); continue; }
    const previous = plan.slots[index - 1];
    if (!previous || previous.type !== 'module' || previous.module !== slot.source)
      problems.push({ code: 'route.adjacency', path: `slots[${index}].source` });
    const count = source.items.filter(item => item.kind !== 'typed' && item.kind !== 'paper' && !item.pretest).length;
    if (slot.rule.threshold < 1 || slot.rule.threshold > count) problems.push({ code: 'route.threshold', path: `slots[${index}].rule.threshold` });
    if (source.items.some(item => item.kind === 'typed' || item.kind === 'paper'))
      problems.push({ code: 'route.source-kind', path: `modules.${source.id}.items` });
    if (lower.minutes !== upper.minutes) problems.push({ code: 'route.alternatives', path: `slots[${index}].minutes` });
    if (lower.items.length !== upper.items.length) problems.push({ code: 'route.alternatives', path: `slots[${index}].items` });
    if (JSON.stringify(lower.tools) !== JSON.stringify(upper.tools)) problems.push({ code: 'route.alternatives', path: `slots[${index}].tools` });
  }
  const fixed = plan.slots.filter(slot => slot.type === 'module').map(slot => slot.module);
  for (const module of plan.modules) for (const included of module.includes) {
    const target = fixed.indexOf(included);
    const current = fixed.indexOf(module.id);
    if (!modules.has(included) || routeAlternatives.has(included) || target < 0 || current < 0 || target >= current)
      problems.push({ code: 'module.includes', path: `modules.${module.id}.includes` });
  }
  return problems;
}
