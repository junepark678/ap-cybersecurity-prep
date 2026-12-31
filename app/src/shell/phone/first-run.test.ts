// @vitest-environment jsdom
// The first run and finding the level over the real engine (#707): what the phone asks, and what it is told.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, describe, expect, it, onTestFinished, vi } from 'vitest';
import type { TrainerPackLoader } from '../../content/trainer-packs';
import { lineWriter } from '../../testing/trainer-log';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../../trainer/fakes';
import { latestPrefs } from '../../trainer/prefs';
import type { TrainerIndex } from '../../trainer/types';
import { openBackend, type TrainerBackend } from '../trainer-host';
import type { Intent, Parts, PhoneShell, Signal, Snapshot } from './contract';
import { mountPhone } from './host';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const loader: TrainerPackLoader = { index: async () => index, pack: () => Promise.reject(new Error('unused')) };
const DESK = '00000000000000c1';

type Told = { [Name in keyof Parts]?: Parts[Name] | null };
interface Phone { parts: Told; signals: Signal[]; send(intent: Intent): void; backend: TrainerBackend; at(page: 'onboarding' | 'practice' | 'question' | 'level' | 'settings'): void }

const device = () => {
  const store = fakePrivateStore(), folder = fakeSyncFolder(() => '');
  folder.setState('off');
  return { store, folder, device: fakeDeviceHost({ name: 'Phone', platform: 'android' }) };
};
/** The app started on `native`, as the phone starts it. */
async function start(native = device()): Promise<Phone> {
  const parts: Told = {}, signals: Signal[] = [];
  const shell: PhoneShell = {
    hello: () => '[]', snapshot: message => { Object.assign(parts, (JSON.parse(message) as Snapshot).parts); }, signal: message => { signals.push(JSON.parse(message) as Signal); },
    gestureExclusion: () => {}, clearGestureExclusion: () => {},
  };
  const backend = await openBackend(loader, native, localStorage);
  const unmount = mountPhone(document.createElement('div'), shell, async () => backend);
  onTestFinished(() => act(unmount));
  let serial = 0;
  const send = (intent: Intent) => { window.phoneEngine!.receive(JSON.stringify(intent)); };
  const phone: Phone = { parts, signals, send, backend, at: page => { send({ type: 'at', page, skill: null, serial: ++serial }); } };
  await vi.waitFor(() => { expect(parts.practice).toBeTruthy(); });
  return phone;
}
const begin = (placement: boolean, ...programs: ('cy' | 'bc' | 'sat-rw' | 'sat-math')[]): Intent => ({ type: 'begin', programs, exams: [{ program: programs[0], date: '2027-03-13' }], placement });
const told = (phone: Phone, type: Signal['type']) => vi.waitFor(() => { expect(phone.signals.map(signal => signal.type)).toContain(type); });
const events = ({ backend }: Phone, type: string) => backend.log.lines().filter(line => line.type === type).map(({ raw }) => JSON.parse(raw) as Record<string, unknown>);

beforeEach(() => {
  localStorage.clear();
  window.scrollTo = () => {};
  Object.assign(document, { fonts: { load: async () => [] } });
});
afterEach(() => { vi.restoreAllMocks(); });

