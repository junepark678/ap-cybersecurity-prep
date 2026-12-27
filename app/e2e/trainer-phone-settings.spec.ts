import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { answer, asked, at, history, lastSerial, next, NOW, OTHER, own, part, phone as closed, PHONE, restart, send, signalled, told, verdict } from './support/trainer-phone.ts';
import type { SettingsPart } from '../src/shell/phone/contract.ts';
import { syncText } from '../src/text/trainer-sync.ts';

/**
 * The engine under the phone's Settings and the pages behind its rows (#710), as `trainer-phone.spec.ts` does it for
 * Practice, with the phone of `support/trainer-phone.ts`. Each intent of these pages is sent as a tap sends it. Every
 * learner is made up.
 */
test.use(PHONE);

/** A phone whose Practice has been told. */
async function phone(page: Page, appUrl: string, given: Parameters<typeof closed>[2] = {}) {
  await closed(page, appUrl, given);
  await part(page, 'practice');
}

const settings = (page: Page, good: (part: SettingsPart) => boolean = () => true) => part(page, 'settings', good);
const folder = (page: Page) => page.evaluate(() => [...window.native!.shared.keys()]);

test.beforeEach(restart);

test('Settings is told on its page, and a program and its exam date are changed from it', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  expect((await told(page)).parts.settings ?? null, 'nothing of Settings before its page is open').toBeNull();
  await send(page, at('settings'));
  const first = await settings(page);
  expect(first.today).toBe('2027-01-15');
  expect(first.programs.map(({ on }) => on)).toContain(true);
  expect(first.sync).toMatchObject({ state: 'off', lines: [{ state: 'off', attention: false }], review: null, busy: null });
  expect(first).toMatchObject({ stars: 0, flags: 0, packs: [] });
  expect(first.version).toMatch(/^\d+\.\d+\.\d+/);
  for (const list of ['starred', 'flagged', 'reset', 'licences'] as const) expect(first[list], `${list} comes on its own page`).toBeUndefined();

  const { id } = first.programs.find(({ on }) => on)!;
  await send(page, { type: 'exam', program: id, date: '2027-05-10' });
  await settings(page, ({ programs }) => programs.find(program => program.id === id)!.exam === '2027-05-10');
  await send(page, { type: 'exam', program: id, date: null });
  await settings(page, ({ programs }) => programs.find(program => program.id === id)!.exam === null);
  await send(page, { type: 'program', program: id, on: false });
  const off = await settings(page, ({ programs }) => !programs.find(program => program.id === id)!.on);
  expect(off.placement.map(program => program.id), 'no placement for a program that is off').not.toContain(id);
  expect((await own(page, 'prefs')).length).toBe(3);
});

test('Find my level starts a placement though Next up is chosen, goes on with it, and ends with what it found', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  expect((await part(page, 'practice')).length, 'Next up is chosen').toBe(0);
  await send(page, at('settings'));
  const { placement } = await settings(page);
  const { id, questions } = placement[0];
  expect(questions).toBeGreaterThan(1);
  expect(placement.every(({ done }) => done === null)).toBe(true);

  // The tap sends the intent and opens the question page.
  await send(page, { type: 'placement', program: id });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect(await own(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'placement', program: id })]);
  await part(page, 'question', question => question.canPass);
  await answer(page);
  expect(await own(page, 'answer')).toEqual([expect.objectContaining({ why: 'placement' })]);

  // Back in Settings it stands as begun, and the row goes on with the same one.
  await send(page, at('settings'));
  await settings(page, part => part.placement.find(program => program.id === id)!.done === 1);
  await send(page, { type: 'placement', program: id });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect(await own(page, 'set_start')).toHaveLength(1);
  // It comes back at the answer that was given.
  await expect(verdict(page)).toBeVisible();
  await next(page).click();
  await expect(verdict(page)).toHaveCount(0);
  for (let n = 2; n <= questions; n++) {
    await answer(page);
    expect((await told(page)).signals.map(({ type }) => type), `before the end, at ${n}`).not.toEqual(expect.arrayContaining(['placed']));
    await next(page).click();
    if (n < questions) await expect(verdict(page)).toHaveCount(0);
  }
  // The page of the level takes the place of the question (#707), and says what was asked.
  await signalled(page, { type: 'placed' });
  expect((await told(page)).signals).not.toContainEqual({ type: 'leave' });
  await expect.poll(() => own(page, 'set_end')).toHaveLength(1);
  expect(await own(page, 'answer')).toHaveLength(questions);
  await send(page, at('level'));
  const level = await part(page, 'level');
  expect(level.programs.map(program => program.id)).toEqual([id]);
  expect(level.programs[0].units.flatMap(({ answers }) => answers)).toHaveLength(questions);

  // Then the row begins a new one, and Practice is Next up as before.
  await send(page, at('settings'));
  await settings(page, part => part.placement.find(program => program.id === id)!.done === null);
  await send(page, at('practice'));
  expect((await part(page, 'practice')).open).toBe(false);
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  expect(await own(page, 'set_start'), 'Next up starts no set').toHaveLength(1);
});

