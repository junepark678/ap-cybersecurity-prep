// The log fixtures and the event samples (ADR 0010 section 3.6). The reader below is written from the ADR for this test
// alone, so the expected results are checked before `log.ts` exists. `log.ts` must give the same results.
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { FOLDER_READ_PATH } from '../native/types';
import type { Line, Segment } from './types';

interface Expected {
  why: string;
  segments: Record<string, { lines: number; torn: boolean; bad: number; newer: number }>;
  /** Lines that differ in at least one byte: what a device that reads the whole tree then holds. */
  stored: number;
  merged: string[];
  stamps?: { now: number; t: number }[];
}
const root = fileURLToPath(new URL('./fixtures/log/', import.meta.url));
const TYPES = ['device', 'prefs', 'set_start', 'answer', 'set_end', 'sheet', 'flag', 'evidence', 'reset'];

function readLine(raw: string): Line | 'bad' {
  if (raw.length + 1 > 4096 || /[^\x20-\x7e]/.test(raw)) return 'bad';
  let value;
  try { value = JSON.parse(raw); } catch { return 'bad'; }
  const { v, id, dev, seq, t, type } = value ?? {};
  const counts = [v, seq, t].every(n => Number.isInteger(n) && n >= 1);
  if (!counts || !/^[0-9a-f]{32}$/.test(id) || !/^[0-9a-f]{16}$/.test(dev) || typeof type !== 'string') return 'bad';
  if (v === 1 && TYPES.includes(type) && !validateTrainerEventShape(value)) return 'bad';
  return { v, id, dev, seq, t, type, raw };
}
function readSegment(text: string): Segment {
  const parts = text.split('\n');
  const torn = parts.pop() !== '';
  const read = parts.map(readLine);
  const lines = read.filter(line => line !== 'bad');
  return { lines, torn, bad: read.length - lines.length, newer: lines.filter(line => line.v > 1 || !TYPES.includes(line.type)).length };
}
const order = (a: string | number, b: string | number): number => (a < b ? -1 : a > b ? 1 : 0);

describe('log fixtures', () => {
  const cases = readdirSync(root);
  it('cover the cases the issue names', () => {
    expect(cases).toEqual(expect.arrayContaining([
      'every-type', 'torn-last-line', 'bad-middle-line', 'unknown-type', 'higher-version', 'duplicate-ids', 'clock-400-days-ahead', 'sync-conflict-copy', 'clone-same-mock'
    ]));
  });

  it.each(cases)('%s merges as written down', name => {
    const expected = JSON.parse(readFileSync(`${root}${name}/expected.json`, 'utf8')) as Expected;
    const files = Object.fromEntries((readdirSync(`${root}${name}`, { recursive: true }) as string[])
      .filter(path => path.endsWith('.jsonl')).map(path => [path, readFileSync(`${root}${name}/${path}`, 'latin1')]));
    expect(Object.keys(files).sort()).toEqual(Object.keys(expected.segments).sort());

    const lines: Line[] = [];
    for (const [path, text] of Object.entries(files)) {
      expect(path).toMatch(FOLDER_READ_PATH);
      const segment = readSegment(text);
      expect({ ...segment, lines: segment.lines.length }, path).toEqual(expected.segments[path]);
      lines.push(...segment.lines);
    }
    expect(new Set(lines.map(line => line.raw)).size).toBe(expected.stored);
    const best = [...lines].sort((a, b) => order(a.t, b.t) || order(a.dev, b.dev) || order(a.raw, b.raw));
    const merged = best.filter((line, index) => best.findIndex(other => other.id === line.id) === index)
      .sort((a, b) => order(a.t, b.t) || order(a.id, b.id));
    expect(merged.map(line => line.raw)).toEqual(expected.merged.map(place => {
      const [path, number] = place.split(':');
      return files[path].split('\n')[Number(number) - 1];
    }));

    for (const { now, t } of expected.stamps ?? []) {
      const last = Math.max(0, ...lines.map(line => line.t).filter(seen => seen <= now + 300_000));
      expect(Math.max(now, last + 1)).toBe(t);
    }
  });

  it('hold one record of every type', () => {
    const text = readFileSync(`${root}every-type/v1/a1a1a1a1a1a1a1a1/2026-12.jsonl`, 'latin1');
    expect(new Set(readSegment(text).lines.map(line => line.type))).toEqual(new Set(TYPES));
  });
});

describe('event samples: the generated validator (tests/test_trainer_event_schema.py asks Python the same)', () => {
  const { samples } = JSON.parse(readFileSync(new URL('../../../schemas/trainer-samples/trainer-event.json', import.meta.url), 'utf8')) as
    { samples: { name: string; valid: boolean; event: unknown }[] };
  it.each(samples)('$name: $valid', ({ valid, event }) => {
    expect(validateTrainerEventShape(event)).toBe(valid);
  });
});