describe('the first run', () => {
  it('asks for programs and says how many questions each has', async () => {
    const { parts } = await start();
    expect(parts.onboarding!.programs.map(({ id }) => id)).toEqual(['sat-rw', 'sat-math', 'bc', 'cy']);
    expect(parts.onboarding!.join).toMatchObject({ state: 'off' });
  });

  it('keeps the choice and leads to the first question, and is not there again', async () => {
    const native = device(), phone = await start(native);
    phone.at('onboarding');
    phone.send(begin(false, 'sat-rw', 'cy'));
    await told(phone, 'begun');
    await vi.waitFor(() => { expect(phone.parts.onboarding).toBeNull(); });
    expect(latestPrefs(phone.backend.log.lines()).programs).toEqual({
      cy: { on: true, exam: null }, bc: { on: false, exam: null }, 'sat-rw': { on: true, exam: '2027-03-13' }, 'sat-math': { on: false, exam: null },
    });
    expect(phone.parts.question!.count).toBeNull();
    // Closed before anything was answered: the question waits, and the first run is over.
    const again = await start(native);
    expect(again.parts.onboarding ?? null).toBeNull();
    expect(again.parts.practice!.next).not.toBeNull();
  });

  it('does not come again when a length in minutes is chosen before the first answer, nor after the app was closed then', async () => {
    const native = device(), phone = await start(native);
    phone.at('onboarding');
    phone.send(begin(false, 'sat-rw', 'cy'));
    await told(phone, 'begun');
    // Back from the first question, and "5 min" on Practice: Next up, whose question waited, is off.
    phone.at('practice');
    phone.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(phone.parts.practice).toMatchObject({ length: 5 }); });
    expect(phone.parts.onboarding ?? null).toBeNull();
    expect(phone.parts.practice!.next).not.toBeNull();
    for (const length of [0, 10] as const) {
      phone.send({ type: 'length', length });
      await vi.waitFor(() => { expect(phone.parts.practice).toMatchObject({ length }); });
      expect(phone.parts.onboarding ?? null).toBeNull();
    }
    expect(events(phone, 'answer')).toHaveLength(0);
    const again = await start(native);
    expect(again.parts.onboarding ?? null).toBeNull();
    expect(again.parts.practice).toMatchObject({ length: 10 });
    expect(again.parts.practice!.next).not.toBeNull();
  });

  it('stays where it is when the choice cannot be saved, and goes on with "Try again"', async () => {
    const native = device(), phone = await start(native);
    phone.at('onboarding');
    native.store.fail('append', 'no-space');
    phone.send(begin(false, 'cy'));
    await told(phone, 'fault');
    expect(phone.signals).toContainEqual({ type: 'fault', kind: 'save' });
    expect(phone.parts.onboarding).toBeTruthy();
    expect(phone.signals.map(({ type }) => type)).not.toContain('begun');
    native.store.fail('append', null);
    phone.send({ type: 'retry' });
    await told(phone, 'begun');
    expect(events(phone, 'prefs')).toHaveLength(1);
  });

  it.each(['answer', 'prefs'] as const)('is over when %s of another device arrives', async type => {
    const phone = await start(), write = lineWriter(), [skill] = index.skills.filter(({ id }) => index.pools[id]?.length);
    phone.at('onboarding');
    expect(phone.parts.onboarding).toBeTruthy();
    const line = type === 'prefs' ? write(DESK, { type, t: 1, programs: { bc: { on: false } } })
      : write(DESK, { type, t: 1, set: 'a'.repeat(32), n: 1, item: index.pools[skill.id][0].id, rev: 1, skill: skill.id, d: 'm', kind: 'choice', given: 'a', ok: true, ms: 1000, why: 'new' });
    await phone.backend.log.importLines([line]);
    await vi.waitFor(() => { expect(phone.parts.onboarding).toBeNull(); });
    expect(phone.signals.map(({ type: signal }) => signal)).not.toContain('begun');
    // Practice then asks for what comes next, as it does for anyone.
    phone.at('practice');
    await vi.waitFor(() => { expect(phone.parts.practice!.next).not.toBeNull(); });
  });

  it('tells how the choice of a folder stands', async () => {
    const native = device(), write = lineWriter(), phone = await start(native);
    phone.at('onboarding');
    vi.spyOn(native.folder, 'pick').mockImplementation(async () => { native.folder.setState('ready'); return 'picked'; });
    const line = write(DESK, { type: 'device', t: 1, name: 'desk', platform: 'linux', app: '0.1.0', tz: 'UTC' });
    const answer = write(DESK, { type: 'answer', t: 2, set: 'a'.repeat(32), n: 1, item: index.pools['cy-3-4'][0].id, rev: 1, skill: 'cy-3-4', d: 'm', kind: 'choice', given: 'a', ok: true, ms: 1000, why: 'new' });
    native.folder.files.set(`v1/${DESK}/1970-01.jsonl`, `${line.raw}\n${answer.raw}\n`);
    phone.send({ type: 'sync', act: 'choose' });
    await vi.waitFor(() => { expect(phone.parts.onboarding!.join).toMatchObject({ state: 'holds', devices: [{ name: 'desk', answers: 1 }] }); });
    phone.send({ type: 'sync', act: 'accept' });
    await vi.waitFor(() => { expect(phone.parts.onboarding).toBeNull(); });
  });
});

