import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { loadRequirementRecords, readRequirement } from '../e2e/support/requirements';

const fixtures = resolve(import.meta.dirname, '..', 'e2e', 'fixtures');
const temporary: string[] = [];
function directoryWith(files: Record<string, string>): string {
  const directory = mkdtempSync(join(tmpdir(), 'apcy-req-'));
  temporary.push(directory);
  for (const [name, content] of Object.entries(files)) writeFileSync(join(directory, name), content);
  return directory;
}
afterEach(() => { for (const directory of temporary.splice(0)) rmSync(directory, { recursive: true, force: true }); });

describe('requirements reader (synthetic fixtures)', () => {
  it('reads numeric values, tolerances, units and properties with a real YAML parser', () => {
    expect(readRequirement(fixtures, 'FIXTURE-BOX')).toMatchObject({ id: 'FIXTURE-BOX', property: 'width', value: 100, tolerance: 1, unit: 'px' });
    expect(readRequirement(fixtures, 'FIXTURE-HEIGHT')).toMatchObject({ property: 'height', value: 40, tolerance: 0 });
  });

  it('keeps a string value a string (never NaN)', () => {
    const color = readRequirement(fixtures, 'FIXTURE-COLOR');
    expect(color.value).toBe('rgb(10, 20, 30)');
    expect(color.tolerance).toBeUndefined();
  });

  it('does not read the next record\'s value into a record that has none', () => {
    expect(() => readRequirement(fixtures, 'FIXTURE-NO-VALUE')).toThrow(/FIXTURE-NO-VALUE.*no numeric or string "value"/);
    expect(readRequirement(fixtures, 'FIXTURE-NEXT')).toMatchObject({ value: 999, tolerance: 9 });
  });

  it('rejects a numeric value without a tolerance, naming the record', () => {
    const dir = directoryWith({ 'requirements-a.yaml': 'requirements:\n  - id: A-1\n    value: 5\n' });
    expect(() => readRequirement(dir, 'A-1')).toThrow(/A-1.*tolerance/);
  });

  it('rejects an id defined twice, within a file and across files', () => {
    expect(() => loadRequirementRecords(directoryWith({ 'requirements-a.yaml': '- {id: X, value: 1, tolerance: 0}\n- {id: X, value: 2, tolerance: 0}\n' }))).toThrow(/X is defined twice/);
    expect(() => loadRequirementRecords(directoryWith({
      'requirements-a.yaml': '- {id: X, value: 1, tolerance: 0}\n', 'requirements-b.yaml': '- {id: X, value: 2, tolerance: 0}\n' }))).toThrow(/X is defined twice/);
  });

  it('rejects malformed YAML, a non-list top level and an unknown id', () => {
    expect(() => loadRequirementRecords(directoryWith({ 'requirements-a.yaml': 'id: [unterminated\n' }))).toThrow();
    expect(() => loadRequirementRecords(directoryWith({ 'requirements-a.yaml': 'just: a mapping\n' }))).toThrow(/expected a list/);
    expect(() => readRequirement(fixtures, 'NOT-THERE')).toThrow(/NOT-THERE is not defined/);
  });

  it('ignores files that are not requirements-*.yaml and fails on an unreadable directory', () => {
    const dir = directoryWith({ 'notes.yaml': 'not: parsed', 'requirements-ok.yaml': '- {id: OK, value: 1, tolerance: 0}\n' });
    expect(loadRequirementRecords(dir).map(record => record.id)).toEqual(['OK']);
    expect(() => loadRequirementRecords(join(dir, 'missing'))).toThrow(/Cannot read requirements directory/);
  });
});

it('applies decision measurements to the assertion and coverage readers', () => {
  const dir = directoryWith({
    'requirements-base.yaml': '- {id: EX, value: 10, tolerance: 1, property: height}',
    'decisions.md': '## DEC-01\n~~~yaml requirements\n- {id: EX, decision: DEC-01, value: 20, tolerance: 2}\n~~~\n'
  });
  expect(readRequirement(dir, 'EX')).toMatchObject({ value: 20, tolerance: 2, property: 'height' });
  expect(loadRequirementRecords(dir)[0].source).toContain('decisions.md#DEC-01');
  writeFileSync(join(dir, 'decisions.md'), '~~~yaml requirements\n- {id: OTHER, decision: DEC-02, value: 5}\n~~~');
  expect(() => loadRequirementRecords(dir)).toThrow(/unknown requirement OTHER/);
});

it('fills missing values without discarding the original property, unit or tolerance', () => {
  const dir = directoryWith({
    'requirements-base.yaml': '- {id: H, property: height, tolerance: 3, unit: px}\n- {id: C, property: color}',
    'decisions.md': '~~~yaml requirements\n- {id: H, decision: DEC-02, value: 40}\n- {id: C, decision: DEC-03, value: red}\n~~~'
  });
  expect(readRequirement(dir, 'H')).toMatchObject({ property: 'height', value: 40, tolerance: 3, unit: 'px' });
  expect(readRequirement(dir, 'C')).toMatchObject({ property: 'color', value: 'red' });
});
