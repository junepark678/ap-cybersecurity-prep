// @vitest-environment jsdom
// What the widget, the shortcuts and the reminder stand on (#711): the dates in the `practice` part, and that Start from
// outside the window leads to a question that has no answer yet, without losing what was entered.
import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, expect, it, onTestFinished, vi } from 'vitest';
import { outlook } from '../../screens/trainer';
import { NOW } from '../../testing/trainer-learners';
import { syntheticLog } from '../../testing/trainer-log';
import { foldLearner } from '../../trainer/model';
import type { TrainerIndex, TrainerPack } from '../../trainer/types';
import { openBackend, type TrainerBackend } from '../trainer-host';
import type { Intent, Parts, PhonePage, Signal, Snapshot } from './contract';
import { mountPhone } from './host';
import { dueDates } from './outside';
import { practicePart } from './parts';

const compiled = resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled');
const registry: Record<string, unknown> = {};
const load = (file: string) => { runInNewContext(readFileSync(resolve(compiled, file), 'utf8'), { self: { APCY_DATA: registry } }); };
load('index.js');
const index = registry['trainer/index'] as TrainerIndex;
for (const file of readdirSync(resolve(compiled, 'packs'))) if (file.endsWith('.js')) load(`packs/${file}`);
const packs = Object.entries(registry).filter(([name]) => name !== 'trainer/index').map(([, pack]) => pack as TrainerPack);

it('says when each skill becomes due, so that the phone counts as the engine does', () => {
  const lines = syntheticLog(index, { answers: 400, days: 60, seed: 711 }), state = foldLearner(lines, index);
  const learner = { index, state, lines, now: NOW }, dates = dueDates(learner);
  const day = 86_400_000;
  for (const later of [0, day, 7 * day, 90 * day]) expect(dates.filter(t => t <= NOW + later)).toHaveLength(outlook(state, index, NOW + later).due.length);
  const part = practicePart(learner, { next: null, open: false, length: 0, choice: { program: null, skills: [] } });
  expect(part.programs.reduce((sum, { due }) => sum + due, 0)).toBe(dates.filter(t => t <= NOW).length);
});

/** The engine as it runs in the web view, and a phone that keeps what it is told. */
async function phone(length: 0 | 5) {
  const parts: Partial<Parts> = {}, signals: Signal[] = [];
  let backend!: TrainerBackend, serial = 1;
  const send = (intent: Intent) => { window.phoneEngine!.receive(JSON.stringify(intent)); };
  const shell = {
    hello: () => '[]', signal: (message: string) => { signals.push(JSON.parse(message) as Signal); },
    snapshot: (message: string) => { Object.assign(parts, (JSON.parse(message) as Snapshot).parts); },
    gestureExclusion: () => {}, clearGestureExclusion: () => {},
  };
  const unmount = mountPhone(document.body.appendChild(document.createElement('div')), shell, async () => backend = await openBackend({
    index: async () => index, pack: async skill => packs.find(pack => pack.id === index.packs.find(({ skills }) => skills.includes(skill))!.id)!,
  }, null, localStorage));
  onTestFinished(() => act(unmount));
  await vi.waitFor(() => expect(parts.practice).toBeDefined());
  send({ type: 'length', length });
  await vi.waitFor(() => expect(parts.practice!.length).toBe(length));
  const at = (page: PhonePage) => { serial += 1; send({ type: 'at', page, skill: null, serial }); };
  const sets = () => length ? backend.sets! : backend.next!.up.sets;
  const asked = async () => {
    await vi.waitFor(() => expect(sets().view().phase).toBe('question'));
    const view = sets().view();
    return view.phase === 'question' ? view : null!;
  };
  return { parts, signals, send, at, sets, asked, programOf: (skill: string) => index.skills.find(({ id }) => id === skill)!.program };
}

/** Long enough for a set to have begun in the place of another. */
const settle = () => new Promise(done => { setTimeout(done, 100); });

beforeEach(() => {
  localStorage.clear();
  vi.stubGlobal('scrollTo', () => {});
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
  Object.defineProperty(document, 'fonts', { configurable: true, value: { load: async () => [] } });
});
afterEach(() => { vi.unstubAllGlobals(); document.body.replaceChildren(); });

