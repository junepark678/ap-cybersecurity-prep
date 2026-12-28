// The phone app as its tests drive it (#706): the real engine over the compiled fixture bank, a store that outlives the
// app, and the messages the phone sends. A test file that uses it runs in jsdom.
import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { render } from 'preact';
import { afterEach, beforeEach, expect, vi } from 'vitest';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../../trainer/fakes';
import type { TrainerIndex, TrainerItem, TrainerPack } from '../../trainer/types';
import { openBackend } from '../trainer-host';
import type { Intent, Parts, PhonePage, Signal, Snapshot } from './contract';
import { mountPhone } from './host';

const compiled = resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled');
const registry: Record<string, unknown> = {};
const load = (file: string) => { runInNewContext(readFileSync(resolve(compiled, file), 'utf8'), { self: { APCY_DATA: registry } }); };
load('index.js');
for (const file of readdirSync(resolve(compiled, 'packs'))) if (file.endsWith('.js')) load(`packs/${file}`);
export const index = registry['trainer/index'] as TrainerIndex;
export const packs = Object.entries(registry).filter(([name]) => name !== 'trainer/index').map(([, pack]) => pack as TrainerPack);
const loader = { index: async () => index, pack: async (skill: string) => packs.find(pack => pack.id === index.packs.find(({ skills }) => skills.includes(skill))!.id)! };
export const itemOf = (id: string): TrainerItem => packs.flatMap(pack => pack.items).find(item => item.id === id)!;
/** The right option of a question with choices. */
export const rightOf = (id: string): string => { const { answer } = itemOf(id); return answer.kind === 'choice' ? answer.options.find(option => option.correct)!.id : ''; };

export const SKILL = 'cy-3-4', OTHER = 'cy-1-1';
type Told = { [Name in keyof Parts]?: Parts[Name] | null };

/** The phone's own storage. It outlives the app, as on the device. */
export const device = () => {
  const store = fakePrivateStore(), folder = fakeSyncFolder(() => '');
  folder.setState('off');
  return { store, folder, device: fakeDeviceHost({ name: 'Phone', platform: 'android' }) };
};
export type Device = ReturnType<typeof device>;

/** The time that the app reads. A test moves it on. */
export const time = { now: 0 };
/** How far the clock that tells a slip from a tap is ahead of the real one. */
let later = 0;
/** Whether the app is out of sight. */
let out = false;
/** Ends each app that a test has started and not closed: none of them hears what happens to the app of the next test. */
const running = new Set<() => void>();
/** Long enough for what the engine does in turn to be done. */
export const settle = (ms = 15) => new Promise(done => { setTimeout(done, ms); });

/**
 * The app started on `native` with `page` on screen, as the phone starts it. `restored`: the system had closed it there.
 * `place`: the skill of the page or sheet it starts on, and whether the question page lies under that.
 */
