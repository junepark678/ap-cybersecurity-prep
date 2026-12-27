// @vitest-environment jsdom
// What keeps an answer with its question on the phone (#706), over the real engine and a store that can be slow, full
// or closed by the system: a check goes to the question it was made for, what was entered stays until it is saved, the
// question page comes back as it was after the app was killed, and the time of a question is the time it was on screen.
import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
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
const index = registry['trainer/index'] as TrainerIndex;
const packs = Object.entries(registry).filter(([name]) => name !== 'trainer/index').map(([, pack]) => pack as TrainerPack);
const loader = { index: async () => index, pack: async (skill: string) => packs.find(pack => pack.id === index.packs.find(({ skills }) => skills.includes(skill))!.id)! };
const itemOf = (id: string): TrainerItem => packs.flatMap(pack => pack.items).find(item => item.id === id)!;
/** The right option of a question with choices. */
const rightOf = (id: string): string => { const { answer } = itemOf(id); return answer.kind === 'choice' ? answer.options.find(option => option.correct)!.id : ''; };

const SKILL = 'cy-3-4', OTHER = 'cy-1-1';
type Told = { [Name in keyof Parts]?: Parts[Name] | null };

/** The phone's own storage. It outlives the app, as on the device. */
const device = () => {
  const store = fakePrivateStore(), folder = fakeSyncFolder(() => '');
  folder.setState('off');
  return { store, folder, device: fakeDeviceHost({ name: 'Phone', platform: 'android' }) };
};
type Device = ReturnType<typeof device>;

let now = 0;
/** Long enough for what the engine does in turn to be done. */
const settle = (ms = 15) => new Promise(done => { setTimeout(done, ms); });

/** The app started on `native` with `page` on screen, as the phone starts it. `restored`: the system had closed it there. */
async function phone(native: Device = device(), page: PhonePage = 'onboarding', restored = false) {
  const backend = await openBackend(loader, native, localStorage);
  const parts: Told = {}, signals: Signal[] = [];
  const root = document.body.appendChild(document.createElement('div'));
  let serial = 1;
  mountPhone(root, {
    hello: () => JSON.stringify([...restored ? [{ type: 'restored' }] : [], { type: 'at', page, skill: null, serial }].map(intent => JSON.stringify(intent))),
    snapshot: message => { Object.assign(parts, (JSON.parse(message) as Snapshot).parts); },
    signal: message => { signals.push(JSON.parse(message) as Signal); },
  }, async () => backend);
  const send = (intent: Intent) => { window.phoneEngine!.receive(JSON.stringify(intent)); };
  const at = (to: PhonePage, skill: string | null = null) => { send({ type: 'at', page: to, skill, serial: ++serial }); };
  const log = (type: string) => backend.log.lines().filter(line => line.type === type).map(({ raw }) => JSON.parse(raw) as Record<string, unknown>);
  await vi.waitFor(() => { expect(parts.practice).toBeTruthy(); });
  /** Holds the next write to the store until `release` is called, as slow storage does. */
  const slow = () => {
    let release = () => {};
    const held = new Promise<void>(done => { release = done; }), append = native.store.append.bind(native.store);
    vi.spyOn(native.store, 'append').mockImplementationOnce(async (...written) => { await held; return append(...written); });
    return () => release();
  };
  /** Clicks in the document, as a finger does. */
  const tap = (selector: string) => { root.querySelector<HTMLElement>(selector)!.click(); };
  return { native, backend, parts, signals, root, send, at, log, slow, tap, sets: backend.sets!, up: backend.next!.up.sets };
}
type Phone = Awaited<ReturnType<typeof phone>>;

/** After the first run with two programs: Next up is on, and its first question is on the question page. */
async function begun(placement = false) {
  const app = await phone();
  app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement });
  await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
  app.at('question');
  await settle();
  return app;
}
/** From Practice to the page of `skill`, and to its set on the question page, as the phone sends it: the intent, then where it is. */
async function drillOn(app: Phone, skill: string) {
  app.at('skills');
  app.at('skill', skill);
  await settle();
  app.send({ type: 'drill', skill });
  app.at('question');
  await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill', skills: [skill] } }); });
  await settle();
}
/** A set on one skill is on the question page, over the question of Next up that waits. */
async function drilling() {
  const app = await begun();
  app.at('practice');
  await settle();
  await drillOn(app, SKILL);
  return app;
}
const asked = (view: ReturnType<Phone['sets']['view']>) => view.phase === 'question' || view.phase === 'checked' ? view : null!;

beforeEach(() => {
  localStorage.clear();
  now = Date.UTC(2026, 10, 11, 10);
  vi.spyOn(Date, 'now').mockImplementation(() => now);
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
});
afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); document.body.replaceChildren(); });