describe('finding the level', () => {
  /** Answers what is on the page, right and wrong in turn, up to `count` questions or the end. */
  async function answer({ backend }: Phone, count = 99) {
    const sets = backend.sets!;
    let asked = 0;
    while (sets.view().phase === 'question' && asked < count) {
      await sets.check({ kind: 'choice', given: 'a', ok: asked++ % 2 === 0 });
      await sets.next();
    }
    return asked;
  }

  it('asks over all that was chosen, ends with what it found, and goes on with Next up', async () => {
    const phone = await start();
    phone.at('onboarding');
    phone.send(begin(true, 'cy', 'bc', 'sat-rw', 'sat-math'));
    await told(phone, 'begun');
    phone.at('question');
    await vi.waitFor(() => { expect(phone.parts.question?.count?.n).toBe(1); });
    const { of } = phone.parts.question!.count!;
    expect(await answer(phone)).toBe(of);
    await told(phone, 'placed');
    phone.at('level');
    await vi.waitFor(() => { expect(phone.parts.level).toBeTruthy(); });
    const { programs } = phone.parts.level!;
    expect(programs.map(({ id }) => id)).toEqual(['sat-rw', 'sat-math', 'bc', 'cy']);
    expect(programs.flatMap(({ units }) => units.flatMap(({ answers }) => answers))).toHaveLength(of);
    phone.send({ type: 'start' });
    phone.at('question');
    await vi.waitFor(() => { expect(phone.parts.question?.count).toBeNull(); });
    expect(phone.backend.next!.up.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' } });
  });

  it('shows what this phone found, not what another device has looked for since', async () => {
    const phone = await start();
    phone.at('onboarding');
    phone.send(begin(true, 'cy', 'sat-rw'));
    await told(phone, 'begun');
    phone.at('question');
    await vi.waitFor(() => { expect(phone.parts.question?.count?.n).toBe(1); });
    await answer(phone, 1);
    // The computer begins one of its own meanwhile, in another program, and its records arrive.
    const write = lineWriter(), set = 'c'.repeat(32), t = Date.now() + 1000;
    await phone.backend.log.importLines([
      write(DESK, { type: 'set_start', t, set, program: 'sat-math', mode: 'placement', skills: [], minutes: 5 }),
      write(DESK, { type: 'answer', t: t + 1, set, n: 1, skill: 'sat-m-a-01', item: 'x-fxtrainer-047', rev: 1, d: 'm', kind: 'numeric', ok: true, given: '7', ms: 1000, why: 'placement' }),
    ]);
    const asked = 1 + await answer(phone);
    await told(phone, 'placed');
    phone.at('level');
    await vi.waitFor(() => { expect(phone.parts.level).toBeTruthy(); });
    const { programs } = phone.parts.level!;
    expect(programs.map(({ id }) => id)).toEqual(['sat-rw', 'cy']);
    expect(programs.flatMap(({ units }) => units.flatMap(({ answers }) => answers))).toHaveLength(asked);
  });

  it('comes back to its question after the app was closed, from Practice too', async () => {
    const native = device(), first = await start(native);
    first.at('onboarding');
    first.send(begin(true, 'cy', 'sat-math'));
    await told(first, 'begun');
    first.at('question');
    await answer(first, 1);
    await vi.waitFor(() => { expect(first.parts.question?.count?.n).toBe(2); });
    const { pick } = first.backend.sets!.view() as { pick: { item: string } };

    const again = await start(native);
    await vi.waitFor(() => { expect(again.parts.practice).toMatchObject({ open: true }); });
    again.send({ type: 'start' });
    again.at('question');
    await vi.waitFor(() => { expect(again.parts.question?.count?.n).toBe(2); });
    expect(again.backend.sets!.view()).toMatchObject({ pick: { item: pick.item } });
    // Something else is chosen: the set ends, and Practice speaks of what comes next.
    again.at('practice');
    again.send({ type: 'practise', program: 'cy', skills: [] });
    await vi.waitFor(() => { expect(again.parts.practice).toMatchObject({ open: false, next: { program: { id: 'cy' } } }); });
    expect(events(again, 'set_end')).toMatchObject([{ reason: 'left' }]);
  });

  it('goes on after an answered question that was left, and gives way to a program tapped on Practice', async () => {
    const phone = await start(), sets = phone.backend.sets!;
    phone.at('onboarding');
    phone.send(begin(true, 'cy', 'bc'));
    await told(phone, 'begun');
    phone.at('question');
    await sets.check({ kind: 'choice', given: 'a', ok: true });
    phone.at('practice');
    phone.at('question');
    phone.send({ type: 'start' });
    await vi.waitFor(() => { expect(phone.parts.question?.count?.n).toBe(2); });
    phone.at('practice');
    phone.at('question');
    phone.send({ type: 'start-in', program: 'bc' });
    await vi.waitFor(() => { expect(phone.parts.question).toMatchObject({ count: null, skill: { id: expect.stringMatching(/^bc-/) as unknown } }); });
    expect(events(phone, 'set_end')).toMatchObject([{ reason: 'left' }]);
    expect(phone.signals.map(({ type }) => type)).not.toContain('leave');
  });

  it('begins again for one program from Settings', async () => {
    const phone = await start();
    phone.at('onboarding');
    phone.send(begin(false, 'cy', 'bc'));
    await told(phone, 'begun');
    phone.at('settings');
    phone.send({ type: 'placement', program: 'bc' });
    phone.at('question');
    await vi.waitFor(() => { expect(phone.parts.question?.count?.n).toBe(1); });
    expect(events(phone, 'set_start')).toMatchObject([{ mode: 'placement', program: 'bc' }]);
  });

  it('says so when there is nothing to ask', async () => {
    const phone = await start();
    phone.at('settings');
    await phone.backend.log.append({ type: 'prefs', programs: { cy: { on: false }, bc: { on: false }, 'sat-rw': { on: false }, 'sat-math': { on: false } } });
    phone.send({ type: 'placement', program: null });
    phone.at('question');
    await told(phone, 'fault');
    expect(phone.signals.map(({ type }) => type)).toContain('leave');
  });
});
