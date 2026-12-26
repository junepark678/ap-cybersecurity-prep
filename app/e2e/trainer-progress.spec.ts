import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { button, expectFits, go, heading, openHarness } from './support/trainer-skills-page.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { numbersText } from '../src/text/trainer-progress.ts';
import { setText } from '../src/text/trainer-set.ts';
import { bandNames, levelNames, skillsText } from '../src/text/trainer-skills.ts';
import { startText } from '../src/text/trainer-start.ts';

/** Progress (#677): the learner's numbers. That each number is right is in `screens/trainer/activity/numbers.test.ts`. */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const STATES = { empty: '', week: 'answers=110&days=7', year: 'answers=5000&days=365' };
const SIZES = [[412, 915], [360, 640], [1440, 900]] as const;
const STRENGTHS: string[] = [bandNames.shaky, bandNames.building, bandNames.solid, bandNames.new];
const VERDICTS = [numbersText.more, numbersText.same, numbersText.fewer, numbersText.few];
const DAY = 86_400_000;

const first = (page: Page) => page.locator('.Numbers__better h2');
type Events = Parameters<NonNullable<Window['progress']>['receive']>[0];
const receive = (page: Page, events: Events) => page.evaluate(list => window.progress!.receive(list), events as never);
/** Answers of the last minutes: the options given to one question a time, `a` being the right one. */
const answers = (now: number, skill: string, item: (k: number) => string, given: (string | null)[], daysAgo = 0): Events => given.map((option, k) => ({
  type: 'answer', t: now - daysAgo * DAY - 900_000 + k * 10_000, set: String(daysAgo).padStart(30, '0') + String(k).padStart(2, '0'), n: 1, item: item(k), rev: 1, skill, d: 'm', kind: 'choice', given: option, ok: option === 'a', ms: 60_000 + k * 1000, why: 'weak',
}));
const NOW = Date.UTC(2026, 11, 25, 9);

for (const [width, height] of SIZES) for (const text of ['100%', '200%']) {
  test(`every state of the log reads well at ${width}x${height} with ${text} text`, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    const keep = async (name: string) => { await expectFits(page); await shot(`${name}-${width}x${height}-${text.slice(0, 3)}`, 'viewport'); };
    for (const [state, query] of Object.entries({ ...STATES, day: '' })) {
      await openHarness(page, appUrl, `${query}&home`);
      await page.evaluate(size => { document.documentElement.style.fontSize = size; }, text);
      if (state === 'day') await receive(page, answers(NOW, 'cy-1-1', k => `cy-1-1-s0${k + 1}`, ['a', 'b', 'a', 'a', 'a', null]));
      await go(page, 'progress');
      await expect(heading(page, trainerText.progress)).toBeFocused();
      await expect(page.getByText(numbersText.mistakesLooking)).toHaveCount(0);
      // The first screen answers "better or not", also on a phone.
      if (state === 'empty') await (text === '100%' ? expect(page.getByText(numbersText.empty)).toBeInViewport() : expect(page.getByText(numbersText.empty)).toBeVisible());
      else {
        expect(VERDICTS).toContain(await first(page).textContent());
        if (text === '100%') await expect(first(page)).toBeInViewport({ ratio: 1 });
      }
      await keep(state);
      for (const part of ['.Numbers__time', '.NumbersTable', '.Days']) {
        if (!await page.locator(part).count()) continue;
        await page.locator(part).evaluate(element => element.scrollIntoView());
        await keep(`${state}${part.replace(/\W+/g, '-').toLowerCase()}`);
      }
    }
    // The page of a skill has its numbers too.
    await go(page, 'skill/cy-1-1');
    await expect(page.locator('.SkillPage__numbers .Level__words')).toContainText(fill(numbersText.shareCount, { share: 67, right: 4, total: 6 }));
    // One skill gets too few new questions to say that it went better or worse.
    for (const verdict of VERDICTS) await expect(page.locator('.SkillPage__numbers')).not.toContainText(verdict);
    await keep('skill');
  });
}

