// The engine imports nothing from the view layer and uses no browser API (ESLint, ADR 0001 §12).
import { fileURLToPath } from 'node:url';
import { ESLint } from 'eslint';
import { describe, expect, it } from 'vitest';

const eslint = new ESLint({ cwd: fileURLToPath(new URL('../../', import.meta.url)) });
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
    expect(await rules('import type { Snapshot } from "../contracts/session"; import type { ExamQuestions } from "../content/types";')).toEqual([]);
  });

  it('also enforces the global restrictions in contracts and TSX', async () => {
    for (const file of ['contracts/session.ts', 'engine/model.tsx']) {
      expect(await rules('performance.now()', file)).toContain('no-restricted-globals');
    }
  });
});
