import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';

type Scalar = { op: 'evaluate' | 'derivative' | 'integral'; expr: string; at?: string; from?: string; to?: string };
type Graph = ({ op: 'plot'; expr: string }
  | { op: 'root'; expr: string; interval: [string, string] }
  | { op: 'extremum'; expr: string; interval: [string, string] }
  | { op: 'intersect'; exprs: [string, string]; interval: [string, string] }) & { reads: string };
type Step = Scalar | Graph | { op: 'table'; expr: string; reads: string };
type Task = { slot: { calculator?: { class: string } }; calculator_path?: Step[] };
type Item = Task & { id: string; parts?: (Task & { part: string })[] };

export function activePaths(form: string) {
  const dir = join(import.meta.dirname, '../../../items/calculus-bc', form);
  const cases: { id: string; step: Step }[] = [];
  function add(id: string, task: Task) {
    if (task.slot.calculator?.class !== 'active') return;
    if (!task.calculator_path?.length) throw new Error(`Missing active path for ${id}`);
    task.calculator_path.forEach((step, i) => cases.push({ id: `${id}.${i + 1}`, step }));
  }
  for (const file of readdirSync(dir).filter(name => name.endsWith('.yaml')).sort()) {
    const item = parse(readFileSync(join(dir, file), 'utf8')) as Item;
    add(item.id, item);
    for (const part of item.parts ?? []) add(`${item.id}.${part.part}`, part);
  }
  return cases;
}

// BC-3 B01 and BC-5 B03 specify the table settings in their written calculator instructions.
export function limitTable(reads: string) {
  const settings = /Start x(?: to|=)\s*(-?\d+(?:\.\d+)?)\s+and Step(?: to|=)\s*(\d+(?:\.\d+)?)/.exec(reads);
  if (!settings) throw new Error(`Missing table settings: ${reads}`);
  return { start: Number(settings[1]), step: Number(settings[2]) };
}

// Independently normalize by x before measuring the distances in BC-5 B03.
export function tableSamples(form: string, limit: number) {
  if (form === 'bc-5') {
    return [1, 2, 3, 4, 5].map((x, row) => ({
      row, x, value: Math.abs((3 + Math.sin(x) / x) / Math.sqrt(7 + 4 / x ** 2) - 3 / Math.sqrt(7)),
    }));
  }
  return [-0.001, 0.001].map((x, index) => ({ row: index + 1, x, value: limit }));
}

// The vertical bounds for these two graphs are in the written instructions.
export function verticalWindow(id: string, step: Graph): [number, number] {
  const bounds = /vertical window from \\\((-?\d+)\\\) to \\\((-?\d+)\\\)/.exec(step.reads);
  if (bounds) return [Number(bounds[1]), Number(bounds[2])];
  if (id === 'bc-3-mcq-b-q09.1' || id === 'bc-3-mcq-b-q10.1' || step.reads.includes('vertical window')) {
    throw new Error(`Missing or invalid vertical window for ${id}`);
  }
  if (id === 'bc-4-frq-a-q01.a.1') return [0, 4];
  if (id === 'bc-5-frq-a-q01.c.1') return [-12, 6];
  if (id.startsWith('bc-4-mcq-b-q02.')) return [-0.15, 0.15];
  return [-10, 10];
}

export function scalarInput(step: Scalar) {
  switch (step.op) {
    case 'integral': return `integral(${step.expr},${step.from},${step.to})`;
    case 'derivative': return `derivative(${step.expr},${step.at})`;
    case 'evaluate': return step.at ? step.expr.replace(/\bx\b/g, `(${step.at})`) : step.expr;
  }
}

export function tolerance(op: Step['op'], target: number) {
  switch (op) {
    case 'table':
    case 'evaluate': return Math.abs(target) * 1e-12;
    case 'integral': return 1e-9;
    case 'extremum': return 1e-6;
    case 'derivative': return Math.abs(target) * 1e-8;
    default: return 1e-8;
  }
}

// Additional calculations requested in a step's instructions.
export function scalarChecks(id: string, step: Scalar) {
  const main = { input: scalarInput(step), reference: expected[id]! };
  if (id === 'bc-5-frq-a-q01.c.2') {
    return [main, ...[0.7802361022, 14].map(t => ({
      input: scalarInput({ ...step, to: String(t) }),
      reference: 7 * (1 - Math.cos(0.36 * t)) / 0.36 - 1.8 * t - 0.09 * t ** 2,
    }))];
  }
  if (id === 'bc-5-frq-a-q01.d.1') {
    return [main, ...[3, 10].map(t => ({
      input: scalarInput({ op: 'evaluate', expr: step.expr, at: String(t) }),
      reference: 7 * Math.sin(0.36 * t) - 1.8 - 0.18 * t,
    }))];
  }
  if (id === 'bc-5-mcq-b-q13.1') return [main, { input: '0.51^6/6', reference: 0.51 ** 6 / 6 }];
  return [main];
}

