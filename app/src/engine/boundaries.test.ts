// The engine imports nothing from the view layer and uses no browser API (ESLint, ADR 0001 §12).
import { readdirSync } from 'node:fs';
import { ESLint } from 'eslint';
import { describe, expect, it } from 'vitest';

const eslint = new ESLint({ cwd: new URL('../../', import.meta.url).pathname });
async function rules(code: string, path = 'engine/seed.ts') {
  const [result] = await eslint.lintText(code, { filePath: `src/${path}` });
  expect(result.fatalErrorCount).toBe(0);
  return result.messages.map((message) => message.ruleId);
}

describe('engine boundaries', () => {
  it.each([
    'import { h } from "preact"',
    'import { useState } from "preact/hooks"',
    'import "../screens/home"',
    'import "../components/pill"',
    'import "../render/blocks"',
    'import "../editor"',
    'import "../shell/app"',
    'import "../annotations/anchor"',
    'import { text } from "../text/catalogue"',
    'import "../storage"',
    'import { load } from "../content/loader"',
    'import "prosemirror-state"'
  ])('rejects %s', async (code) => {
    expect(await rules(code)).toContain('local/module-boundaries');
  });

  it.each([
    'document.title', 'window.addEventListener("x", f)', 'localStorage.getItem("k")', 'setTimeout(f, 1)',
    'Date.now()', 'new Date()', 'crypto.getRandomValues(a)', 'globalThis.fetch'
  ])('rejects the browser or clock access %s', async (code) => {
    expect(await rules(code)).toContain('no-restricted-globals');
  });

  it('rejects Math.random', async () => {
    expect(await rules('Math.random()')).toContain('no-restricted-properties');
  });

  it('allows contracts and the content types', async () => {
    expect(await rules('import type { Snapshot } from "../contracts/attempt"; import type { ExamQuestions } from "../content/types";')).toEqual([]);
  });

  it('passes on every engine and contracts source file as committed', async () => {
    const files = ['engine', 'contracts'].flatMap((dir) => readdirSync(new URL(`../${dir}/`, import.meta.url))
      .filter((name) => name.endsWith('.ts')).map((name) => `src/${dir}/${name}`));
    const results = await eslint.lintFiles(files);
    expect(results.flatMap((r) => r.messages.map((m) => `${r.filePath}: ${m.ruleId}`))).toEqual([]);
    expect(files.length).toBeGreaterThan(8);
  });
});