describe('an answer goes to the question it was given to', () => {
  it('drops a check on the question that is still on screen while the set of another skill begins', async () => {
    const app = await drilling();
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="a"]')).toBeTruthy(); });
    const old = asked(app.sets.view()), words = app.root.querySelector('.PhoneDoc__stem')!.textContent;
    app.tap('[data-option="a"]');
    await settle();
    app.at('skill', SKILL);
    app.at('skills');
    app.at('skill', OTHER);
    await settle();
    // The end of the old set is written slowly. The phone shows the question page after 250 ms, with what it has.
    const release = app.slow();
    app.send({ type: 'drill', skill: OTHER });
    app.at('question');
    await settle(400);
    expect(app.root.querySelector('.PhoneDoc__stem')!.textContent).toBe(words);
    app.root.querySelector<HTMLElement>('.PhoneChoice__check')?.click();
    app.send({ type: 'pass' });
    await settle();
    release();
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { skills: [OTHER] } }); });
    await settle();
    // Nothing of the old question is written, and nothing to the new one, which has no answer yet.
    expect(app.log('answer')).toEqual([]);
    expect(asked(app.sets.view()).pick.item).not.toBe(old.pick.item);
    expect(app.sets.view()).toMatchObject({ phase: 'question', text: '' });
  });
});

describe('what was entered stays until it is saved', () => {
  it('goes on with a set of a skill\'s page at Start while it holds an entry, and gives way once that has its answer', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    await app.sets.type('a');
    // As the widget, a shortcut and a return after a long time away send it, over whatever is open.
    app.send({ type: 'start' });
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' });
    expect(app.parts.question!.skill.id).toBe(SKILL);
    expect(app.log('set_end')).toEqual([]);
    app.tap('.PhoneChoice__check');
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, given: 'a' }]); });
    // With its answer saved, Start is Next up's again, and the set ends with the first answer there.
    app.send({ type: 'start' });
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' } }); });
    expect(app.log('set_end')).toEqual([]);
  });

  it('keeps the notice of an answer that was not saved, and its Try again, when Start is sent over it', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    await vi.waitFor(() => { expect(app.parts.question?.canPass).toBe(true); });
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'pass' });
    await vi.waitFor(() => { expect(app.parts.question?.unsaved).toBe(true); });
    app.send({ type: 'start' });
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'checked', saved: 'failed', pick: first.pick });
    expect(app.parts.question).toMatchObject({ unsaved: true, skill: { id: SKILL } });
    expect(app.root.querySelector('.PhoneNotice')).toBeTruthy();
    app.native.store.fail('append', null);
    app.tap('.PhoneNotice button');
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, given: null }]); });
    expect(app.parts.question?.unsaved).toBe(false);
  });

  it('goes on with the set that finds the level while it holds an entry, at Start and when something else is chosen', async () => {
    const app = await begun(true);
    const first = asked(app.sets.view());
    expect(first.plan.mode).toBe('placement');
    await app.sets.type('a');
    app.at('practice');
    await settle();
    app.send({ type: 'practise', program: 'cy', skills: [] });
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' });
    expect(app.parts.question!.count).toMatchObject({ n: 1 });
    expect(app.log('set_end')).toEqual([]);
  });
});

describe('after the system has closed the app', () => {
  it('puts a set of a skill\'s page back on the question page with what was entered, and the next choice goes to it', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    await before.sets.type('a');
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="b"]')).toBeTruthy(); });
    app.tap('[data-option="b"]');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, text: 'b' });
    expect(app.log('set_end')).toEqual([]);
  });

  it('puts a set of so many minutes back at its question, and never says that there is nothing to ask', async () => {
    const before = await begun();
    await before.up.check({ kind: 'choice', given: 'a', ok: true });
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    await before.sets.type('a');
    const first = asked(before.sets.view());
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, n: first.n, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(first.pick.skill); });
    expect(app.root.querySelector('.PhoneDoc__note')).toBeNull();
    expect(app.signals.map(({ type }) => type)).not.toContain('leave');
  });

  it('leaves the question page when the set that was on it is over, so that it does not stand empty', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    // Half a day later the set is no longer one to go on with.
    now += 13 * 3_600_000;
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'leave' }); });
    expect(app.log('set_end')).toMatchObject([{ reason: 'left' }]);
  });

  it('comes back to the question of Next up with what was entered, also where a set of a skill\'s page had given way to it', async () => {
    const before = await drilling();
    const drill = asked(before.sets.view());
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await settle();
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.parts.question?.skill.id).toBe(asked(before.up.view()).pick.skill); });
    const first = asked(before.up.view());
    expect(first.plan.mode).toBe('quick');
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: first.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(first.pick.skill); });
    // The set of the skill's page is still open on the phone, and is not what the page shows.
    expect(app.sets.view().phase).toBe('idle');
    expect(app.log('set_end')).toEqual([]);
    expect(app.log('set_start')).toMatchObject([{ set: drill.plan.set }]);
  });

  it('puts the set back under the sheet that was read over its question', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    before.at('sheet', SKILL);
    await settle();
    const app = await phone(before.native, 'sheet', true);
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
  });
});

