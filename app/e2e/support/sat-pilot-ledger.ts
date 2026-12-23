import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'yaml';
import { findDuplicateKey } from '../../src/content/strict-json.ts';

/** Resolve the five independent SAT candidates from candidate-manifest.mjs output. */
export function integratedSatCandidates(path: string | undefined): Record<string, string> {
  assert(typeof path === 'string' && path.trim() !== '', 'APCY_CANDIDATE_MANIFEST is required in integrated mode');
  const raw = readFileSync(path, 'utf8');
  assert.equal(findDuplicateKey(raw), null, 'candidate manifest contains duplicate JSON keys');
  const manifest: unknown = JSON.parse(raw);
  assert(manifest && typeof manifest === 'object' && Array.isArray((manifest as { plans?: unknown }).plans),
    'candidate manifest must contain a plans array');
  const plans = (manifest as { plans: unknown[] }).plans;
  const sat = plans.filter((entry): entry is { id: string; exam_hash: string } =>
    !!entry && typeof entry === 'object' && typeof (entry as { id?: unknown }).id === 'string' &&
    (entry as { id: string }).id.startsWith('sat/1/'));
  const ids = Array.from({ length: 5 }, (_, index) => `sat/1/sat-${index + 1}`);
  assert.deepEqual(sat.map(entry => entry.id).sort(), ids, 'candidate manifest must contain each SAT form exactly once');
  assert(sat.every(entry => typeof entry.exam_hash === 'string' && /^[a-f0-9]{64}$/.test(entry.exam_hash)), 'invalid SAT candidate exam_hash');
  assert.equal(new Set(sat.map(entry => entry.exam_hash)).size, ids.length, 'SAT candidate hashes must be distinct');
  return Object.fromEntries(sat.map(entry => [entry.id.slice('sat/1/'.length), entry.exam_hash]));
}

// This oracle reads frozen slots and keys directly. It shares no loader or grader with the runner.
type Slot = { id: string; domain: string; pretest: boolean; format: 'choice-4' | 'spr' };
type SourceModule = { id: string; minutes: number; slots: Slot[] };
type SourceItem = { id: string; key: string | string[] };
type Outcome = 'Correct' | 'Incorrect' | 'Unanswered' | 'Unscored';
type Item = {
  id: string;
  domain: string;
  pretest: boolean;
  numeric: boolean;
  entry: string | null;
  outcome: Outcome;
};
type Module = {
  id: string;
  minutes: number;
  correct: number;
  wrong: number;
  blank: number;
  items: Item[];
};
type Route = {
  name: string;
  modules: Module[];
  correct: number;
  domains: Record<string, { correct: number; scored: number }>;
};

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../../');
export function pilotRoutes(form = 'sat-1'): Route[] {
  assert.match(form, /^sat-[1-5]$/);
  const blueprint: { modules: SourceModule[] } = parse(readFileSync(resolve(root, `blueprints/sat/${form}.yaml`), 'utf8'));
  const modulesById = new Map(blueprint.modules.map(module => [module.id, module]));
  const keys = new Map(blueprint.modules.flatMap(module => module.slots.map(slot => {
    const item: SourceItem = parse(readFileSync(resolve(root, `items/sat/${form}/${slot.id}.yaml`), 'utf8'));
    assert.equal(item.id, slot.id);
    assert.equal(Array.isArray(item.key), slot.format === 'spr', slot.id);
    const key = Array.isArray(item.key) ? item.key[0] : item.key;
    assert(key && (slot.format === 'spr' || /^[A-D]$/.test(key)), slot.id);
    return [slot.id, key] as const;
  })));
  assert.equal(keys.size, 147);

  function makeModule(moduleId: string, correctTarget: number, routeOffset: number): Module {
    const definition = modulesById.get(moduleId);
    assert(definition, moduleId);
    let scored = 0;
    const items: Item[] = definition.slots.map(({ id, domain, pretest, format }) => {
      const numeric = format === 'spr';
      const key = keys.get(id)!;
      const item = { id, domain, pretest, numeric };
      if (pretest) return { ...item, entry: key, outcome: 'Unscored' };
      const index = scored++;
      if (index < correctTarget) return { ...item, entry: key, outcome: 'Correct' };
      if ((index + routeOffset) % 7 === 4) return { ...item, entry: null, outcome: 'Unanswered' };
      const wrong = numeric ? (key === '0' ? '1' : '0') : (key === 'A' ? 'B' : 'A');
      return { ...item, entry: wrong, outcome: 'Incorrect' };
    });
    assert.equal(items.length, moduleId.startsWith('r') ? 27 : 22);
    assert.equal(scored, items.length - 2);
    return {
      id: definition.id,
      minutes: definition.minutes,
      correct: items.filter(item => !item.pretest && item.outcome === 'Correct').length,
      wrong: items.filter(item => !item.pretest && item.outcome === 'Incorrect').length,
      blank: items.filter(item => !item.pretest && item.outcome === 'Unanswered').length,
      items,
    };
  }

  const routes: Array<{ name: string; modules: string[]; readingTarget: number; mathTarget: number }> = [
    { name: 'lower-lower', modules: ['r2-lower', 'm2-lower'], readingTarget: 14, mathTarget: 11 },
    { name: 'lower-upper', modules: ['r2-lower', 'm2-upper'], readingTarget: 14, mathTarget: 12 },
    { name: 'upper-lower', modules: ['r2-upper', 'm2-lower'], readingTarget: 15, mathTarget: 11 },
    { name: 'upper-upper', modules: ['r2-upper', 'm2-upper'], readingTarget: 15, mathTarget: 12 },
  ];

  return routes.map((route, routeIndex) => {
    const modules = [
      makeModule('r1', route.readingTarget, routeIndex),
      makeModule(route.modules[0], route.name.startsWith('lower') ? 6 : 9, routeIndex + 1),
      makeModule('m1', route.mathTarget, routeIndex + 2),
      makeModule(route.modules[1], route.name.endsWith('lower') ? 5 : 8, routeIndex + 3),
    ];
    const domains: Route['domains'] = {};
    for (const module of modules) {
      for (const item of module.items) {
        if (item.pretest) continue;
        const tally = domains[item.domain] ??= { correct: 0, scored: 0 };
        tally.scored += 1;
        if (item.outcome === 'Correct') tally.correct += 1;
      }
    }
    assert.equal(Object.keys(domains).length, 8);
    assert.equal(Object.values(domains).reduce((sum, d) => sum + d.scored, 0), 90);
    assert.equal(new Set(modules.flatMap(m => m.items.map(item => item.id))).size, 98);
    return {
      name: route.name,
      modules,
      correct: modules.reduce((sum, module) => sum + module.correct, 0),
      domains,
    };
  });
}