// B10 and B12 explicitly carry a ten-place constant into the second input.
const angle = 0.22;
const dr = 9.3162433111;
const r = 3 * Math.exp(2 * angle);

// Constants are computed from closed forms or independent high precision quadrature/root solving.
export const expected: Record<string, number> = {
  'bc-2-mcq-b-q01.1': 2.957885715089195, 'bc-2-mcq-b-q03.1': Math.cos(1), 'bc-2-mcq-b-q03.2': Math.acos(2 / Math.PI),
  'bc-2-mcq-b-q04.1': 1.23370055013617, 'bc-2-mcq-b-q05.1': Math.cos(2) + 0.2, 'bc-2-mcq-b-q05.2': Math.acos(-0.2),
  'bc-2-mcq-b-q06.1': 1.819270893798021, 'bc-2-mcq-b-q08.1': Math.log(102 / 240) / Math.log(0.82),
  'bc-2-mcq-b-q10.1': Math.LN2, 'bc-2-mcq-b-q12.1': Math.PI / 3, 'bc-2-mcq-b-q12.2': 14.196919941068604,
  'bc-2-frq-a-q01.b.1': 144.9937620385657, 'bc-2-frq-a-q01.d.1': 2 + 0.75 * Math.cos(0.75),
  'bc-2-frq-a-q02.a.1': Math.PI / 2, 'bc-2-frq-a-q02.a.2': 2.392699081698724,
  'bc-2-frq-a-q02.b.1': 0.665685424949238, 'bc-2-frq-a-q02.c.1': -0.866025403784439,
  'bc-3-frq-a-q01.a.1': 1.1252, 'bc-3-frq-a-q01.b.1': 1.834133333333333,
  'bc-3-frq-a-q01.d.1': -0.1252, 'bc-3-frq-a-q02.a.1': Math.sqrt(5),
  'bc-3-frq-a-q02.b.1': Math.sqrt(17) + Math.asinh(4) / 4,
  'bc-3-frq-a-q02.d.1': 4 / Math.sqrt(5), 'bc-3-mcq-b-q01.1': Math.sin(0.005) / 0.007,
  'bc-3-mcq-b-q02.1': 45 * (1 - Math.exp(-0.8)) - 10,
  'bc-3-mcq-b-q04.1': 0.576332574414833,
  'bc-3-mcq-b-q05.1': Math.E - 1, 'bc-3-mcq-b-q07.1': Math.PI / 4,
  'bc-3-mcq-b-q07.2': 2 * (Math.SQRT2 - 1), 'bc-3-mcq-b-q08.1': -1.894688,
  'bc-3-mcq-b-q09.1': 27.57276138258758, 'bc-3-mcq-b-q10.1': 0.8647532499,
  'bc-3-mcq-b-q10.2': -0.420708118193714, 'bc-3-mcq-b-q11.1': 1.4592,
  'bc-3-mcq-b-q12.1': 0.5, 'bc-3-mcq-b-q12.2': 1 / Math.LN2 - 1,
  'bc-4-frq-a-q01.a.1': 1.1876658219808787, 'bc-4-frq-a-q01.a.2': 1.799862283061969,
  'bc-4-frq-a-q01.b.1': 13.874207410484045, 'bc-4-frq-a-q01.c.1': 0.7312883751600218,
  'bc-4-frq-a-q02.b.1': 10.497143944165908, 'bc-4-frq-a-q02.c.1': 0.7107946877744653, 'bc-4-frq-a-q02.d.1': 0.9094367536391651 * 2.5,
  'bc-4-mcq-b-q02.1': 0.4784643545215925, 'bc-4-mcq-b-q02.2': 0.4784643545215925,
  'bc-4-mcq-b-q03.1': 5.3072345268521195, 'bc-4-mcq-b-q04.1': Math.sqrt(Math.PI / 2), 'bc-4-mcq-b-q04.2': 0.8991848528874594,
  'bc-4-mcq-b-q05.1': 11.182493960703473, 'bc-4-mcq-b-q05.2': 11.544159384734947,
  'bc-4-mcq-b-q07.1': 65.21757421489272, 'bc-4-mcq-b-q08.1': 2.483804010265885, 'bc-4-mcq-b-q09.1': 399.5833333333333,
  'bc-4-mcq-b-q10.1': 9.316243311068016, 'bc-4-mcq-b-q10.2': (dr * Math.sin(angle) + r * Math.cos(angle)) / (dr * Math.cos(angle) - r * Math.sin(angle)),
  'bc-4-mcq-b-q12.1': 10.741587115077477, 'bc-4-mcq-b-q12.2': 10.7415871151 * 3 / 56,
  'bc-4-mcq-b-q13.1': 3.356693980033321, 'bc-4-mcq-b-q13.2': 1.1942858431775514,
  'bc-5-mcq-b-q01.1': 41 / 24, 'bc-5-mcq-b-q01.2': 41 / 24,
  'bc-5-mcq-b-q02.1': Math.exp(0.5) / 2, 'bc-5-mcq-b-q02.2': 2 * Math.log(Math.E - 1),
  'bc-5-mcq-b-q03.1': 0.060678751889479535, 'bc-5-mcq-b-q04.1': 8 / 11,
  'bc-5-mcq-b-q05.1': Math.exp(0.2), 'bc-5-mcq-b-q08.1': Math.PI / 2 - Math.acos(0.8),
  'bc-5-mcq-b-q08.2': 2 * Math.asin(0.8) + 1 - Math.cos(Math.asin(0.8)),
  'bc-5-mcq-b-q09.1': 2 * Math.PI ** 3 / 3,
  'bc-5-mcq-b-q12.1': 240 * Math.exp(0.54), 'bc-5-mcq-b-q13.1': 0.55 ** 4 / 4,
  'bc-5-frq-a-q01.b.1': 7 * (1 - Math.cos(3.6)) / 0.36 - 18 - 9,
  'bc-5-frq-a-q01.c.1': 7.4352522705,
  'bc-5-frq-a-q01.c.2': 7 * (1 - Math.cos(0.36 * 7.4352522705)) / 0.36 - 1.8 * 7.4352522705 - 0.09 * 7.4352522705 ** 2,
  'bc-5-frq-a-q01.d.1': 2.52 * Math.cos(2.52) - 0.18,
  'bc-5-frq-a-q02.a.1': (-4 * 0.66 * Math.sin(2 * 0.66 ** 2) * Math.sin(0.66) + (2 + Math.cos(2 * 0.66 ** 2)) * Math.cos(0.66)) / (-4 * 0.66 * Math.sin(2 * 0.66 ** 2) * Math.cos(0.66) - (2 + Math.cos(2 * 0.66 ** 2)) * Math.sin(0.66)),
  'bc-5-frq-a-q02.b.1': 3.757732045, 'bc-5-frq-a-q02.c.1': -3.626733374,
};