test('a placement that is left open goes on under Start, until something else is chosen', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await send(page, at('settings'));
  const { id } = (await settings(page)).placement[0];
  await send(page, { type: 'placement', program: id });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  const first = await page.locator('.PhoneDoc__stem').innerText();
  await send(page, at('practice'));
  // Practice names it as what Start opens, though Next up is the length (#707).
  const practice = await part(page, 'practice', ({ open }) => open);
  expect(practice.length).toBe(0);
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.count?.n === 1);
  await expect.poll(() => page.locator('.PhoneDoc__stem').innerText()).toBe(first);
  expect(await own(page, 'set_start')).toHaveLength(1);
  // Its row goes on with it too.
  await send(page, at('settings'));
  await settings(page, part => part.placement.find(program => program.id === id)!.done === 0);
  await send(page, { type: 'placement', program: id });
  await send(page, at('question'));
  await expect.poll(() => page.locator('.PhoneDoc__stem').innerText()).toBe(first);
  // Something else is chosen: the placement ends, and Start is Next up's again.
  await send(page, at('practice'));
  await send(page, { type: 'practise', program: null, skills: [] });
  await part(page, 'practice', ({ open, next }) => !open && next !== null);
  await expect.poll(() => own(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'left' })]);
  await send(page, at('settings'));
  await settings(page, part => part.placement.find(program => program.id === id)!.done === null);
});

test('a folder is chosen, named, written again and stopped from the Sync page', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await send(page, at('sync'));
  expect((await settings(page)).sync.state).toBe('off');
  await send(page, { type: 'sync', act: 'choose' });
  // Nobody else has written to it: it is used without a question.
  const on = await settings(page, ({ sync }) => sync.state === 'on' && sync.at !== null && sync.busy === null);
  expect(on.sync.review).toBeNull();
  expect(on.sync.label).toBeTruthy();
  expect(on.sync.devices).toEqual([expect.objectContaining({ own: true, name: 'Pixel' }), expect.objectContaining({ own: false, name: 'Laptop' })]);
  expect(on.sync.lines.length).toBeGreaterThan(0);
  expect(on.sync.lines.every(({ attention }) => !attention)).toBe(true);
  expect((await folder(page)).some(path => path.startsWith('v1/'))).toBe(true);

  await send(page, { type: 'rename', name: '  Pocket ' });
  await settings(page, ({ sync }) => sync.devices[0].name === 'Pocket');
  expect((await own(page, 'device')).pop()).toMatchObject({ name: 'Pocket' });

  await send(page, { type: 'sync', act: 'write' });
  await settings(page, ({ sync }) => sync.wrote === true && sync.busy === null);
  // What a tap led to is said on the visit it was made on.
  await send(page, at('settings'));
  await send(page, at('sync'));
  await settings(page, ({ sync }) => sync.wrote === null);

  await send(page, { type: 'sync', act: 'stop' });
  const off = await settings(page, ({ sync }) => sync.state === 'off' && sync.busy === null);
  expect(off.sync.lines).toEqual([{ state: 'off', attention: false }]);
  expect((await told(page)).signals.filter(({ type }) => type === 'fault')).toEqual([]);
});

test('a folder that holds progress is asked about, and joined only on the word', async ({ page, appUrl }) => {
  await phone(page, appUrl, { files: [], shared: [[`v1/${OTHER}/2027-01.jsonl`, history()]] });
  await send(page, at('sync'));
  await send(page, { type: 'sync', act: 'choose' });
  const asking = await settings(page, ({ sync }) => sync.review !== null && sync.busy === null);
  expect(asking.sync).toMatchObject({ state: 'review', lines: [{ state: 'review', attention: true }] });
  expect(asking.sync.review).toMatchObject({ kind: 'holds', devices: [{ name: 'Laptop', own: false, answers: 15 }] });
  await send(page, at('practice'));
  expect((await part(page, 'practice')).today.answers, 'nothing of it is taken before the word').toBe(0);
  expect(await page.evaluate(() => [...window.native!.files.keys()].filter(path => path.startsWith('trainer/seen/')))).toEqual([]);

  await send(page, at('sync'));
  await send(page, { type: 'sync', act: 'accept' });
  const on = await settings(page, ({ sync }) => sync.state === 'on' && sync.at !== null && sync.busy === null);
  expect(on.sync.devices.map(({ name }) => name)).toContain('Laptop');
  await expect.poll(() => page.evaluate(() => [...window.native!.files.keys()].filter(path => path.startsWith('trainer/seen/')))).toHaveLength(1);
});

