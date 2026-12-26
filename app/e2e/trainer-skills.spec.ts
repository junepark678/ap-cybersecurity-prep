import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-skills-boundary.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { startText } from '../src/text/trainer-start.ts';
import { bandNames, skillsText } from '../src/text/trainer-skills.ts';
import { numbersText } from '../src/text/trainer-progress.ts';

/**
 * Skills, one skill, an old question, the end of a set and the days (#535). The harness mounts the real host over the
 * real log and learner model with a made-up learner, and the fixture's questions.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const compiled = join(appRoot, 'e2e/fixtures/trainer/compiled');
const INDEX = readFileSync(join(compiled, 'index.js'), 'utf8');
const PACKS = readdirSync(join(compiled, 'packs')).map(name => readFileSync(join(compiled, 'packs', name), 'utf8')).join('\n');
const SIZES = [[320, 640], [360, 800], [412, 915], [960, 540], [1440, 900]] as const;
const NOW = Date.UTC(2026, 11, 25, 9), HOUR = 3_600_000, DAY = 24 * HOUR;
const YEAR = 'answers=5000&days=365';

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const row = (page: Page, title: string) => page.locator('.SkillRow', { has: page.getByText(title, { exact: true }) });
const go = (page: Page, place: Parameters<NonNullable<Window['progress']>['nav']['go']>[0]) => page.evaluate(to => window.progress!.nav.go(to), place);
const records = (page: Page, type: string) => page.evaluate(wanted => window.progress!.log.lines().filter(line => line.type === wanted).map(line => JSON.parse(line.raw)), type);

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-skills-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
  });
  harness = script.text;
});

async function openHarness(page: Page, appUrl: string, options = '') {
  await page.addInitScript(`${INDEX}\n${PACKS}`);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?${options}`);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

const SET = 'ab'.repeat(16);
type Given = [item: string, skill: string, kind: 'choice' | 'numeric' | 'short', given: string | null, ok: boolean, rev?: number];
/** A set as the log holds it, ended a few minutes before now. */
const setEvents = (answers: Given[], set = SET, end = NOW - 5 * 60_000): Parameters<NonNullable<Window['progress']>['receive']>[0] => [
  { type: 'set_start', t: end - 300_000, set, mode: 'quick', minutes: 5, program: null, skills: [] },
  ...answers.map(([item, skill, kind, given, ok, rev = 1], k) => ({
    type: 'answer' as const, t: end - 280_000 + k * 30_000, set, n: k + 1, item, rev, skill, d: 'm' as const, kind, given, ok, ms: 28_000, why: 'weak' as const,
  })),
  { type: 'set_end', t: end, set, reason: 'time', ms: 290_000 },
];
const receive = (page: Page, events: ReturnType<typeof setEvents>) => page.evaluate(list => window.progress!.receive(list), events as never) as Promise<string[]>;
const MIXED: Given[] = [
  ['x-fxtrainer-020', 'bc-u3-chain', 'choice', 'b', false], ['x-fxtrainer-019', 'bc-u3-chain', 'numeric', '1/4', false, 2],
  ['x-fxtrainer-014', 'cy-3-4', 'choice', 'b', true], ['x-fxtrainer-013', 'cy-3-4', 'short', null, false],
  ['x-fxtrainer-046', 'sat-m-a-01', 'numeric', '7', true], ['x-fxtrainer-017', 'cy-3-4', 'choice', 'd', false],
];

