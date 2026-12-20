// Shared helpers for the content tests. Imported by tests only, never by the app.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ENVELOPE_FORMAT, ExamDataError, type ExamDataSource, type ScriptEnvironment } from './loader';
import type { CatalogueEntry } from './types';

type Json = Record<string, any>;

/**
 * The repository root, found from this file so no test depends on a working directory or a home path. Resolved from
 * the path as a string: a jsdom test's `URL` is not the one Node's `fileURLToPath` accepts.
 */
export const repoRoot = `${resolve(dirname(fileURLToPath(import.meta.url)), '../../..')}/`;

export function readRepoJson(relative: string): Json {
  return JSON.parse(readFileSync(`${repoRoot}${relative}`, 'utf8')) as Json;
}

/** The envelope the app build wraps around each payload (scripts/build.mjs `encode`). */
export function envelope(kind: 'questions' | 'answers', id: string, hash: unknown, version: unknown, payload: unknown, format: unknown = ENVELOPE_FORMAT): Json {
  return { format, kind, exam_id: id, exam_hash: hash, schema_version: version, payload };
}

/** The catalogue row the build writes for a package. */
export function entryFor(pack: Json): CatalogueEntry {
  const id = String(pack.exam);
  return {
    id, title: String(pack.title), order: 0, hash: pack.exam_hash,
    question_count: pack.section1?.questions?.length ?? 0,
    questions: `exams/${id}.questions.js`, answers: `exams/${id}.answers.js`
  };
}

/**
 * The data files the build would write for a package: the question part, and the answers when the
 * package has them. Keys are the script paths named by `entryFor`.
 */
export function filesFor(pack: Json): Record<string, Json> {
  const entry = entryFor(pack);
  const { answers, ...questions } = pack;
  const files: Record<string, Json> = { [entry.questions]: envelope('questions', entry.id, pack.exam_hash, pack.schema_version, questions) };
  if (answers !== undefined) files[entry.answers] = envelope('answers', entry.id, pack.exam_hash, pack.schema_version, answers);
  return files;
}

/** An in-memory source: serves `files` by path, and records every request and every forgotten key. */
export function memorySource(files: Record<string, unknown>): { source: ExamDataSource; requested: string[]; forgotten: string[] } {
  const requested: string[] = [];
  const forgotten: string[] = [];
  return {
    requested, forgotten,
    source: {
      async load(path) {
        requested.push(path);
        if (!(path in files)) throw new ExamDataError('script-failed', `no such file ${path}`);
        return files[path];
      },
      forget: (key) => { forgotten.push(key); }
    }
  };
}

/**
 * A page for `loadScript`: injecting a script runs `onInject`, which may register data on the
 * registry and decides whether the script fires `load` (resolve) or `error` (throw).
 */
export function fakeEnvironment(onInject: (path: string, registry: Record<string, unknown>) => void | Promise<void>, registry: Record<string, unknown> = {}): ScriptEnvironment & { injected: string[] } {
  const injected: string[] = [];
  return { registry, injected, inject: async (path) => { injected.push(path); await onInject(path, registry); } };
}

/**
 * A document with just enough to inject scripts. `fire` says what the browser does with each
 * injected script: 'load' or 'error'. The cast is the one place a fake stands in for a Document.
 */
export function fakeDocument(fire: (src: string) => 'load' | 'error'): { doc: Document; appended: { src: string; removed: boolean }[] } {
  const appended: { src: string; removed: boolean }[] = [];
  const doc = {
    createElement: () => {
      const script = { src: '', removed: false, onload: null as null | (() => void), onerror: null as null | (() => void), remove() { script.removed = true; } };
      return script;
    },
    head: {
      append(script: { src: string; removed: boolean; onload: null | (() => void); onerror: null | (() => void) }) {
        appended.push(script);
        queueMicrotask(() => (fire(script.src) === 'load' ? script.onload : script.onerror)?.());
      }
    }
  };
  return { doc: doc as unknown as Document, appended };
}

/**
 * A page whose scripts finish only when a test says so, like a slow network. `files` maps a script
 * path to the envelope it registers (`filesFor`), `keys` a script path to its registration key.
 * `inject` records the request and then waits; `settle(path)` makes the oldest waiting request for
 * that path register its file and fire `load`, `fail(path)` makes it fire `error`.
 */
export function gatedEnvironment(files: Record<string, unknown>, keys: Record<string, string>): ScriptEnvironment & {
  injected: string[]; settle(path: string): void; fail(path: string): void; waiting(path: string): number;
} {
  const registry: Record<string, unknown> = {};
  const injected: string[] = [];
  const waiting = new Map<string, { settle(): void; fail(): void }[]>();
  const next = (path: string) => {
    const queue = waiting.get(path);
    const request = queue?.shift();
    if (!request) throw new Error(`nothing is waiting for ${path}`);
    return request;
  };
  return {
    registry, injected,
    inject: (path) => new Promise<void>((resolve, reject) => {
      injected.push(path);
      const queue = waiting.get(path) ?? [];
      queue.push({
        settle: () => { registry[keys[path]] = files[path]; resolve(); },
        fail: () => reject(new Error(path))
      });
      waiting.set(path, queue);
    }),
    settle: (path) => next(path).settle(),
    fail: (path) => next(path).fail(),
    waiting: (path) => waiting.get(path)?.length ?? 0
  };
}

/** The registration keys the loader uses for an exam's two scripts, by script path. */
export function keysFor(entry: CatalogueEntry): Record<string, string> {
  return { [entry.questions]: `${entry.id}/questions`, [entry.answers]: `${entry.id}/answers` };
}

/** Let every queued promise reaction run, so a test can look at what the loader did meanwhile. */
export const flush = (): Promise<void> => new Promise((resolve) => setTimeout(resolve, 0));