test('no share stands without its count, and none is of fewer than five answers', async ({ page, appUrl }) => {
  let shares = 0, counts = 0;
  for (const query of [STATES.week, STATES.year]) {
    await openHarness(page, appUrl, query);
    await go(page, 'progress');
    const all = page.getByRole('button', { name: /^Show all/ });
    if (await all.count()) await all.click();
    for (const program of [null, programNames.cy, programNames['sat-rw']]) {
      if (program) await page.getByRole('radio', { name: program }).check();
      const words = (await page.locator('.Numbers').innerText()).replace(/\n/g, ' ');
      // Outside the one sentence that sums up, whose counts are in the lines below it.
      const rest = words.replace(/With questions of the same skills and levels, \d+% are right now\. Before, it was \d+%\./, '');
      const given = [...rest.matchAll(/(\d+)%(, (\d+) of (\d+))?/g)];
      for (const [match, share, count, right, total] of given) {
        expect(count, match).toBeTruthy();
        expect(Number(total), match).toBeGreaterThanOrEqual(5);
        expect(Number(share), match).toBe(Math.round(100 * Number(right) / Number(total)));
      }
      shares += given.length;
      counts += [...rest.matchAll(/(?<!%, )\b\d+ of ([1-4])\b(?! right)/g)].length;
    }
  }
  expect(shares).toBeGreaterThan(10);
  expect(counts, 'small counts are given without a share').toBeGreaterThan(10);
});

for (const [name, drift, verdict] of [['gets better', 0.07, numbersText.more], ['gets worse', -0.07, numbersText.fewer], ['stays as good', 0, null]] as const) {
  test(`a learner who ${name} ${verdict ? 'sees it' : 'is told of no change'}`, async ({ page, appUrl }) => {
    await openHarness(page, appUrl, `answers=1500&days=56&drift=${drift}`);
    await go(page, 'progress');
    if (verdict) await expect(first(page)).toHaveText(verdict);
    else expect([numbersText.same, numbersText.few]).toContain(await first(page).textContent());
  });
}

test('every drawing is also there in words, and tells now from before without colour', async ({ page, appUrl }) => {
  await openHarness(page, appUrl, STATES.year);
  await go(page, 'progress');
  const drawings = page.locator('.Level__line, .Time__line, .Level__key');
  expect(await drawings.evaluateAll(all => all.every(element => element.getAttribute('aria-hidden') === 'true'))).toBe(true);
  for (const [k, name] of Object.values(levelNames).entries()) await expect(page.getByRole('listitem').filter({ hasText: new RegExp(`^${name}.*Now \\d+%, \\d+ of \\d+.*Before \\d+%, \\d+ of \\d+`) }), `row ${k}`).toHaveCount(1);
  await expect(page.locator('.Numbers__time')).toContainText(/\d+ seconds\s*The test gives about \d+ seconds\./);
  // A full dot and a ring.
  const isFull = (selector: string) => page.locator(selector).first().evaluate(element => { const { backgroundColor, borderColor } = getComputedStyle(element); return backgroundColor === borderColor; });
  expect([await isFull('.Level__mark:not(.Level__mark--before)'), await isFull('.Level__mark--before')]).toEqual([true, false]);
  // The table is one for a screen reader at every width. On a phone each number has the name of its column before it.
  for (const [width, rows] of [[360, 5], [1440, 11]] as const) {
    await page.setViewportSize({ width, height: 900 });
    await expect(page.getByRole('region', { name: numbersText.skills }).getByRole('table')).toHaveCount(1);
    await expect(page.getByRole('region', { name: numbersText.skills }).getByRole('row')).toHaveCount(rows);
  }
});