/** Nothing leaves the window sideways, on the page or inside its scrolling part, and every control is at least 44 px. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  expect(await page.evaluate(() => {
    const wide = [...document.querySelectorAll('.Trainer, .Trainer *')].filter(element => {
      const box = element.getBoundingClientRect(), style = getComputedStyle(element);
      if (style.clipPath !== 'none' || box.width === 0 || element.closest('.Blocks__scroll, .Math__scroll, .Math__inline, .PlanFigure__scroll, math')) return false;
      return box.left < -0.5 || box.right > innerWidth + 0.5 || (style.overflowX !== 'visible' && element.scrollWidth > element.clientWidth + 1);
    });
    const small = [...document.querySelectorAll('.Trainer button, .Trainer label:has(input)')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 44 || box.height < 44);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  })).toEqual({ wide: [], small: [] });
  // Progress and the numbers of a skill give shares of right answers, each with its count (#677).
  expect(await page.evaluate(() => [...document.querySelectorAll('.Trainer :not(style)')].flatMap(element => element.closest('.Numbers, .SkillPage__numbers') ? [] : [...element.childNodes].filter(({ nodeType }) => nodeType === 3).map(node => node.nodeValue)).join(' ')), 'no share').not.toMatch(/%/);
  expect(await page.evaluate(() => document.querySelector('.Trainer')!.textContent), 'no score or comparison').not.toMatch(/\bpercentile|\bpredict|\bscore|\bstreak/i);
}

for (const [width, height] of SIZES) {
  test(`every state fits ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    const keep = async (name: string) => { await expectFits(page); await shot(`${name}-${width}x${height}`, 'viewport'); };

    await openHarness(page, appUrl, `${YEAR}&home`);
    await go(page, 'skills');
    await expect(heading(page, trainerText.skills)).toBeFocused();
    await expect(page.locator('.SkillRow')).toHaveCount(128);
    await keep('skills');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, 1500));
    await keep('skills-scrolled');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, 0));
    await page.getByRole('radio', { name: programNames['sat-math'] }).check();
    await keep('skills-math');

    for (const [name, skill] of [['skill', 'bc-u3-chain'], ['skill-long-name', 'cy-5-2'], ['skill-star', 'cy-3-4']] as const) {
      await go(page, `skill/${skill}`);
      if (name === 'skill-star') await button(page, skillsText.star).click();
      await expect(page.locator('.SkillPage')).toBeVisible();
      await keep(name);
    }
    await go(page, 'progress');
    await button(page, skillsText.exportAction).scrollIntoViewIfNeeded();
    await keep('days');

    const ids = await receive(page, setEvents([...MIXED, ['x-fxtrainer-092', 'bc-u3-chain', 'numeric', '1/4', false], ['cy-3-4-s09', 'cy-3-4', 'choice', 'a', false]]));
    await go(page, `summary/${SET}`);
    await expect(heading(page, '2 of 8 right')).toBeFocused();
    await keep('summary');
    await page.evaluate(() => { window.progress!.failWrites = true; });
    await button(page, fill(skillsText.again, { minutes: 5 })).click();
    await expect(page.getByRole('status')).toContainText(skillsText.startFailed);
    await keep('summary-notice');
    for (const [k, name] of [[1, 'answer-choice'], [2, 'answer-number'], [3, 'answer-right'], [4, 'answer-not-known'], [7, 'answer-withdrawn'], [8, 'answer-gone']] as const) {
      await go(page, `answer/${ids[k]}`);
      await expect(page.getByText(skillsText.opening)).toHaveCount(0);
      await keep(name);
    }

    await page.evaluate(() => { window.progress!.failWrites = false; });
    const [, lost] = await receive(page, setEvents([['x-fxtrainer-020', 'bc-u3-chain', 'choice', 'e', false]], 'ef'.repeat(16)));
    await go(page, `answer/${lost}`);
    await expect(page.getByText(skillsText.optionGone)).toBeVisible();
    await keep('answer-option-gone');
    await go(page, 'skills');
    await row(page, 'Percentages').click();
    await page.keyboard.press('Escape');
    await expect(row(page, 'Percentages')).toBeFocused();
    await keep('skills-return');

    await openHarness(page, appUrl, 'home');
    await go(page, 'skills');
    await expect(page.getByText(skillsText.allNew)).toBeVisible();
    await keep('skills-new');
    await go(page, 'skill/cy-1-1');
    await keep('skill-new');
    await go(page, 'skill/cy-2-1');
    await expect(page.getByText(skillsText.noQuestions)).toBeVisible();
    await keep('skill-no-questions');
    await receive(page, setEvents([]));
    await go(page, `summary/${SET}`);
    await expect(page.getByText(skillsText.noneAnswered)).toBeVisible();
    await keep('summary-none');
    await openHarness(page, appUrl, `${YEAR}&programs=sat-rw`);
    await go(page, 'skills');
    await keep('skills-one-program');
    await openHarness(page, appUrl, 'programs=');
    await go(page, 'skills');
    await expect(page.getByText(startText.noProgram)).toBeVisible();
    await keep('skills-no-program');
  });
}

test('128 skills are grouped and filtered, weakest first, and New is never a low mark', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await openHarness(page, appUrl, YEAR);
  await go(page, 'skills');
  const read = () => page.locator('.SkillsPage section').evaluateAll(sections => sections.map(section => ({
    title: section.querySelector('h2')!.textContent, bands: [...section.querySelectorAll('.SkillRow__band')].map(band => band.textContent!),
  })));
  const groups = await read();
  expect(groups).toHaveLength(23);
  const order = [bandNames.shaky, bandNames.building, bandNames.solid, bandNames.new] as string[];
  for (const { bands } of groups) expect(bands.map(band => order.indexOf(band)), 'weakest first, New last').toEqual(bands.map(band => order.indexOf(band)).sort());
  const firsts = groups.map(({ bands }) => order.indexOf(bands[0]));
  expect(firsts).toEqual([...firsts].sort());
  // Each band has its own drawing beside its word.
  const shapes = await page.locator('.SkillRow').evaluateAll(rows => [...new Set(rows.map(element => `${element.querySelector('.SkillRow__band')!.textContent}: ${element.querySelector('.BandMark')!.innerHTML}`))]);
  expect(shapes).toHaveLength(4);
  expect(new Set(shapes.map(shape => shape.slice(shape.indexOf(':')))).size).toBe(4);
  expect(await page.locator('.SkillRow__due').allTextContents()).toContain(skillsText.due);
  for (const words of await page.locator('.SkillRow__due').allTextContents()) expect(words).toMatch(/^(?:Due|Today|Tomorrow|In \d+ days)$/);

  await page.getByRole('radio', { name: programNames.cy }).check();
  await expect(page.locator('.SkillRow')).toHaveCount(24);
  await page.keyboard.press('ArrowRight');
  await expect(page.getByRole('radio', { name: programNames.bc })).toBeChecked();
  await expect(page.locator('.SkillRow')).toHaveCount(74);

  // The filter and the place in the list are kept on the way back from a skill.
  const scroller = page.locator('.TrainerPage');
  await page.locator('.SkillRow').nth(20).scrollIntoViewIfNeeded();
  const at = await scroller.evaluate(element => element.scrollTop);
  expect(at).toBeGreaterThan(100);
  await page.locator('.SkillRow').nth(20).click();
  await expect(page.locator('.SkillPage')).toBeVisible();
  await page.goBack();
  await expect(page.locator('.SkillRow').nth(20)).toBeFocused();
  await expect(page.locator('.SkillRow')).toHaveCount(74);
  expect(await scroller.evaluate(element => element.scrollTop)).toBe(at);

  // Answers given meanwhile move the row: it has the focus where it now stands, in view.
  await page.locator('.SkillRow', { hasText: bandNames.new }).last().click();
  const title = (await page.getByRole('heading', { level: 1 }).textContent())!;
  const skill = await page.evaluate(() => window.progress!.nav.place().split('/')[1]);
  await receive(page, setEvents(Array.from({ length: 6 }, (_, k): Given => [`${skill}-s${40 + k}`, skill, 'choice', 'a', false])));
  await page.goBack();
  await expect(row(page, title)).toBeFocused();
  await expect(row(page, title)).toBeInViewport({ ratio: 1 });

  // With one program on there is nothing to filter.
  await openHarness(page, appUrl, `${YEAR}&programs=sat-rw`);
  await go(page, 'skills');
  await expect(page.locator('.SkillRow')).toHaveCount(10);
  await expect(page.getByRole('radio')).toHaveCount(0);
});

test('the words of a skill are those of explain(), and the answers listed are the ones that count', async ({ page, appUrl }) => {
  await openHarness(page, appUrl, 'answers=600&days=60');
  for (const skill of ['bc-u3-chain', 'cy-3-4', 'sat-rw-c-01', 'sat-m-a-02', 'cy-1-1', 'bc-u6-ftc-evaluate']) {
    await go(page, `skill/${skill}`);
    const why = await page.evaluate(id => window.progress!.explain(id), skill);
    await expect(page.locator('.SkillPage__band')).toHaveText(bandNames[why.band as keyof typeof bandNames]);
    await expect(page.locator('.SkillPage__state')).toContainText(why.band === 'new' ? `${why.n} answer` : `${why.n} answers: ${why.n - why.misses} right and ${why.misses} wrong`);
    const counted = page.locator('.AnswerRow', { hasNotText: skillsText.withdrawn });
    await expect(counted).toHaveCount(Math.min(why.n, 10));
    if (why.n <= 10) await expect(counted.filter({ hasText: skillsText.wrong })).toHaveCount(why.misses);
  }
});

test('an old question opens with the answer given, the feedback and the explanation; a withdrawn one says so', async ({ page, appUrl }) => {
  await openHarness(page, appUrl);
  await receive(page, setEvents([...MIXED, ['x-fxtrainer-092', 'bc-u3-chain', 'numeric', '1/4', false], ['cy-3-4-s09', 'cy-3-4', 'choice', 'a', false]]));
  await go(page, `summary/${SET}`);
  const missed = page.getByRole('region', { name: skillsText.missed }).getByRole('button');
  await expect(missed).toHaveCount(6);

  await missed.nth(0).click();
  await expect(heading(page, 'Chain rule')).toBeFocused();
  // As the question screen left it, with nothing to announce or to change. That the options keep their order is in `trainer-journey.spec.ts`.
  await expect(page.locator('.TrainerChoiceRow--wrong')).toHaveAttribute('data-row', 'b');
  await expect(page.locator('.TrainerChoiceRow--wrong')).toContainText('The inner derivative is missing.');
  await expect(page.locator('.TrainerChoiceRow--right')).toContainText(setText.rightChoice);
  await expect(page.getByRole('radio', { checked: true })).toHaveAttribute('data-option', 'b');
  await page.getByRole('radio', { checked: false }).first().click();
  await expect(page.getByRole('radio', { checked: true })).toHaveAttribute('data-option', 'b');
  await expect(page.locator('.AnswerPage [role="status"]:not(:empty), .AnswerPage [role="alert"]:not(:empty)')).toHaveCount(0);
  await expect(page.getByRole('region', { name: setText.explanation })).toContainText('Keep the inside, take the cosine');
  await button(page, skillsText.back).click();
  await expect(heading(page, '2 of 8 right')).toBeFocused();

  await missed.nth(1).click();
  await expect(page.getByRole('textbox', { name: setText.answer })).toHaveValue('1/4');
  await expect(page.getByRole('textbox', { name: setText.answer })).toHaveJSProperty('readOnly', true);
  await expect(page.locator('.TrainerVerdict')).toContainText(fill(setText.rightAnswer, { answer: '3/2' }));
  await expect(page.getByText('The factor from the inside derivative is off.')).toBeVisible();
  await page.goBack();
  await missed.nth(2).click();
  await expect(page.locator('.TrainerVerdict')).toContainText(setText.notKnown);
  await expect(page.getByRole('textbox')).toHaveCount(0);
  await page.keyboard.press('Escape');
  // Withdrawn as wrong, and gone from the content.
  await missed.nth(4).click();
  await expect(page.getByText(skillsText.voided)).toBeVisible();
  await page.goBack();
  await missed.nth(5).click();
  await expect(page.getByText(skillsText.gone)).toBeVisible();

  // The option that was chosen is no longer among the question's.
  const [, lost] = await receive(page, setEvents([['x-fxtrainer-020', 'bc-u3-chain', 'choice', 'e', false]], 'ef'.repeat(16)));
  await go(page, `answer/${lost}`);
  await expect(page.getByText(skillsText.optionGone)).toBeVisible();
  await expect(page.locator('.TrainerChoiceRow--right')).toContainText(setText.rightChoice);
  await expect(page.locator('.TrainerChoiceRow--wrong, .TrainerVerdict')).toHaveCount(0);
  await expect(page.getByRole('region', { name: setText.explanation })).toBeVisible();

  // From the skill, too. The withdrawn answer is marked there.
  await go(page, 'skill/bc-u3-chain');
  await expect(page.locator('.AnswerRow', { hasText: skillsText.withdrawn })).toHaveCount(1);
  await page.locator('.AnswerRow').last().click();
  await expect(page.locator('.TrainerQuestion')).toBeVisible();

  // Its pack cannot be read: it says so and can be tried again.
  await openHarness(page, appUrl);
  const [, first] = await receive(page, setEvents(MIXED));
  await page.route('**/trainer/packs/*', route => route.abort());
  await go(page, `answer/${first}`);
  await expect(page.getByRole('status')).toContainText(skillsText.openFailed);
  await page.unroute('**/trainer/packs/*');
  await button(page, trainerText.tryAgain).click();
  await expect(page.locator('.TrainerQuestion')).toBeVisible();
});

test('the end of a set tells the skills that moved, and leads on, back or to another set', async ({ page, appUrl }) => {
  await openHarness(page, appUrl);
  const before = setEvents([['x-fxtrainer-020', 'bc-u3-chain', 'choice', 'a', true], ['x-fxtrainer-022', 'bc-u3-chain', 'choice', 'a', true], ['x-fxtrainer-021', 'bc-u3-chain', 'numeric', '8/3', true],
    ['x-fxtrainer-014', 'cy-3-4', 'choice', 'a', false], ['x-fxtrainer-017', 'cy-3-4', 'choice', 'a', false]], 'cd'.repeat(16), NOW - 2 * DAY);
  await receive(page, before);
  await receive(page, setEvents(MIXED));
  await go(page, 'skill/bc-u3-chain');
  await go(page, `summary/${SET}`);
  const moved = page.getByRole('region', { name: skillsText.moved }).getByRole('button');
  // Chain rule had three right answers and now two misses; Firewalls had two answers and now has a strength.
  await expect(moved).toHaveText([/^Chain rule.*Down to /, /Firewalls.*Now /]);
  await expect(page.getByText(skillsText.stillNew)).toBeVisible();
  // Done goes to where the set was opened.
  await button(page, skillsText.done).click();
  await expect(heading(page, 'Chain rule')).toBeFocused();

  await go(page, `summary/${SET}`);
  await button(page, 'Another 5 minutes').dblclick();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  expect((await records(page, 'set_start')).slice(2)).toEqual([expect.objectContaining({ mode: 'quick', minutes: 5, program: null, skills: [] })]);
  // Back does not lead to the end of the earlier set.
  await page.goBack();
  await expect(heading(page, 'Chain rule')).toBeFocused();
});

test('from 720 px, Tab goes through a skill and the end of a set in the order seen', async ({ page, appUrl }) => {
  await openHarness(page, appUrl, 'answers=600&days=60');
  await receive(page, setEvents(MIXED));
  /** The controls of the page in the order Tab reaches them from the heading. */
  const tabs = async (count: number) => {
    const names: (string | null)[] = [];
    for (let k = 0; k < count; k++) { await page.keyboard.press('Tab'); names.push(await page.evaluate(() => (document.activeElement!.getAttribute('aria-label') ?? document.activeElement!.className))); }
    return names;
  };
  for (const [width, height, first] of [[960, 540, true], [1440, 900, true], [412, 915, false]] as const) {
    await page.setViewportSize({ width, height });
    await go(page, 'start');
    await go(page, 'skill/bc-u3-chain');
    await expect(heading(page, 'Chain rule')).toBeFocused();
    const action = 'TrainerButton TrainerButton--primary', practise = button(page, skillsText.practise);
    expect(await tabs(3)).toEqual([skillsText.star, 'TrainerButton TrainerButton--quiet', first ? action : 'AnswerRow']);
    const above = async () => (await practise.boundingBox())!.y < (await page.locator('.AnswerRow').last().boundingBox())!.y;
    // On a phone the action floats over the list until the end of the page is reached.
    await page.locator('.TrainerPage').evaluate(element => { element.scrollTop = element.scrollHeight; });
    expect(await above()).toBe(first);
    await go(page, `summary/${SET}`);
    await expect(page.locator('.SummaryPage')).toBeVisible();
    await expect(page.getByRole('heading', { level: 1 })).toBeFocused();
    expect((await tabs(3))).toEqual(first ? [action, 'TrainerButton TrainerButton--quiet', 'SummaryRow'] : [trainerText.settings, 'SummaryRow', 'SummaryRow']);
  }
  // The star stands beside the name of the skill.
  await page.setViewportSize({ width: 1440, height: 900 });
  await go(page, 'skill/bc-u3-chain');
  const name = (await heading(page, 'Chain rule').boundingBox())!, star = (await button(page, skillsText.star).boundingBox())!;
  expect(star.x - name.x - name.width).toBeLessThan(24);
});

