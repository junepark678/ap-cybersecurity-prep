import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect } from '../fixtures.ts';
import { appRoot } from './paths.ts';
import type {} from './trainer-native.ts';
import type { Intent, Parts, PhonePage, Signal } from '../../src/shell/phone/contract.ts';

/**
 * The phone for the tests of the engine under its native screens (`trainer-phone.spec.ts`, `trainer-phone-settings.spec.ts`):
 * the built page over the fakes of the app's native bridge and the fixture bank. The native side is played by the test.
 * It gives the page `window.PhoneShell`, keeps the parts it is told, and sends intents as `Bridge.kt` does. What is on
 * the page is the document alone. Every learner is made up.
 */
export const PHONE = { deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US', viewport: { width: 412, height: 915 } } as const;

export const NOW = Date.UTC(2027, 0, 15, 9), DAY = 86_400_000;
/** Longer than the time in which a second tap is taken for a slip. */
export const SETTLED = 400;
export const OTHER = '00000000000000b1';
const SHEETS = ['cy-1-1', 'cy-1-2', 'cy-3-4', 'bc-u3-chain', 'bc-u3-implicit', 'bc-u6-ftc-evaluate', 'sat-rw-i-01', 'sat-rw-c-01', 'sat-rw-c-03', 'sat-m-a-01', 'sat-m-a-02', 'sat-m-am-01'];

export interface Told { parts: { [Name in keyof Parts]?: Parts[Name] | null }; signals: Signal[]; exclusions: [number, number][]; cleared: number }
declare global {
  interface Window { told?: Told }
}

/** The fakes of the native bridge as a script for the page, built once for a worker. */
let bridge: Promise<string> | null = null;
const bridgeScript = (): Promise<string> => bridge ??= build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false })
  .then(({ outputFiles: [script] }) => script.text);

/** Lines of another device, three answers each on some skills of every program, four days ago. */
export function history(): string {
  const set = 'ab'.repeat(16), skills = ['sat-rw-c-01', 'sat-rw-c-03', 'cy-3-4', 'bc-u3-chain', 'sat-m-a-01'];
  return [{ type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, { type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] },
    ...skills.flatMap((skill, s) => [0, 1, 2].map(k => ({ type: 'answer', set, n: s * 3 + k + 1, item: `x-old-${s}${k}1`, rev: 1, skill, d: 'e', kind: 'choice', given: 'a', ok: (s + k) % 2 === 0, ms: 20_000, why: 'new' }))),
    { type: 'set_end', set, reason: 'done', ms: 300_000 },
  ].map((record, k) => `${JSON.stringify({ v: 1, id: OTHER.repeat(2).slice(0, 30) + String(k + 10), dev: OTHER, seq: k + 1, t: NOW - 4 * DAY + k * 1000, ...record })}\n`).join('');
}

export const LOOK: Intent = { type: 'look', dark: false, colors: { primary: '#4a5c92', surface: '#faf8ff' }, insets: { top: 0, right: 0, bottom: 24, left: 0 } };
let serial = 0, last: PhonePage = 'practice', under = false;
/** Whether the question page lies under `page`, as the phone's stack has it: under a sheet that was opened from it. */
function over(page: PhonePage): boolean {
  under = page === 'sheet' && (last === 'question' || (last === 'sheet' && under));
  last = page;
  return under;
}
/** The phone is at that page, or at that of a skill, or at its sheet opened at a trap. Each has the next `serial`. */
export const at = (page: PhonePage): Intent => ({ type: 'at', page, skill: null, serial: ++serial, over: over(page) });
export const on = (page: PhonePage, skill: string, trap: string | null = null): Intent => ({ type: 'at', page, skill, serial: ++serial, trap, over: over(page) });
/** The `serial` of the place the phone was last said to be at. */
export const lastSerial = (): number => serial;
/** Before each test: the phone counts its places from the start. */
export const restart = (): void => { serial = 0; last = 'practice'; under = false; };