test('each answer leads on: to a set, a skill, a sheet and back', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openHarness(page, appUrl);
  // Six of seven wrong answers to one question took the same wrong option.
  await receive(page, answers(NOW, 'bc-u3-chain', () => 'x-fxtrainer-020', ['b', 'b', 'b', 'a', 'b', 'b', 'b']));
  await page.getByRole('button', { name: trainerText.progress, exact: true }).click();
  await expect(heading(page, trainerText.progress)).toBeFocused();
  const mistakes = page.getByRole('region', { name: numbersText.mistakes });
  await expect(mistakes).toContainText(fill(numbersText.fellRecent, { fell: 6, chances: 7, day: 'today' }));
  await mistakes.getByRole('button', { name: fill(numbersText.sheet, { skill: 'Chain rule' }) }).click();
  await expect(page.locator('.SheetPage')).toBeVisible();
  await page.goBack();
  await expect(mistakes).toContainText(fill(numbersText.fellRecent, { fell: 6, chances: 7, day: 'today' }));

  const open = page.getByRole('region', { name: numbersText.skills }).getByRole('button', { name: 'Chain rule' });
  await open.click();
  await expect(heading(page, 'Chain rule')).toBeFocused();
  await expect(page.locator('.SkillPage__numbers')).toContainText(fill(numbersText.fellRecent, { fell: 6, chances: 7, day: 'today' }));
  await page.goBack();
  await expect(open).toBeFocused();
  await expect(open).toBeInViewport({ ratio: 1 });

  await button(page, numbersText.practiseOne).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  expect(await page.evaluate(() => window.progress!.log.lines().filter(({ type }) => type === 'set_start').map(({ raw }) => JSON.parse(raw)).pop())).toMatchObject({ mode: 'skill', skills: ['bc-u3-chain'] });
  await page.goBack();
  await expect(heading(page, trainerText.progress)).toBeFocused();
});

test('the table is sorted by its columns, and the program is the one chosen on Skills', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await openHarness(page, appUrl, STATES.year);
  await go(page, 'skills');
  await page.getByRole('radio', { name: programNames.bc }).check();
  await go(page, 'progress');
  await expect(page.getByRole('radio', { name: programNames.bc })).toBeChecked();
  const table = page.getByRole('region', { name: numbersText.skills }), head = (name: string) => table.getByRole('columnheader', { name });
  const column = async (k: number) => (await table.locator('tbody tr').evaluateAll((rows, at) => rows.map(row => row.children[at].textContent!), k)).map(value => /^\d/.test(value) ? parseInt(value, 10) : null);
  // The weakest is on top, and each strength has its name and its mark.
  await expect(head(numbersText.columns.strength)).toHaveAttribute('aria-sort', 'ascending');
  const bands = await table.locator('tbody tr').evaluateAll(rows => rows.map(row => row.children[2].textContent!));
  expect(new Set(bands).size).toBeGreaterThan(0);
  expect(bands).toEqual([...bands].sort((a, b) => STRENGTHS.indexOf(a) - STRENGTHS.indexOf(b)));
  await expect(table.locator('tbody tr').first().locator('.BandMark')).toHaveCount(1);
  expect(await table.locator('.BandMark').first().evaluate(mark => {
    const name = document.createRange(), { top, bottom } = mark.getBoundingClientRect();
    name.selectNodeContents(mark.nextSibling!);
    return name.getBoundingClientRect().top < bottom && name.getBoundingClientRect().bottom > top;
  }), 'the mark stands beside the name').toBe(true);
  await head(numbersText.columns.answers).getByRole('button').click();
  await expect(head(numbersText.columns.answers)).toHaveAttribute('aria-sort', 'descending');
  const most = await column(3);
  expect(most).toEqual([...most].sort((a, b) => b! - a!));
  await head(numbersText.columns.answers).getByRole('button').click();
  await expect(head(numbersText.columns.answers)).toHaveAttribute('aria-sort', 'ascending');
  await table.getByRole('button', { name: /^Show all/ }).click();
  const least = await column(3);
  expect(least.length).toBeGreaterThan(10);
  expect(least).toEqual([...least].sort((a, b) => a! - b!));
  // Back from a skill, the table stands as it did.
  await table.locator('tbody button').nth(20).click();
  await page.goBack();
  await expect(table.locator('tbody button').nth(20)).toBeFocused();
  await expect(head(numbersText.columns.answers)).toHaveAttribute('aria-sort', 'ascending');
  // On a phone the same is a list to choose from.
  await page.setViewportSize({ width: 360, height: 640 });
  await page.getByLabel(numbersText.sortBy).selectOption({ label: numbersText.columns.share });
  const shares = (await column(1)).filter((value): value is number => value !== null);
  expect(shares.length).toBeGreaterThan(0);
});