test('a skill is starred and starts its own set, and a write that fails says so', async ({ page, appUrl }) => {
  await openHarness(page, appUrl, 'answers=600&days=60');
  await go(page, 'skills');
  await page.getByRole('radio', { name: programNames.bc }).check();
  await row(page, 'Chain rule').click();
  await expect(heading(page, 'Chain rule')).toBeFocused();
  const star = button(page, skillsText.star), wasOn = await star.getAttribute('aria-pressed') === 'true';
  await page.evaluate(() => { window.progress!.failWrites = true; });
  await star.click();
  await expect(page.getByRole('status')).toContainText(skillsText.starFailed);
  await expect(star).toHaveAttribute('aria-pressed', String(wasOn));
  await page.evaluate(() => { window.progress!.failWrites = false; });
  await button(page, trainerText.tryAgain).click();
  await expect(star).toHaveAttribute('aria-pressed', String(!wasOn));
  await expect(page.getByRole('status')).toBeEmpty();
  expect((await records(page, 'prefs')).pop()).toMatchObject({ stars: { 'bc-u3-chain': !wasOn } });

  await button(page, skillsText.practise).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeFocused();
  expect((await records(page, 'set_start')).pop()).toMatchObject({ mode: 'skill', skills: ['bc-u3-chain'], minutes: 5 });
  await page.goBack();
  await expect(heading(page, 'Chain rule')).toBeFocused();
  await page.goBack();
  // The list is as it was left, also after a set.
  await expect(row(page, 'Chain rule')).toBeFocused();
  await expect(row(page, 'Chain rule')).toBeInViewport({ ratio: 1 });
  await expect(page.getByRole('radio', { name: programNames.bc })).toBeChecked();
  // Coming from another destination starts at its top.
  await go(page, 'start');
  await go(page, 'skills');
  await expect(heading(page, trainerText.skills)).toBeFocused();
  await go(page, 'skill/bc-u3-chain');
  // Its focus sheet opens from it, and leads back to it (#533).
  await button(page, skillsText.sheet).click();
  await expect(page.locator('.SheetPage')).toBeVisible();
  await page.goBack();
  await expect(heading(page, 'Chain rule')).toBeFocused();
});

