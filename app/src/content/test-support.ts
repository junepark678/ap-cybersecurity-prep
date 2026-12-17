// Shared helpers for the content tests. Imported by tests only, never by the app.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { ENVELOPE_FORMAT, ExamDataError, type ExamDataSource, type ScriptEnvironment } from './loader';
import type { CatalogueEntry } from './types';

type Json = Record<string, any>;

/** The repository root, found from this file so no test depends on a working directory or a home path. */
export const repoRoot = fileURLToPath(new URL('../../../', import.meta.url));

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
