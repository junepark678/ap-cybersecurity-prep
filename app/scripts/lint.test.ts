import { ESLint } from 'eslint';
import { expect, it } from 'vitest';

// Use the actual flat config and virtual source paths, including folders that
// later app issues will populate. A parser error must never count as a rejection.
const eslint = new ESLint();
async function failures(code: string, path = 'seed.tsx') {
  const [result] = await eslint.lintText(code, { filePath: 'src/' + path });
  expect(result.fatalErrorCount).toBe(0);
  return result.messages.map(message => message.ruleId);
}

it.each([
  'window.__TAURI__',
  'globalThis.__TAURI_INTERNALS__',
  '__TAURI_EVENT_PLUGIN_INTERNALS__',
  'window["__TAURI_INTERNALS__"]',
  'const { __TAURI_OTHER__: api } = window',
  'self[`__TAURI__`]',
  'import("@tauri-apps/api/core")',
  'require("@tauri-apps/api/core")'
])('rejects native access through %s', async code => {
  expect(await failures(code)).toContain('no-restricted-syntax');
});

it.each([
  'import { invoke } from "@tauri-apps/api/core"',
  'import "@tauri-apps/plugin-shell"',
  'export * from "@tauri-apps/api/core"'
])('rejects native module access through %s', async code => {
  expect(await failures(code, 'nested/seed.js')).toContain('no-restricted-imports');
});

it.each([
  'import { listen } from "@tauri-apps/api/event"',
  'import { invoke } from "@tauri-apps/api"',
  'import "@tauri-apps/api/core/deep"',
  'import "@tauri-apps/plugin-fs"'
])('allows the bridge only the core module, not %s', async code => {
  expect(await failures(code, 'native/index.ts')).toContain('no-restricted-imports');
});

it.each(['trainer', 'sync', 'shell', 'screens/trainer'])('keeps the core module out of %s', async module => {
  expect(await failures('import { invoke } from "@tauri-apps/api/core"', `${module}/seed.ts`)).toContain('no-restricted-imports');
});

it.each([
  '<p>Seeded words</p>',
  '<p>{ok ? ["Start", <br/>] : null}</p>',
  '<p>{[,...["Start"]]}</p>',
  '<p>{ready ? "Start" : text.wait}</p>',
  '<p>{ready ? text.start : `Wait ${count}`}</p>',
  '<p aria-label={busy && (ready ? text.start : "Wait")} />',
  '<p>{value ?? "Fallback"}</p>',
  '<p>{"Count " + count}</p>'
])('rejects visible literal text in %s', async code => {
  expect(await failures(code)).toContain('local/no-literal-jsx-text');
});

it('allows catalogue calls, control expressions, structural attributes, numbers and symbols', async () => {
  expect(await failures(`<p class={busy ? 'busy' : 'idle'} role="status">
    {phase === 'done' ? t('heading') : text.wait} 123 {ready && '✓'}
  </p>`)).toEqual([]);
});

it.each([
  'element.setHTMLUnsafe(value)',
  'element.innerHTML = value',
  'element["outerHTML"] = value',
  'element.insertAdjacentHTML("beforeend", value)',
  '<p dangerouslySetInnerHTML={{ __html: value }} />',
  'const props = { dangerouslySetInnerHTML: html }',
  'document.write(value)',
  'window.document["writeln"](value)'
])('rejects the HTML sink in %s', async code => {
  expect(await failures(code)).toContain('local/no-html-sinks');
});