for (const [timezoneId, today, yesterday] of [['Asia/Seoul', 2, 1], ['America/New_York', 1, 2], ['UTC', 1, 2]] as const) {
  test.describe(timezoneId, () => {
    test.use({ timezoneId });
    test('days are those of the learner, and a day without questions is empty', async ({ page, appUrl }) => {
      await openHarness(page, appUrl);
      // 14:59 and 15:01 on the 24th in UTC lie on both sides of midnight in Seoul.
      const at = (t: number, k: number): ReturnType<typeof setEvents>[number] => ({
        type: 'answer', t, set: SET, n: k, item: `cy-1-1-s0${k}`, rev: 1, skill: 'cy-1-1', d: 'm', kind: 'choice', given: 'a', ok: true, ms: 90_000, why: 'weak',
      });
      await receive(page, [at(Date.UTC(2026, 11, 24, 14, 59), 1), at(Date.UTC(2026, 11, 24, 15, 1), 2), at(NOW - 60_000, 3)]);
      await go(page, 'progress');
      const day = (name: string) => page.getByRole('row').filter({ has: page.getByRole('rowheader', { name, exact: true }) });
      await expect(day(skillsText.today).getByRole('cell').first()).toHaveText(String(today));
      await expect(day(skillsText.yesterday).getByRole('cell').first()).toHaveText(String(yesterday));
      const empty = day('Wed 23 Dec');
      await expect(empty.getByRole('cell')).toHaveText(['', '']);
      expect(await empty.evaluate(element => getComputedStyle(element).color)).toBe(await day(skillsText.today).evaluate(element => getComputedStyle(element).color));
      await go(page, 'skill/cy-1-1');
      await expect(page.locator('.AnswerRow__day')).toHaveText([...Array(today).fill(skillsText.today), ...Array(yesterday).fill(skillsText.yesterday)]);
    });
  });
}