type Feature = { x: number; y?: number };
type Search = {
  range: [string, string];
  kind: 'intersection' | 'minimum' | 'maximum' | 'root';
  features: Feature[];
};

// The plot operation asks for a crossing in BC-2 and two troughs in BC-4.
export function graphSearches(id: string, step: Graph): Search[] {
  const target = { x: expected[id]! };
  const left = { x: -0.4353654417881856, y: -0.06308097705751019 };
  const right = { ...target, y: -0.0996128402855512 };
  if (step.op === 'plot') {
    if (id === 'bc-4-mcq-b-q02.1') return [{ range: ['-3', '3'], kind: 'minimum', features: [left, right] }];
    if (id === 'bc-2-mcq-b-q10.1') return [{ range: ['-1', '2'], kind: 'root', features: [target] }];
    throw new Error('Missing plot reference for ' + id);
  }
  const range = step.interval;
  if (id === 'bc-5-frq-a-q01.c.1') {
    return [
      { range: ['0', '14'], kind: 'root', features: [{ x: 0.7802361022 }, target] },
      { range, kind: 'root', features: [target] },
      { range: ['0', '1'], kind: 'root', features: [{ x: 0.7802361022 }] },
    ];
  }
  if (id === 'bc-4-mcq-b-q02.2') {
    const heights = [...step.reads.matchAll(/approximately ([−-]?\d+\.\d+)/g)]
      .map(match => Number(match[1]!.replace('−', '-')));
    if (heights.length !== 2 || [right, left].some((point, i) => Number(point.y.toFixed(6)) !== heights[i])) {
      throw new Error('Invalid heights in ' + id);
    }
    return [
      { range, kind: 'minimum', features: [right] },
      { range: [String(-Number(range[1])), String(-Number(range[0]))], kind: 'minimum', features: [left] },
    ];
  }
  if (id === 'bc-4-frq-a-q01.a.1') {
    return [{ range, kind: 'intersection', features: [{ ...target, y: target.x + 1.5 }] }];
  }
  const kind = step.op === 'intersect' ? 'intersection' : step.op === 'root' ? 'root'
    : id === 'bc-3-mcq-b-q09.1' ? 'maximum' : 'minimum';
  return [{ range, kind, features: [target] }];
}