/**
 * A phone with a history on it, before the app is opened: the page is given the shell, and `first` is what the native
 * side had said before the engine listened. `files` are its own, `shared` is what the folder holds that the chooser
 * will give. What short reading a miss would bring has been read already.
 */
export async function phone(page: Page, appUrl: string, { first = [LOOK, at('practice')], files = [[`trainer/seen/${OTHER}.jsonl`, history()]], shared = [] }: {
  first?: Intent[]; files?: [string, string][]; shared?: [string, string][];
} = {}) {
  await page.addInitScript(([native, read, first]) => {
    if (!sessionStorage.getItem('e2e:native')) {
      sessionStorage.setItem('e2e:native', native);
      localStorage.setItem('apcy:next-up-read', read);
    }
    const told: Told = { parts: {}, signals: [], exclusions: [], cleared: 0 };
    const hello = sessionStorage.getItem('e2e:hello') ?? first;
    Object.assign(window, { told, PhoneShell: {
      hello: () => hello,
      snapshot(message: string) { Object.assign(told.parts, (JSON.parse(message) as { parts: Told['parts'] }).parts); },
      signal(message: string) { told.signals.push(JSON.parse(message) as Signal); },
      gestureExclusion(top: number, bottom: number) { told.exclusions.push([top, bottom]); },
      clearGestureExclusion() { told.cleared++; },
    } });
  }, [JSON.stringify({ files, shared, state: 'off' }),
    JSON.stringify({ on: null, had: Object.fromEntries(SHEETS.map(skill => [skill, NOW])) }), JSON.stringify(first.map(intent => JSON.stringify(intent)))] as const);
  await page.addInitScript(await bridgeScript());
  await page.clock.install({ time: NOW });
  await page.goto(new URL('gallery-trainer.html?platform=android&next=default', appUrl).href);
}

export const send = (page: Page, intent: Intent) => page.evaluate(message => window.phoneEngine!.receive(message), JSON.stringify(intent));
export const told = (page: Page) => page.evaluate(() => window.told!);
/** A part, once the phone has been told it. */
export async function part<Name extends keyof Parts>(page: Page, name: Name, good: (part: Parts[Name]) => boolean = () => true): Promise<Parts[Name]> {
  let found: Parts[Name] | null | undefined;
  await expect.poll(async () => { found = (await told(page)).parts[name]; return !!found && good(found); }, { message: `the part ${name}` }).toBe(true);
  return found!;
}
export const signalled = (page: Page, signal: Signal) => expect.poll(async () => (await told(page)).signals, { message: `the signal ${JSON.stringify(signal)}` }).toContainEqual(signal);

type Record = { type: string } & { [field: string]: unknown };
/** The records of that type that this device wrote itself, oldest first. */
export const own = (page: Page, type: string): Promise<Record[]> => page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, text]) => text).join(''))
  .then(text => text.trimEnd().split('\n').filter(Boolean).map(line => JSON.parse(line) as Record).filter(record => record.type === type));

export const asked = (page: Page) => page.locator('.PhoneChoice, .PhoneEntry').first();
export const verdict = (page: Page) => page.locator('.PhoneDoc__explanation');
export const next = (page: Page) => page.locator('.PhoneDoc__end .PhoneButton');
export const stem = (page: Page) => page.locator('.PhoneDoc__stem').innerText();

/** Check of a typed answer: on the keys of a number while they are open, and in the field otherwise. It is there once. */
export async function check(page: Page) {
  const there = page.locator('.PhonePad [data-key="check"], .PhoneEntry .PhoneButton');
  await expect(there).toHaveCount(1);
  await there.click();
}

/** Answers by one tap on an answer and one more on it, or by typing a 1. */
export async function answer(page: Page) {
  await expect(asked(page)).toBeVisible();
  const choice = page.locator('.PhoneChoice').first();
  if (await choice.count()) {
    await choice.click();
    await expect(choice.locator('.PhoneChoice__check')).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await choice.locator('.PhoneChoice__answer').click();
  } else {
    await page.locator('.PhoneEntry__field').fill('1');
    await check(page);
  }
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
}