it.each([
  ['contracts/seed.ts', 'import type { State } from "../engine"'],
  ['engine/seed.ts', 'type State = import("../storage").State'],
  ['shell/seed.ts', 'type Invoke = import("@tauri-apps/api/core").Invoke'],
  ['engine/seed.ts', 'import { render } from "preact"'],
  ['engine/seed.ts', 'import { load } from "../content/loader"'],
  ['engine/seed.test.ts', 'import "../screens/home"'],
  ['engine/seed.ts', 'import { Exam } from "../content/types"'],
  ['content/seed.ts', 'export * from "../engine"'],
  ['storage/seed.ts', 'import { createEngine } from "../engine"'],
  ['render/seed.ts', 'import "../screens/home"'],
  ['annotations/seed.ts', 'import "preact/hooks"'],
  ['annotations/seed.ts', 'import "../render/internal"'],
  ['editor/seed.ts', 'import "../shell"'],
  ['components/nested/seed.ts', 'import "../../text/../engine"'],
  ['components/seed.ts', 'import "prosemirror-state"'],
  ['screens/home/seed.tsx', 'import "../exam"'],
  ['screens/home/seed.tsx', 'import "../../shell/dispatcher"'],
  ['shell/seed.ts', 'import "../screens/home/internal"'],
  ['shell/seed.ts', 'import "../testing/fixtures"'],
  ['text/seed.ts', 'import "../content/types"'],
  ['calculator/seed.ts', 'import "preact/hooks"'],
  ['calculator/seed.ts', 'import "../components"'],
  ['calculator/seed.ts', 'import "./ui"'],
  ['calculator/ui/seed.tsx', 'import "../../engine"'],
  ['calculator/ui/seed.tsx', 'import "../../screens/frame"'],
  ['screens/frame/seed.tsx', 'import "../../calculator/ui"'],
  ...['trainer', 'sync', 'native'].flatMap(module => [
    'import { h } from "preact"', 'import { useState } from "preact/hooks"', 'import type { VNode } from "preact"',
    'import { createEngine } from "../engine"', 'import type { EngineState } from "../engine/types"', 'import "../storage"', 'import "../shell"'
  ].map(code => [`${module}/seed.ts`, code])),
  ['trainer/seed.ts', 'import { call } from "../native"'],
  ['trainer/seed.ts', 'import { EXAM_PROFILES } from "../content/generated/profiles"'],
  ['trainer/seed.ts', 'import type { ExamQuestions } from "../content/types"'],
  ['trainer/seed.ts', 'import "../sync"'],
  ['native/seed.ts', 'import type { Line } from "../trainer/types"'],
  ['native/seed.ts', 'type Emit = import("@tauri-apps/api/event").Event'],
  ['engine/seed.ts', 'import type { Line } from "../trainer/types"'],
  ['storage/seed.ts', 'import "../trainer/log"'],
  ['screens/home/seed.tsx', 'import "../../trainer/model"'],
  ['screens/trainer/seed.tsx', 'import "../../engine"'],
  ['screens/trainer/seed.tsx', 'import "../../sync"']
])('rejects forbidden dependency in %s via %s', async (path, code) => {
  expect(await failures(code, path)).toContain('local/module-boundaries');
});

it.each([
  ['engine/seed.ts', 'import type { Exam } from "../content/types"'],
  ['annotations/seed.ts', 'import type { Anchor } from "../render/dom-contract"'],
  ['storage/seed.ts', 'import { type State } from "../engine"'],
  ['editor/seed.ts', 'import "prosemirror-state"'],
  ['shell/seed.ts', 'import "../screens/home"'],
  ['screens/home/seed.tsx', 'import "./details"; import "../../shell/hooks"'],
  ['components/seed.test.ts', 'import "../testing/fixtures"'],
  ['calculator/ui/seed.tsx', 'import "preact/hooks"; import "../session"; import "../../components"; import "../../text/calculator"'],
  ['shell/seed.tsx', 'import "../calculator/ui"'],
  ['trainer/seed.ts', 'import type { TrainerEvent } from "../content/generated/trainer-event"; import { NATIVE_ERRORS } from "../native/types"; import { validateTrainerEventShape } from "../content/generated/validators"'],
  ['sync/seed.ts', 'import { parseSegment } from "../trainer/log"; import type { SyncFolder } from "../native"'],
  ['native/index.ts', 'import { invoke } from "@tauri-apps/api/core"; type Invoke = import("@tauri-apps/api/core").InvokeArgs'],
  ['screens/trainer/seed.tsx', 'import "preact/hooks"; import "../../trainer/types"; import "../../components"'],
  ['main-trainer.tsx', 'import "./shell"; import "./sync"; import "./native"']
])('permits declared dependency in %s via %s', async (path, code) => {
  expect(await failures(code, path)).toEqual([]);
});
