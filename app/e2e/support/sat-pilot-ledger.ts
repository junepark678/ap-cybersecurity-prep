import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'yaml';

type Key = string | number | Array<string | number>;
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
const blueprint = parse(readFileSync(resolve(root, 'blueprints/sat/sat-1.yaml'), 'utf8'));
const modulesById = new Map(blueprint.modules.map((module: any) => [module.id, module]));
const itemCache = new Map<string, any>();

function itemData(id: string): any {
  let data = itemCache.get(id);
  if (!data) {
    data = parse(readFileSync(resolve(root, `items/sat/sat-1/${id}.yaml`), 'utf8'));
    itemCache.set(id, data);
  }
  return data;
}

function equalAnswer(entry: string, key: Key): boolean {
  const keys = Array.isArray(key) ? key : [key];
  return keys.some((candidate) => String(candidate).trim().toLowerCase() === entry.trim().toLowerCase());
}

function wrongAnswer(data: any): string {
  if (data.slot.format === 'spr') {
    const key = Array.isArray(data.key) ? data.key[0] : data.key;
    return String(key) === '0' ? '1' : '0';
  }
  const key = String(data.key);
  return ['A', 'B', 'C', 'D'].find((choice) => choice !== key) ?? 'A';
}

function makeModule(moduleId: string, correctTarget: number, routeOffset: number): Module {
  const definition = modulesById.get(moduleId) as any;
  const items: Item[] = definition.slots.map((slot: any, index: number) => {
    const data = itemData(slot.id);
    const pretest = Boolean(slot.pretest);
    const numeric = slot.format === 'spr';
    const scoredIndex = definition.slots.slice(0, index).filter((prior: any) => !prior.pretest).length;
    let entry: string | null;
    let outcome: Outcome;
    if (pretest) {
      entry = Array.isArray(data.key) ? String(data.key[0]) : String(data.key);
      outcome = 'Unscored';
    } else if (scoredIndex < correctTarget) {
      const key = data.key as Key;
      entry = numeric && Array.isArray(key) ? String(key[0]) : String(Array.isArray(key) ? key[0] : key);
      outcome = 'Correct';
    } else if ((scoredIndex + routeOffset) % 7 === 4) {
      entry = null;
      outcome = 'Unanswered';
    } else {
      entry = wrongAnswer(data);
      outcome = 'Incorrect';
    }
    return { id: slot.id, domain: slot.domain, pretest, numeric, entry, outcome };
  });
  return {
    id: definition.id,
    minutes: definition.minutes,
    correct: items.filter((item) => !item.pretest && item.outcome === 'Correct').length,
    wrong: items.filter((item) => !item.pretest && item.outcome === 'Incorrect').length,
    blank: items.filter((item) => !item.pretest && item.outcome === 'Unanswered').length,
    items,
  };
}

export function pilotRoutes(): Route[] {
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
    return {
      name: route.name,
      modules,
      correct: modules.reduce((sum, module) => sum + module.correct, 0),
      domains,
    };
  });
}
