import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';

export type Requirement = {
  id: string;
  property: string;
  /** A number, a string (an exact computed value or, with unit hex-rgb, a colour) or a list of numbers (px-wh is [width, height]). */
  value: number | string | number[];
  /** Present and finite for numeric values; unused for string values. */
  tolerance?: number;
  unit?: string;
  source: string;
};
/** A record that exists in a requirements file, whether or not it carries a measurable expectation. */
export type RequirementRecord = { id: string; source: string; problem?: string; requirement?: Requirement };

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);

function toRecord(raw: unknown, source: string, index: number): RequirementRecord {
  if (!isRecord(raw)) throw new Error(`${source}: record ${index + 1} is not a mapping`);
  const id = raw.id;
  if (typeof id !== 'string' || id.trim() === '') throw new Error(`${source}: record ${index + 1} has no string id`);
  const where = `${source}: ${id}`;
  const { value, tolerance, property, unit } = raw;
  const numbers = Array.isArray(value) && value.length > 0 && value.every(item => typeof item === 'number');
  if (Array.isArray(value) && !numbers) return { id, source, problem: `${where} has a list "value" that is not all numbers` };
  if (typeof value !== 'number' && typeof value !== 'string' && !numbers) return { id, source, problem: `${where} has no numeric or string "value"` };
  if ((typeof value === 'number' || numbers) && ![value].flat().every(item => Number.isFinite(item))) return { id, source, problem: `${where} has a non-finite "value"` };
  if ((typeof value === 'number' || numbers) && (typeof tolerance !== 'number' || !Number.isFinite(tolerance) || tolerance < 0))
    return { id, source, problem: `${where} has a numeric "value" but no finite, non-negative "tolerance"` };
  return {
    id, source,
    requirement: {
      id, source, value: value as Requirement['value'],
      property: typeof property === 'string' && property !== '' ? property : 'width',
      tolerance: typeof tolerance === 'number' ? tolerance : undefined,
      unit: typeof unit === 'string' ? unit : undefined,
    },
  };
}

/**
 * Reads every `requirements-*.yaml` in a directory with a real YAML parser. The top level is either a list or a
 * mapping with a `requirements` list. A repeated id (in one file or across files) is an error. A record without a
 * usable value is kept as a record with a `problem`, so an unrelated broken record does not hide the others, but
 * asking for it by id fails with the reason. A record never borrows a value from its neighbour.
 */
export function loadRequirementRecords(dir: string): RequirementRecord[] {
  let names: string[];
  try { names = readdirSync(dir).filter(name => /^requirements-.*\.yaml$/.test(name)).sort(); }
  catch (error) { throw new Error(`Cannot read requirements directory ${dir}: ${(error as Error).message}`); }
  const records: RequirementRecord[] = [];
  const seen = new Map<string, string>();
  const originals = new Map<string, Record<string, unknown>>();
  for (const name of names) {
    const source = join(dir, name);
    const document: unknown = parse(readFileSync(source, 'utf8'));
    const list = Array.isArray(document) ? document : isRecord(document) && Array.isArray(document.requirements) ? document.requirements : undefined;
    if (!list) throw new Error(`${source}: expected a list of requirements (top level or under "requirements")`);
    list.forEach((raw, index) => {
      const record = toRecord(raw, source, index);
      const first = seen.get(record.id);
      if (first) throw new Error(`Requirement id ${record.id} is defined twice: ${first} and ${source}`);
      seen.set(record.id, source);
      originals.set(record.id, raw);
      records.push(record);
    });
  }
  // A decision can supply a missing measurement or supersede an earlier one.
  const decisions = join(dir, 'decisions.md');
  if (existsSync(decisions)) {
    const markdown = readFileSync(decisions, 'utf8');
    const overridden = new Set<string>();
    const fences = /^~~~yaml requirements[ \t]*\r?\n([\s\S]*?)^~~~[ \t]*\r?$/gm;
    for (const match of markdown.matchAll(fences)) {
      const overrides: unknown = parse(match[1]);
      if (!Array.isArray(overrides)) throw new Error(decisions + ': expected a list of overrides');
      for (const raw of overrides) {
        if (!isRecord(raw) || typeof raw.id !== 'string' || typeof raw.decision !== 'string' ||
            !/^DEC-\d+$/.test(raw.decision)) throw new Error(decisions + ': expected id and DEC-nn decision');
        const index = records.findIndex(record => record.id === raw.id);
        if (index === -1) throw new Error(decisions + ': unknown requirement ' + raw.id);
        if (overridden.has(raw.id)) throw new Error(decisions + ': duplicate override ' + raw.id);
        overridden.add(raw.id);
        const record = toRecord({ ...originals.get(raw.id), ...raw }, decisions + '#' + raw.decision, index);
        if (record.problem) throw new Error(record.problem);
        records[index] = record;
      }
    }
  }
  return records;
}

/** Every id a check may cite: the requirement ids of `requirements-*.yaml` and the DEC ids and R rulings of decisions.md. */
export function citableIds(dir: string): Set<string> {
  const ids = new Set(loadRequirementRecords(dir).map(record => record.id));
  const decisions = join(dir, 'decisions.md');
  if (existsSync(decisions)) {
    const markdown = readFileSync(decisions, 'utf8');
    for (const match of markdown.matchAll(/^\|\s*(DEC-\d+)\s*\|/gm)) ids.add(match[1]);
    for (const match of markdown.matchAll(/\*\*(R\d+)\*\*/g)) ids.add(match[1]);
  }
  return ids;
}

export function readRequirement(dir: string, id: string): Requirement {
  const record = loadRequirementRecords(dir).find(candidate => candidate.id === id);
  if (!record) throw new Error(`Requirement ${id} is not defined in ${dir}/requirements-*.yaml`);
  if (!record.requirement) throw new Error(record.problem);
  return record.requirement;
}