test('records that arrive change the words and leave focus and scroll alone', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openHarness(page, appUrl, YEAR);
  const stand = () => page.evaluate(() => {
    const element = document.activeElement!, box = element.getBoundingClientRect();
    return { text: element.className + (element.querySelector('.SkillRow__title')?.textContent ?? ''), top: Math.round(box.top) };
  });
  const answers = (skill: string, ok: boolean, count: number, set: string, end = NOW - 5 * 60_000): ReturnType<typeof setEvents> => setEvents(
    Array.from({ length: count }, (_, k): Given => [`${skill}-s${40 + k}`, skill, 'choice', 'a', ok]), set.repeat(16), end);

  // The list: the row in use turns from what it was, and rows above and below it change too.
  await go(page, 'skills');
  const target = row(page, 'Chain rule');
  await target.scrollIntoViewIfNeeded();
  await target.focus();
  const before = await stand(), order = await page.locator('.SkillRow__title').allTextContents(), words = await target.locator('.SkillRow__band').textContent();
  await receive(page, [...answers('bc-u3-chain', words !== bandNames.solid, 12, 'a1'), ...answers('cy-3-4', false, 9, 'a2'), ...answers('sat-rw-c-01', true, 9, 'a3')]);
  await expect(target.locator('.SkillRow__band')).toHaveText(words === bandNames.solid ? bandNames.shaky : bandNames.solid);
  expect(await stand()).toEqual(before);
  expect(await page.locator('.SkillRow__title').allTextContents()).toEqual(order);
  // The next visit has the new order.
  await go(page, 'start');
  await go(page, 'skills');
  await expect(target).toBeVisible();
  expect(await page.locator('.SkillRow__title').allTextContents()).not.toEqual(order);

  // One skill: the last of the answers listed stays, with focus, where it is, although newer ones come in above it.
  await go(page, 'skill/bc-u3-chain');
  await page.setViewportSize({ width: 412, height: 500 });
  const last = page.locator('.AnswerRow').last();
  await last.scrollIntoViewIfNeeded();
  await last.focus();
  const old = await stand(), listed = await page.locator('.AnswerRow').count();
  await receive(page, answers('bc-u3-chain', false, 3, 'b1', NOW));
  await expect(page.locator('.AnswerRow')).toHaveCount(listed + 3);
  expect(await stand()).toEqual(old);

  // The days, scrolled to and with focus on the heading: the row in view stays.
  await page.setViewportSize({ width: 412, height: 600 });
  await go(page, 'progress');
  await expect(page.getByText(numbersText.mistakesLooking)).toHaveCount(0);
  await page.getByRole('row').filter({ hasText: skillsText.lastWeek }).evaluate(element => element.scrollIntoView({ block: 'center' }));
  const day = page.getByRole('row').filter({ hasText: skillsText.lastWeek }), top = await day.evaluate(element => element.getBoundingClientRect().top);
  const total = await page.locator('.ActivityBar').allTextContents();
  await receive(page, answers('cy-3-4', true, 5, 'b2'));
  await expect.poll(() => page.locator('.ActivityBar').allTextContents()).not.toEqual(total);
  expect(await day.evaluate(element => element.getBoundingClientRect().top)).toBeCloseTo(top, 0);
  await expect(heading(page, trainerText.progress)).toBeFocused();
});