test('how sync is set up is a document, and so is the text of a licence', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await send(page, at('sync'));
  // The web view is one page: it stands where the document before was scrolled to, as a long question was.
  const scrolledDown = () => page.evaluate(() => { document.body.style.minHeight = '3000px'; window.scrollTo(0, 600); return window.scrollY; });
  expect(await scrolledDown()).toBe(600);
  await send(page, { type: 'read', what: 'sync' });
  await send(page, at('read'));
  await part(page, 'document', document => document.serial === lastSerial());
  await expect(page.locator('.PhoneRead h2').first()).toHaveText(syncText.steps);
  await expect(page.locator('.PhoneRead ol li')).toHaveCount(syncText.android.length);
  expect(await page.evaluate(() => window.scrollY), 'it opens at its top').toBe(0);

  await send(page, at('licences'));
  const { licences } = await settings(page, part => part.licences !== undefined);
  expect(licences!.failed).toBe(false);
  expect(licences!.groups.length).toBeGreaterThan(0);
  const found = licences!.groups[0].packages[0];
  expect(await scrolledDown()).toBe(600);
  await send(page, { type: 'read', what: found.key });
  await send(page, at('read'));
  await part(page, 'document', document => document.serial === lastSerial());
  await expect(page.locator('.PhoneRead__lead').first()).toContainText(found.name);
  await expect(page.locator('.PhoneRead pre').first()).not.toBeEmpty();
  expect(await page.evaluate(() => window.scrollY), 'and so does the text of a licence').toBe(0);
});

test('a star is set, a flag is taken back, and a reset says what it covers before it is made', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await send(page, at('stars'));
  const { starred } = await settings(page, part => part.starred !== undefined);
  const skill = starred![0].skills[0];
  expect(skill.on).toBe(false);
  await send(page, { type: 'star', skill: skill.id, on: true });
  const lit = await settings(page, part => part.stars === 1);
  expect(lit.starred!.flatMap(unit => unit.skills).filter(({ on }) => on).map(({ id }) => id)).toEqual([skill.id]);
  await send(page, { type: 'star', skill: skill.id, on: true });
  await send(page, { type: 'star', skill: 'no-such-skill', on: true });
  await send(page, { type: 'star', skill: skill.id, on: false });
  await settings(page, part => part.stars === 0);
  expect(await own(page, 'prefs'), 'a star that is there already and one of no skill write nothing').toHaveLength(2);

  // A question is flagged where it is asked, and taken back from the list.
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  await send(page, { type: 'pass' });
  await expect(verdict(page)).toBeVisible();
  await part(page, 'question', question => question.canFlag);
  await send(page, { type: 'flag', reason: 'wrong', on: true });
  await part(page, 'question', question => question.flagged);
  await send(page, at('flags'));
  const { flagged } = await settings(page, part => part.flags === 1 && part.flagged !== undefined);
  expect(flagged).toEqual([{ item: expect.stringMatching(/^x-/), skill: expect.stringMatching(/^[A-Z]/), reason: 'wrong', at: expect.any(Number) }]);
  expect(flagged![0].at).toBeGreaterThanOrEqual(NOW);
  await send(page, { type: 'unflag', item: flagged![0].item });
  await settings(page, part => part.flags === 0 && part.flagged!.length === 0);
  expect(await own(page, 'flag')).toEqual([expect.objectContaining({ on: true }), expect.objectContaining({ on: false, reason: 'wrong' })]);

  // Reset: one skill, then everything.
  await send(page, at('reset'));
  const { reset } = await settings(page, part => part.reset !== undefined);
  expect(reset!.all).toEqual({ answers: 16, mocks: 0 });
  const one = reset!.skills.find(({ answers }) => answers === 3)!;
  await send(page, { type: 'reset', scope: one.id });
  const less = await settings(page, part => part.reset!.all.answers === 13);
  expect(less.reset!.skills.map(({ id }) => id)).not.toContain(one.id);
  await send(page, { type: 'reset', scope: 'no-such-skill' });
  await send(page, { type: 'reset', scope: 'all' });
  await settings(page, part => part.reset!.all.answers === 0 && part.reset!.skills.length === 0);
  expect(await own(page, 'reset')).toHaveLength(2);
});