it.each(['before', 'after'])('a shortcut %s the acknowledgement keeps the old answer out of its document', async when => {
  const { parts, send, at, sets, asked, programOf } = await phone(0);
  send({ type: 'start-in', program: 'sat-math' });
  at('question');
  await vi.waitFor(() => expect(parts.document?.serial).toBe(2));
  await sets().check({ kind: 'choice', given: 'a', ok: true });
  await settle();
  const old = document.querySelector('.PhoneDoc__stem');
  const frames: FrameRequestCallback[] = [];
  vi.stubGlobal('requestAnimationFrame', (frame: FrameRequestCallback) => frames.push(frame));
  at('question');
  await settle();
  const paint = () => frames.splice(0).forEach(frame => frame(0));
  expect(frames.length).toBeGreaterThan(0);
  if (when === 'after') {
    paint();
    await settle();
    expect(parts.document?.serial).toBe(3);
  }
  send({ type: 'start-in', program: 'sat-rw' });
  // A frame queued by the old question runs after Start, before the new question can be drawn.
  paint();
  await settle();
  expect(parts.document).toBeNull();
  expect(programOf((await asked()).pick.skill)).toBe('sat-rw');
  expect(document.querySelector('.PhoneDoc__stem')).not.toBe(old);
  paint();
  await vi.waitFor(() => expect(parts.document?.serial).toBe(3));
});

it('prepares the next question without drawing it on the question leaving for Practice', async () => {
  const { parts, send, at, sets, asked } = await phone(0);
  at('question');
  send({ type: 'start' });
  const first = await asked();
  await sets().check({ kind: 'choice', given: 'a', ok: true });
  await vi.waitFor(() => expect(parts.document?.serial).toBe(2));
  await vi.waitFor(() => expect(parts.practice!.today.answers).toBe(1));
  const stem = document.querySelector('.PhoneDoc__stem')!;
  expect(stem).toBeTruthy();
  at('practice');
  // Practice sends Start before requesting the new page.
  send({ type: 'start' });
  await settle();
  expect((await asked()).pick.item).not.toBe(first.pick.item);
  expect(document.querySelector('.PhoneDoc__stem')).toBe(stem);
  expect(parts.document?.serial).toBe(2);
  // A tap on Start before the move finishes does not wait for the old page's timer.
  at('question');
  await vi.waitFor(() => expect(parts.document?.serial).toBe(4), { timeout: 350 });
  expect(document.querySelector('.PhoneDoc__stem')).not.toBe(stem);
});

it.each([0, 5] as const)('starts at the next question once the one on screen has its answer, at length %i', async length => {
  const { parts, signals, send, at, sets, asked } = await phone(length);
  at('question');
  send({ type: 'start' });
  const first = await asked();
  // Left open, it is still the one that Start leads to.
  send({ type: 'start' });
  await settle();
  expect((await asked()).pick.item).toBe(first.pick.item);
  await sets().check({ kind: 'choice', given: 'a', ok: true });
  await vi.waitFor(() => expect(sets().view()).toMatchObject({ phase: 'checked', saved: 'saved' }));
  await vi.waitFor(() => expect(parts.practice!.today.answers).toBe(1));
  const coming = parts.practice!.next!.id;
  send({ type: 'start' });
  const second = await asked();
  expect(second.pick.item).not.toBe(first.pick.item);
  expect(second.pick.skill).toBe(coming);
  expect(signals.filter(({ type }) => type === 'leave' || type === 'fault')).toEqual([]);
});

it.each([0, 5] as const)('starts in the program of a shortcut, and keeps what was entered, at length %i', async length => {
  const { send, at, sets, asked, programOf } = await phone(length);
  at('question');
  send({ type: 'start' });
  const mine = programOf((await asked()).pick.skill), [other, third] = ['cy', 'sat-math', 'sat-rw'].filter(id => id !== mine) as ['cy', 'sat-math'];
  send({ type: 'start-in', program: other });
  await vi.waitFor(async () => expect(programOf((await asked()).pick.skill)).toBe(other));
  const open = await asked();
  await sets().type('a');
  send({ type: 'start-in', program: third });
  await settle();
  expect(await asked()).toMatchObject({ pick: { item: open.pick.item }, text: 'a' });
});

it.each([0, 5] as const)('keeps an answer that could not be saved, whatever is started, at length %i', async length => {
  const { parts, send, at, sets, asked } = await phone(length);
  at('question');
  send({ type: 'start' });
  const { pick: { item } } = await asked();
  const full = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('full'); });
  await sets().check({ kind: 'choice', given: 'a', ok: true });
  for (const intent of [{ type: 'start-in', program: 'cy' }, { type: 'start-in', program: 'bc' }, { type: 'start' }] as const) {
    send(intent);
    await settle();
    expect(sets().view()).toMatchObject({ phase: 'checked', pick: { item }, saved: 'failed' });
  }
  at('skills');
  full.mockRestore();
  send({ type: 'start' });
  await vi.waitFor(() => expect(parts.practice!.today.answers).toBe(1));
});