test.describe('export', () => {
  // Here it is still the 24th.
  test.use({ timezoneId: 'Pacific/Pago_Pago' });
  test('the exported file gives a fresh browser build the same state', async ({ page, appUrl, browser }) => {
    test.setTimeout(90_000);
    await openHarness(page, appUrl, `${YEAR}&home`);
    await go(page, 'progress');
    const [download] = await Promise.all([page.waitForEvent('download'), button(page, skillsText.exportAction).click()]);
    expect(download.suggestedFilename()).toBe('trainer-log-2026-12-24.jsonl');
    await expect(page.getByText(skillsText.exportSent)).toBeVisible();
    const text = readFileSync(await download.path(), 'latin1');
    const state = await page.evaluate(() => window.progress!.state()), held = await page.evaluate(() => window.progress!.log.stored().length);

    const context = await browser.newContext({ timezoneId: 'UTC' });
    const fresh = await context.newPage();
    await openHarness(fresh, appUrl, 'web&home');
    expect(await fresh.evaluate(() => window.progress!.state())).not.toBe(state);
    expect(await fresh.evaluate(given => window.progress!.importText(given), text)).toEqual({ stored: held, bad: 0 });
    expect(await fresh.evaluate(() => window.progress!.state())).toBe(state);
    // It is on the device, not only on the screen.
    await fresh.reload();
    await expect(fresh.getByRole('heading', { level: 1 })).toBeVisible();
    expect(await fresh.evaluate(() => window.progress!.state())).toBe(state);
    await context.close();

    // The phone app has no exam Home around it, and no export.
    await openHarness(page, appUrl, YEAR);
    await go(page, 'progress');
    await expect(heading(page, trainerText.progress)).toBeVisible();
    await expect(button(page, skillsText.exportAction)).toHaveCount(0);
  });
});

