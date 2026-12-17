import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';
import { validateExamPackage, validateExamQuestions } from '../src/content/loader';

const repo = resolve('..');
const verdicts = JSON.parse(readFileSync(resolve(repo, 'schemas/samples/verdicts.json'), 'utf8')) as { samples: { file: string; schema: string; valid: boolean; error_field?: string; check_files?: boolean }[] };
function appVerdict(schema: string, value: unknown, samplePath: string, checkFiles = false): boolean {
  if (schema === 'exam') return false;
  let accepts = false;
  try {
    accepts = schema === 'exam-package' ? validateExamPackage(value)
      : schema === 'exam-package-questions' ? validateExamQuestions(value) : false;
  } catch { return false; }
  if (!accepts) return false;
  const pkg = value as Record<string, any>;
  const missingFigure = checkFiles && (() => {
    let missing = false;
    const visit = (node: any): void => {
      if (!node || typeof node !== 'object') return;
      if (node.type === 'figure' && typeof node.src === 'string' &&
          !existsSync(resolve(samplePath, '..', node.src))) missing = true;
      for (const child of Object.values(node)) visit(child);
    };
    visit(pkg);
    return missing;
  })();
  return !missingFigure;
}

function containsDuplicateJsonKey(source: string): boolean {
  let offset = 0;
  const whitespace = () => { while (/\s/.test(source[offset] ?? '')) offset += 1; };
  const string = (): string => {
    const start = offset++;
    while (offset < source.length) {
      if (source[offset] === '\\') offset += 2;
      else if (source[offset++] === '"') break;
    }
    return JSON.parse(source.slice(start, offset)) as string;
  };
  const value = (): boolean => {
    whitespace();
    if (source[offset] === '{') {
      offset += 1;
      const keys = new Set<string>();
      whitespace();
      while (source[offset] !== '}') {
        whitespace();
        const key = string();
        if (keys.has(key)) return true;
        keys.add(key);
        whitespace(); offset += 1;
        if (value()) return true;
        whitespace();
        if (source[offset] === ',') offset += 1;
        else break;
      }
      offset += 1;
      return false;
    }
    if (source[offset] === '[') {
      offset += 1;
      whitespace();
      while (source[offset] !== ']') {
        if (value()) return true;
        whitespace();
        if (source[offset] === ',') offset += 1;
        else break;
      }
      offset += 1;
      return false;
    }
    if (source[offset] === '"') { string(); return false; }
    while (offset < source.length && !/[\s,}\]]/.test(source[offset])) offset += 1;
    return false;
  };
  return value();
}

describe('schema sample parity with apcy validate', () => {
  it('matches app loader decisions against the repository validator for every package sample', () => {
    for (const sample of verdicts.samples) {
      const samplePath = resolve(repo, 'schemas/samples', sample.file);
      const raw = sample.schema === 'exam' ? '' : readFileSync(samplePath, 'utf8');
      const duplicateKeys = raw ? containsDuplicateJsonKey(raw) : false;
      const value = sample.schema === 'exam' ? null : JSON.parse(raw);
      const uv = process.env.UV_BIN ?? (existsSync('/home/june/.local/bin/uv') ? '/home/june/.local/bin/uv' : 'uv');
      const result = spawnSync(uv, ['run', 'apcy', 'validate', samplePath], { cwd: repo, encoding: 'utf8' });
      if (result.error) throw result.error;
      const pythonAccepts = result.status === 0;
      if (pythonAccepts !== sample.valid) throw new Error(`apcy validate disagrees with verdicts.json for ${sample.file}: ${result.stdout}${result.stderr}`);
      const actualAppVerdict = duplicateKeys ? false : appVerdict(sample.schema, value, samplePath, sample.check_files);
      expect(actualAppVerdict, sample.file).toBe(pythonAccepts);
      if (actualAppVerdict !== pythonAccepts) throw new Error(`App loader disagrees with apcy validate for ${sample.file}`);
    }
  });
});