export async function phone(native: Device = device(), page: PhonePage = 'onboarding', restored = false, place: { skill: string; over: boolean } | null = null) {
  // What the app has of the phone's storage ends with the app: nothing it still had in hand is written after that.
  let closed = false;
  const store = new Proxy(native.store, {
    get: (files, name: keyof Device['store']) => typeof files[name] !== 'function' ? files[name]
      : (...sent: unknown[]) => closed ? new Promise(() => {}) : (files[name] as (...sent: unknown[]) => unknown)(...sent),
  });
  const backend = await openBackend(loader, { ...native, store }, localStorage);
  const parts: Told = {}, signals: Signal[] = [];
  const root = document.body.appendChild(document.createElement('div'));
  let serial = 1, under = !!place?.over;
  const listens = vi.spyOn(document, 'addEventListener');
  const snapshots = new Set<() => void>();
  mountPhone(root, {
    // As `Bridge.kt` says it: where the phone stands, and then what waited.
    hello: () => JSON.stringify([{ type: 'at', page, skill: place?.skill ?? null, serial, over: under }, ...restored ? [{ type: 'restored' }] : []].map(intent => JSON.stringify(intent))),
    snapshot: message => { Object.assign(parts, (JSON.parse(message) as Snapshot).parts); for (const see of snapshots) see(); },
    signal: message => { signals.push(JSON.parse(message) as Signal); },
    gestureExclusion: () => {}, clearGestureExclusion: () => {},
  }, async () => backend);
  const listeners = listens.mock.calls.filter(([type]) => type === 'visibilitychange').map(([, listener]) => listener);
  listens.mockRestore();
  const send = (intent: Intent) => { window.phoneEngine!.receive(JSON.stringify(intent)); };
  let last = page;
  /**
   * Where the phone is now. Returns the serial that the document of that page answers with. A sheet lies over the
   * question page when it was opened from there, as the phone's stack has it.
   */
  const at = (to: PhonePage, skill: string | null = null): number => {
    under = to === 'sheet' && (last === 'question' || (last === 'sheet' && under));
    last = to;
    send({ type: 'at', page: to, skill, serial: ++serial, over: under });
    return serial;
  };
  const log = (type: string) => backend.log.lines().filter(line => line.type === type).map(({ raw }) => JSON.parse(raw) as Record<string, unknown>);
  await vi.waitFor(() => { expect(parts.practice).toBeTruthy(); }, { timeout: 4000 });
  /** Holds the next write to the store until `release` is called, as slow storage does. */
  const slow = () => {
    let release = () => {};
    const held = new Promise<void>(done => { release = done; }), append = native.store.append.bind(native.store);
    vi.spyOn(native.store, 'append').mockImplementationOnce(async (...written) => { await held; return append(...written); });
    return () => release();
  };
  /** Clicks in the document, as a finger does, and not so soon after the page changed that it counts as a slip. */
  const tap = (selector: string) => {
    later += 1_000;
    root.querySelector<HTMLElement>(selector)!.click();
  };
  /** The app goes out of sight, or is seen again. */
  const hide = (is: boolean) => {
    out = is;
    document.dispatchEvent(new Event('visibilitychange'));
  };
  /** The system ends the app: nothing of it listens or draws any more. Its storage stays. */
  const close = () => {
    closed = true;
    running.delete(close);
    for (const listener of listeners) document.removeEventListener('visibilitychange', listener);
    render(null, root);
    root.remove();
  };
  running.add(close);
  return { native, backend, parts, signals, snapshots, root, send, at, log, slow, tap, hide, close, sets: backend.sets!, up: backend.next!.up.sets };
}
export type Phone = Awaited<ReturnType<typeof phone>>;

/** After the first run with two programs: Next up is on, and its first question is on the question page. */
export async function begun(placement = false) {
  const app = await phone();
  app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement });
  await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
  app.at('question');
  await settle();
  return app;
}
/** From Practice to the page of `skill`, and to its set on the question page, as the phone sends it: the intent, then where it is. */
export async function drillOn(app: Phone, skill: string) {
  app.at('skills');
  app.at('skill', skill);
  await settle();
  app.send({ type: 'drill', skill });
  app.at('question');
  await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill', skills: [skill] } }); });
  await settle();
}
/** A set on one skill is on the question page, over the question of Next up that waits. */
export async function drilling() {
  const app = await begun();
  app.at('practice');
  await settle();
  await drillOn(app, SKILL);
  return app;
}
export const asked = (view: ReturnType<Phone['sets']['view']>) => view.phase === 'question' || view.phase === 'checked' ? view : null!;

/** Before and after each test of the file that calls it: a phone of its own, the same in every run. */
export function eachTest() {
  beforeEach(setUp);
  afterEach(() => { for (const close of [...running]) close(); vi.restoreAllMocks(); vi.unstubAllGlobals(); document.body.replaceChildren(); });
}

function setUp() {
  localStorage.clear();
  time.now = Date.UTC(2026, 10, 11, 10);
  vi.spyOn(Date, 'now').mockImplementation(() => time.now);
  const real = performance.now.bind(performance);
  later = 0;
  vi.spyOn(performance, 'now').mockImplementation(() => real() + later);
  out = false;
  vi.spyOn(document, 'hidden', 'get').mockImplementation(() => out);
  // The ids of sets decide between questions that are equally good to ask: the same ones in every run.
  let seed = 706;
  vi.spyOn(crypto, 'getRandomValues').mockImplementation(bytes => {
    const filled = bytes as Uint8Array;
    for (let at = 0; at < filled.length; at += 1) filled[at] = (seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648) >> 16 & 255;
    return bytes;
  });
  // The figures of a question are waited for before it is shown.
  vi.stubGlobal('Image', class { onload?: () => void; set src(_: string) { queueMicrotask(() => this.onload?.()); } });
  // A sheet looks for where its end comes into view.
  vi.stubGlobal('IntersectionObserver', class { observe() {} disconnect() {} });
  vi.stubGlobal('scrollTo', () => {});
  vi.stubGlobal('scrollBy', () => {});
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
  Object.defineProperty(document, 'fonts', { configurable: true, value: { load: async () => [] } });
}