test('the list opens quickly over 5,000 answers', async ({ page, appUrl }, testInfo) => {
  await openHarness(page, appUrl, YEAR);
  const times: number[] = [];
  for (let round = 0; round < 7; round++) {
    await go(page, 'start');
    times.push(await page.evaluate(() => new Promise<number>(done => {
      const from = performance.now();
      window.progress!.nav.go('skills');
      requestAnimationFrame(() => setTimeout(() => done(performance.now() - from)));
    })));
    await expect(page.locator('.SkillRow')).toHaveCount(128);
  }
  const sorted = [...times].sort((a, b) => a - b).map(Math.round);
  testInfo.annotations.push({ type: 'open-ms', description: `median ${sorted[3]}, all ${times.map(Math.round).join(' ')}` });
  console.log(`${testInfo.project.name}: Skills over 5,000 answers opens in ${sorted[3]} ms (median of ${times.map(Math.round).join(', ')})`);
  // Loose, because the host is shared; the measured time is in the report.
  expect(sorted[3]).toBeLessThan(1000);
});

test('works at 200% zoom, with forced colours and with reduced motion', async ({ page, appUrl, shot }) => {
  for (const [width, height, name] of [[480, 270, '960x540'], [720, 450, '1440x900'], [320, 458, '640x916']] as const) {
    await page.setViewportSize({ width, height });
    await openHarness(page, appUrl, `${YEAR}&home`);
    await receive(page, setEvents(MIXED));
    for (const place of ['skills', 'skill/cy-5-2', 'progress', `summary/${SET}`] as const) {
      await go(page, place);
      await expectFits(page);
      await shot(`zoom-200-${place.split('/')[0]}-${name}`, 'viewport');
    }
  }
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await page.setViewportSize({ width: 412, height: 915 });
  await openHarness(page, appUrl, YEAR);
  const [, first] = await receive(page, setEvents(MIXED));
  for (const place of ['skills', 'skill/bc-u3-chain', 'progress', `answer/${first}`] as const) {
    await go(page, place);
    await expectFits(page);
    await shot(`forced-colours-${place.split('/')[0]}`, 'viewport');
  }
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});