describe('the question of Next up that waits under a set of a skill\'s page', () => {
  it('is the same one after the system has closed the app under that set', async () => {
    const before = await drilling();
    const waits = asked(before.up.view()), drill = asked(before.sets.view());
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: drill.plan, pick: drill.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    expect(app.up.view()).toMatchObject({ phase: 'question', plan: waits.plan, pick: waits.pick });
  });
});

describe('opened anew at the question, as the app is where Next up is on', () => {
  it('shows the question of Next up, and leaves the set of a skill\'s page open as Start does', async () => {
    const before = await drilling();
    const drill = asked(before.sets.view()), waits = asked(before.up.view());
    expect(waits.pick.item).not.toBe(drill.pick.item);
    const app = await phone(before.native, 'question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waits.pick }); });
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ skill: { id: waits.pick.skill } }); });
    await settle();
    expect(app.log('set_end')).toEqual([]);
    // Its first answer is Next up's own, and ends the set that was left.
    await app.up.check({ kind: 'choice', given: 'a', ok: false });
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ item: waits.pick.item }]); });
    expect(app.log('set_end')).toMatchObject([{ set: drill.plan.set }]);
  });

  it('shows the set of a skill\'s page while it holds what was entered', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    await before.sets.type('a');
    const app = await phone(before.native, 'question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="b"]')).toBeTruthy(); });
    app.tap('[data-option="b"]');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, text: 'b' });
    expect(app.log('set_end')).toEqual([]);
  });
});

describe('the time of a question is the time it was on screen', () => {
  const given = { kind: 'choice', given: 'a', ok: true } as const;
  const times = (app: Phone) => app.log('answer').map(({ skill, ms }) => [skill, ms]);

  it('counts nothing for the question of Next up while a set of a skill\'s page is on the page over it', async () => {
    const app = await begun();
    const waiting = asked(app.up.view());
    now += 3_000;
    app.at('practice');
    await settle();
    now += 5_000;
    await drillOn(app, SKILL);
    now += 90_000;
    await app.sets.check(given);
    now += 4_000;
    app.at('skill', SKILL);
    app.at('skills');
    app.at('practice');
    await settle();
    now += 10_000;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waiting.pick }); });
    await settle();
    now += 2_000;
    await app.up.check(given);
    expect(times(app)).toEqual([[SKILL, 90_000], [waiting.pick.skill, 5_000]]);
  });

  /** Next up's question has been on screen for three seconds, and waits under Practice. */
  async function waitingUp() {
    const app = await begun();
    now += 3_000;
    app.at('practice');
    await settle();
    now += 5_000;
    return { app, waiting: asked(app.up.view()) };
  }
  /** Back to Practice, and on to the question of Next up, which is answered after two seconds more. */
  async function answerUp(app: Phone, waiting: ReturnType<typeof asked>) {
    app.at('practice');
    await settle();
    now += 10_000;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waiting.pick }); });
    await settle();
    now += 2_000;
    await app.up.check(given);
    await settle();
  }

  it('counts nothing for it while the set that finds the level is on the page', async () => {
    const { app, waiting } = await waitingUp();
    app.at('settings');
    // In the other program, so that it does not ask the question that waits.
    app.send({ type: 'placement', program: index.skills.find(({ id }) => id === waiting.pick.skill)!.program === 'cy' ? 'sat-rw' : 'cy' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'placement' } }); });
    await settle();
    now += 40_000;
    await app.sets.check(given);
    now += 6_000;
    app.at('settings');
    // Something else is practised, which ends the search for the level.
    app.send({ type: 'practise', program: null, skills: [] });
    await settle();
    await answerUp(app, waiting);
    expect(times(app).map(([, ms]) => ms)).toEqual([40_000, 5_000]);
  });

  it('counts nothing for it while a focus session is read and answered', async () => {
    const { app, waiting } = await waitingUp();
    app.at('skills');
    app.at('skill', SKILL);
    await settle();
    app.send({ type: 'focus', skill: SKILL, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'reading', plan: { mode: 'focus' } }); });
    await settle();
    now += 120_000;
    await app.sets.next();
    await vi.waitFor(() => { expect(app.sets.view().phase).toBe('question'); });
    now += 30_000;
    await app.sets.check(given);
    expect(app.sets.time().ms).toBe(150_000);
    now += 7_000;
    app.at('skill', SKILL);
    app.at('skills');
    await answerUp(app, waiting);
    expect(times(app)).toEqual([[SKILL, 30_000], [waiting.pick.skill, 5_000]]);
  });

  it('counts nothing for it while a sheet is read from a skill\'s page and its quick checks are answered', async () => {
    const { app, waiting } = await waitingUp();
    app.at('skills');
    app.at('skill', SKILL);
    app.at('sheet', SKILL);
    await vi.waitFor(() => { expect(app.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeTruthy(); });
    now += 20_000;
    app.tap('.PhoneDoc__end .PhoneButton');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill' } }); });
    await settle();
    now += 60_000;
    await app.sets.check(given);
    now += 4_000;
    await app.sets.end();
    await settle();
    await answerUp(app, waiting);
    expect(times(app).map(([, ms]) => ms)).toEqual([60_000, 5_000]);
  });

  it('counts the sheet that is read over a question for that question', async () => {
    const app = await begun();
    const waiting = asked(app.up.view());
    now += 3_000;
    app.at('sheet', waiting.pick.skill);
    await settle();
    now += 20_000;
    app.at('question');
    await settle();
    now += 2_000;
    await app.up.check(given);
    expect(times(app)).toEqual([[waiting.pick.skill, 25_000]]);
  });

  it('counts for a set that gives way on the question page only the time it was shown', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    now += 30_000;
    await app.sets.check(given);
    now += 1_000;
    await app.sets.next();
    now += 9_000;
    // A shortcut or the widget sends Start over the page as it is: the set has nothing entered, and Next up takes the page.
    app.send({ type: 'start' });
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' } }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(asked(app.up.view()).pick.skill); });
    await settle();
    now += 50_000;
    await app.up.check(given);
    await settle();
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left', ms: 40_000 }]);
    expect(times(app).map(([, ms]) => ms)).toEqual([30_000, 50_000]);
  });
});