test('does not ask for new questions where most that come were seen before', async ({ page, appUrl }) => {
  await openHarness(page, appUrl);
  await go(page, 'progress');
  const item = (k: number) => `cy-1-1-s0${k + 1}`;
  await receive(page, answers(NOW, 'cy-1-1', item, ['a', 'a', 'b', 'a', 'a', 'b'], 1));
  await receive(page, answers(NOW, 'cy-1-1', k => `cy-1-2-s0${k + 1}`, ['a', 'b', 'a', 'a', 'a']));
  const better = page.locator('.Numbers__better');
  await expect(better).toContainText(`${fill(numbersText.answered, { now: 5, before: 6 })} ${numbersText.fewHelp}`);
  // On the second day the periods are one day each.
  await expect(better).toContainText('Now is today. Before is yesterday.');
  await receive(page, answers(NOW + 1000, 'cy-1-1', item, ['a', 'a', 'b', 'a', 'a', 'b']).map((event, k) => ({ ...event, set: `ff${String(k).padStart(30, '0')}` })));
  await expect(better).toContainText(`${fill(numbersText.answered, { now: 5, before: 6 })} ${numbersText.fewNew}`);
});

test('the bars of time have one scale, each with the time of its own test', async ({ page, appUrl }) => {
  await openHarness(page, appUrl, STATES.year);
  await go(page, 'progress');
  const bars = await page.locator('.Numbers__time .Time').evaluateAll(all => all.map(bar => {
    const style = (bar.querySelector('.Time__line') as HTMLElement).style, [took, gives] = bar.textContent!.match(/\d+(?= seconds)/g)!.map(Number);
    return [took / Number(style.getPropertyValue('--part')), gives / Number(style.getPropertyValue('--test'))];
  }));
  expect(bars.length).toBe(4);
  for (const [part, test] of bars) for (const scale of [part, test]) expect(scale).toBeCloseTo(bars[0][0], 6);
});

test('says so when there is nothing to count, or no program', async ({ page, appUrl }) => {
  await openHarness(page, appUrl);
  await go(page, 'progress');
  await expect(page.getByText(numbersText.empty)).toBeVisible();
  await expect(page.getByText(skillsText.activityEmpty)).toBeVisible();
  // The phone app has no files to save.
  await expect(button(page, skillsText.exportAction)).toHaveCount(0);
  await receive(page, answers(NOW, 'cy-1-1', k => `cy-1-1-s0${k + 1}`, ['a', 'b', 'a'], 90));
  await expect(page.getByText(numbersText.noneRecent)).toBeVisible();
  await button(page, numbersText.toStart).click();
  expect(await page.evaluate(() => window.progress!.nav.place())).toBe('start');
  await openHarness(page, appUrl, 'programs=');
  await go(page, 'progress');
  await expect(page.getByText(startText.noProgram)).toBeVisible();
});

test('opens over 10,000 and 100,000 answers on a processor four times slower', async ({ page, appUrl }, testInfo) => {
  test.setTimeout(180_000);
  const slow = testInfo.project.name.startsWith('chromium');
  for (const count of [10_000, 100_000]) {
    await openHarness(page, appUrl, `answers=${count}&days=365`);
    const cdp = slow ? await page.context().newCDPSession(page) : null;
    await cdp?.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    const times: number[] = [];
    for (let round = 0; round < 5; round += 1) {
      await go(page, 'start');
      times.push(await page.evaluate(() => new Promise<number>(done => {
        const from = performance.now();
        window.progress!.nav.go('progress');
        requestAnimationFrame(() => setTimeout(() => done(document.querySelector('.Numbers__better h2') ? performance.now() - from : Infinity)));
      })));
      await expect(first(page)).toBeVisible();
    }
    const sorted = [...times].sort((a, b) => a - b).map(Math.round);
    console.log(`${testInfo.project.name}: Progress over ${count} answers opens in ${sorted[2]} ms (all: ${times.map(Math.round).join(', ')})${slow ? ' at 4x' : ''}`);
    // Loose, because the host is shared; the measured time is in the report.
    expect(sorted[2]).toBeLessThan(2000);
    await cdp?.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  }
});