describe('what Start goes on with', () => {
  const given = { kind: 'choice', given: 'a', ok: false } as const;

  it('goes on with the set that already practises what was chosen, after Next up was changed for minutes', async () => {
    const app = await begun();
    app.at('practice');
    app.at('skills');
    await settle();
    app.send({ type: 'practise', program: null, skills: [SKILL], now: true });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { skills: [SKILL] } }); });
    await app.up.check(given);
    const first = asked(app.up.view());
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 5, open: true }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, n: 2 }); });
    expect(app.log('set_start')).toMatchObject([{ set: first.plan.set, skills: [SKILL] }]);
    expect(app.log('set_end')).toEqual([]);
  });

  it('begins with what was chosen since the open set was left, also after the app was started again', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    await before.sets.check(given);
    const first = asked(before.sets.view());
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice!.open).toBe(true); });
    now += 60_000;
    before.at('skills');
    before.send({ type: 'practise', program: null, skills: [SKILL] });
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice).toMatchObject({ open: false, choice: { skills: 1 } }); });

    const app = await phone(before.native, 'practice');
    expect(app.parts.practice).toMatchObject({ open: false, choice: { skills: 1 }, next: { id: SKILL } });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', skills: [SKILL] } }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });

  it('goes on with a set of a skill\'s page that was left, until something else is chosen after it', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    await drillOn(before, SKILL);
    await before.sets.check(given);
    const first = asked(before.sets.view());
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice!.open).toBe(true); });

    const app = await phone(before.native, 'practice');
    expect(app.parts.practice!.open).toBe(true);
    now += 60_000;
    app.send({ type: 'practise', program: 'sat-rw', skills: [] });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: false, choice: { program: { id: 'sat-rw' } } }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', program: 'sat-rw' } }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });
});

describe('"Try again" after a set did not start', () => {
  it('goes to the question that it begins, from the page the phone went back to', async () => {
    const app = await begun();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice!.length).toBe(5); });
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'fault', kind: 'start' }); });
    expect(app.signals).toContainEqual({ type: 'leave' });
    app.at('practice');
    await settle();
    app.native.store.fail('append', null);
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.sets.view().phase).toBe('question'); });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
  });

  it('goes to the question of a skill\'s set as well, and opens no page over the question page', async () => {
    const app = await begun();
    app.at('practice');
    app.at('skills');
    app.at('skill', SKILL);
    await settle();
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'drill', skill: SKILL });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'fault', kind: 'start' }); });
    app.native.store.fail('append', null);
    // The phone has not left the question page yet when the tap comes.
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill' } }); });
    await settle();
    expect(app.signals.map(({ type }) => type)).not.toContain('open');
    app.at('skill', SKILL);
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'focus', skill: SKILL, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals.filter(({ type }) => type === 'fault')).toHaveLength(2); });
    app.at('skill', SKILL);
    app.native.store.fail('append', null);
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
    expect(app.sets.view()).toMatchObject({ plan: { mode: 'focus' } });
  });
});
