import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-skills-boundary.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { chooseText, unitNames } from '../src/text/trainer-choose.ts';
import { setText } from '../src/text/trainer-set.ts';
import { startText } from '../src/text/trainer-start.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/** Choosing skills on a grid (#675), in the real host over the real log, learner model and picker. */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const compiled = join(appRoot, 'e2e/fixtures/trainer/compiled');
const INDEX = readFileSync(join(compiled, 'index.js'), 'utf8');
const PACKS = readdirSync(join(compiled, 'packs')).map(name => readFileSync(join(compiled, 'packs', name), 'utf8')).join('\n');
/** The fixture has questions for 12 skills. With these every one of the 128 can be chosen, as in a release. */
const FULL = `for (const { id } of APCY_DATA['trainer/index'].skills) APCY_DATA['trainer/index'].pools[id] ??= [{ id: id + '-s01', rev: 1, d: 'e', s: 60 }];
  APCY_DATA['trainer/index'].pools = Object.fromEntries(Object.entries(APCY_DATA['trainer/index'].pools).map(([id, pool]) => [id, pool.length ? pool : [{ id: id + '-s01', rev: 1, d: 'e', s: 60 }]]));`;
/** Longer than a question that has just come takes no press. */
const SETTLED = 450;
const YEAR = 'answers=2000&days=365';
const READING = ['Central Ideas and Details', 'Inferences', 'Command of Evidence', 'Words in Context', 'Text Structure and Purpose', 'Cross-Text Connections',
  'Rhetorical Synthesis', 'Transitions', 'Boundaries', 'Form, Structure, and Sense'];
const THREE = { 'Chain rule': 'bc-u3-chain', 'Protecting Networks: Firewalls': 'cy-3-4', 'Linear equations in one variable': 'sat-m-a-01' };

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-skills-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
  });
  harness = script.text;
});

async function open(page: Page, appUrl: string, options = '', full = true) {
  await page.addInitScript(`${INDEX}\n${PACKS}\n${full ? FULL : ''}`);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?${options}`);
  await page.waitForFunction(() => window.progress);
  await go(page, 'choose');
  await expect(heading(page)).toBeFocused();
  await page.evaluate(() => document.fonts.ready);
}
const go = (page: Page, place: Parameters<NonNullable<Window['progress']>['nav']['go']>[0]) => page.evaluate(to => window.progress!.nav.go(to), place);
const heading = (page: Page, name: string = chooseText.title) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const tile = (page: Page, title: string) => page.getByRole('checkbox', { name: new RegExp(`^${title.replace(/[()]/g, '\\$&')}, (?:Shaky|Building|Solid|New)(?:, Due)?$`) });
const whole = (page: Page, name: string) => page.getByRole('checkbox', { name: fill(chooseText.allOf, { name }), exact: true });
const practise = (page: Page, count: number) => button(page, count === 1 ? chooseText.goOne : fill(chooseText.go, { count }));
const search = (page: Page) => page.getByRole('searchbox', { name: chooseText.search });
const SIX = `Unit 6: ${unitNames['bc-u6']}`;
const starts = (page: Page) => page.evaluate(() => window.progress!.log.lines().filter(({ type }) => type === 'set_start').map(({ raw }) => JSON.parse(raw)));
const ticked = (page: Page) => page.locator('.SkillTile:has(:checked) .SkillTile__title').allTextContents();

/** Nothing leaves the window sideways, no name is cut off or covered, and every control is at least 40 px. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  expect(await page.evaluate(() => {
    const out = (selector: string, bad: (box: DOMRect, element: Element) => boolean) =>
      [...document.querySelectorAll(selector)].filter(element => element.checkVisibility() && bad(element.getBoundingClientRect(), element)).map(element => element.textContent);
    return {
      wide: out('.Trainer *:not(.ChoosePage__said, legend)', (box, element) => box.right > innerWidth + 0.5 || element.scrollWidth > element.clientWidth + 1 && element.clientWidth > 0),
      small: out('.Trainer button, .Trainer label:has(input)', box => box.width < 40 || box.height < 40),
      // The number on a program's corner stays above the letters of its name, which fill the middle half of the line.
      numbered: out('.ProgramFilter__count', (box, element) => { const name = element.previousElementSibling!.getBoundingClientRect(); return box.bottom > name.top + name.height / 4 + 0.5; }),
      covered: out('.SkillTile__title', (box, element) => {
        const { bottom } = box, tile = element.parentElement!;
        return bottom > tile.querySelector('.ChooseBox')!.getBoundingClientRect().top + 0.5 || bottom > tile.querySelector('.SkillTile__state')!.getBoundingClientRect().top + 0.5;
      }),
    };
  })).toEqual({ wide: [], small: [], numbered: [], covered: [] });
}

for (const [width, height] of [[412, 915], [360, 640], [320, 640], [1440, 900], [800, 412]] as const) for (const text of [100, 200])
  test(`every skill can be read and chosen at ${width}x${height}, text ${text} %`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    const enlarge = () => page.evaluate(size => { document.documentElement.style.fontSize = `${size}%`; }, text);
    const keep = async (name: string) => { await expectFits(page); await shot(`${name}-${width}x${height}-${text}`, 'viewport'); };

    await open(page, appUrl, `${YEAR}&programs=sat-rw`);
    await enlarge();
    await expect(page.locator('.SkillTile__title')).toHaveText(READING);
    if (text === 100) expect(await page.locator('.ChooseGrid').first().evaluate(grid => getComputedStyle(grid).gridTemplateColumns.split(' ').length)).toBe({ 412: 2, 360: 2, 320: 1, 1440: 4, 800: 3 }[width]);
    await keep('reading');
    for (const title of ['Words in Context', 'Transitions', 'Boundaries']) await tile(page, title).check();
    await practise(page, 3).scrollIntoViewIfNeeded();
    await expect(practise(page, 3)).toBeInViewport({ ratio: 1 });
    await keep('reading-three');

    await open(page, appUrl, YEAR);
    await enlarge();
    // The three of before are remembered, and the filter begins at their program.
    await expect(practise(page, 3)).toBeVisible();
    await button(page, chooseText.all).click();
    await page.getByRole('radio', { name: skillsText.allPrograms, exact: true }).check();
    await expect(page.locator('.SkillTile')).toHaveCount(128);
    await page.evaluate(() => scrollTo(0, 0));
    expect(await button(page, chooseText.goAll).evaluate(element => element.getBoundingClientRect().bottom), 'the buttons are there without scrolling').toBeLessThanOrEqual(height);
    await keep('all');
    await page.getByRole('radio', { name: programNames.bc }).check();
    await expect(page.locator('.SkillTile')).toHaveCount(74);
    await expect(page.locator('.ChoosePage h3')).toHaveText(Object.values(unitNames).map((name, k) => `Unit ${k + 1}: ${name}`));
    await page.getByRole('heading', { name: SIX }).evaluate(element => element.scrollIntoView({ block: 'center' }));
    await whole(page, SIX).check();
    await keep('calculus');
    // The number of a program stands on its button, and the search is over them all.
    await page.evaluate(() => { document.querySelector('.TrainerPage')!.scrollTo(0, 0); scrollTo(0, 0); });
    await keep('counts');
    await search(page).fill('series');
    await expect(page.locator('.SkillTile').first()).toBeVisible();
    await keep('search');
    await search(page).fill('quadrangle');
    await expect(page.getByText(fill(chooseText.noMatch, { query: 'quadrangle' }))).toBeVisible();
    await keep('search-nothing');
    await go(page, 'skills');
    await enlarge();
    await expect(button(page, chooseText.title)).toBeVisible();
    await expectNoHorizontalOverflow(page);
    await shot(`door-${width}x${height}-${text}`, 'viewport');
  });

test('three skills chosen: twenty questions are of these three and change between them', async ({ page, appUrl }) => {
  test.setTimeout(90_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await open(page, appUrl, '', false);
  for (const title of Object.keys(THREE)) await tile(page, title).check();
  await page.evaluate(() => { window.progress!.slowWrites = new Promise(done => { setTimeout(done, 600); }); });
  await practise(page, 3).dblclick();
  await page.waitForTimeout(200);
  await expect(page.locator('.TrainerPage__notice'), 'the second press is no failure').toBeEmpty();
  for (let n = 1; n <= 20; n++) {
    await expect(heading(page, fill(setText.question, { n }))).toBeVisible();
    // A page that has just changed takes no press for a moment.
    await page.waitForTimeout(SETTLED);
    await button(page, setText.dontKnow).click();
    await expect(button(page, setText.next)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    if (n < 20) await button(page, setText.next).click();
  }
  const asked: string[] = await page.evaluate(() => window.progress!.log.lines().filter(({ type }) => type === 'answer').map(({ raw }) => JSON.parse(raw).skill));
  expect(asked).toHaveLength(20);
  expect(new Set(asked)).toEqual(new Set(Object.values(THREE)));
  // Twice in a row at most, for as long as another of the three has a question that was not asked today.
  const { pools: all } = runInNewContext(`${INDEX}; self.APCY_DATA['trainer/index']`, { self: {} }) as { pools: Record<string, unknown[]> };
  const pools = Object.fromEntries(Object.values(THREE).map(id => [id, all[id].length]));
  const left = (skill: string, before: number) => pools[skill] - asked.slice(0, before).filter(id => id === skill).length;
  expect(asked.filter((skill, i) => skill === asked[i - 1] && skill === asked[i - 2] && Object.keys(pools).some(other => other !== skill && left(other, i) > 0)), asked.join(' ')).toEqual([]);
  expect(asked.slice(0, 15).filter((skill, i) => skill === asked[i - 1] && skill === asked[i - 2])).toEqual([]);
  // One set, although the button was pressed twice, in the mode that Start uses.
  expect(await starts(page)).toEqual([expect.objectContaining({ mode: 'quick', minutes: 5, program: null, skills: ['cy-3-4', 'bc-u3-chain', 'sat-m-a-01'] })]);
});

test('the choice is there after a restart, with or without a set, and All skills ends it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await open(page, appUrl, 'web', false);
  await expect(button(page, chooseText.all)).toHaveAttribute('aria-pressed', 'true');
  await expect(button(page, chooseText.goAll)).toBeVisible();
  await tile(page, 'Chain rule').check();
  await tile(page, 'Words in Context').check();
  await expect(button(page, chooseText.all)).toHaveAttribute('aria-pressed', 'false');
  // Left without a set.
  await button(page, skillsText.back).click();
  await expect(heading(page, trainerText.area)).toBeVisible();
  expect(await starts(page)).toEqual([]);
  await open(page, appUrl, 'web', false);
  expect(await ticked(page)).toEqual(['Chain rule', 'Words in Context']);

  // Begun, and what this device kept is gone: the log alone has it.
  await practise(page, 2).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  await page.evaluate(() => localStorage.removeItem('apcy:trainer-choice'));
  await open(page, appUrl, 'web', false);
  expect(await ticked(page)).toEqual(['Chain rule', 'Words in Context']);

  await button(page, chooseText.all).click();
  await expect(page.getByRole('checkbox', { checked: true })).toHaveCount(0);
  await expect(button(page, chooseText.goAll)).toBeVisible();
  await open(page, appUrl, 'web', false);
  await expect(page.getByRole('checkbox', { checked: true })).toHaveCount(0);
  await button(page, chooseText.goAll).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  expect((await starts(page)).map(({ mode, program, skills }) => ({ mode, program, skills }))).toEqual([
    { mode: 'quick', program: null, skills: ['bc-u3-chain', 'sat-rw-c-01'] }, { mode: 'quick', program: null, skills: [] },
  ]);
});

test('what another device chose last is chosen here, and the practice of one skill changes nothing', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await tile(page, 'Chain rule').check();
  await go(page, 'start');
  const receive = (mode: 'quick' | 'skill', set: string, later: number, program: 'sat-math' | null, skills: string[]) => page.evaluate(event =>
    window.progress!.receive([{ ...event, type: 'set_start', t: window.progress!.now + event.later, minutes: 5 }].map(({ later: _, ...rest }) => rest) as never), { mode, set, later, program, skills });
  await receive('skill', 'a'.repeat(32), 1000, null, ['cy-1-1']);
  await go(page, 'choose');
  expect(await ticked(page)).toEqual(['Chain rule']);
  await go(page, 'start');
  await receive('quick', 'b'.repeat(32), 2000, 'sat-math', []);
  await go(page, 'choose');
  await expect(page.getByRole('radio', { name: programNames['sat-math'] })).toBeChecked();
  await expect(whole(page, programNames['sat-math'])).toBeChecked();
  await expect(practise(page, 20)).toBeVisible();
});

test('a unit or a program is one tap, and a whole program is remembered as that', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await open(page, appUrl);
  const unit = whole(page, 'Expression of Ideas');
  await page.getByRole('radio', { name: programNames['sat-rw'] }).check();
  await expect(page.locator('.SkillTile')).toHaveCount(10);
  await tile(page, 'Transitions').check();
  await expect(unit).toHaveJSProperty('indeterminate', true);
  await expect(whole(page, programNames['sat-rw'])).toHaveJSProperty('indeterminate', true);
  await unit.click();
  await expect(unit).toBeChecked();
  await expect(practise(page, 2)).toBeVisible();
  await unit.click();
  await expect(unit).not.toBeChecked();
  await expect(unit).toHaveJSProperty('indeterminate', false);
  await expect(button(page, chooseText.goAll)).toBeVisible();

  await whole(page, programNames['sat-rw']).check();
  await expect(practise(page, 10)).toBeVisible();
  // The filter is for looking: what is chosen stays when another program is shown.
  await page.getByRole('radio', { name: programNames.cy }).check();
  await expect(practise(page, 10)).toBeVisible();
  await expect(page.getByRole('checkbox', { checked: true })).toHaveCount(0);
  await practise(page, 10).click();
  await expect.poll(() => starts(page)).toEqual([expect.objectContaining({ mode: 'quick', program: 'sat-rw', skills: [] })]);
});

test('the tiles are check boxes with name, strength and unit, and the keyboard is enough', async ({ page, appUrl, browserName }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await open(page, appUrl, `${YEAR}&programs=sat-rw`);
  const group = page.getByRole('group', { name: 'Craft and Structure', exact: true });
  await expect(group.getByRole('checkbox')).toHaveCount(4);
  await expect(group.getByRole('checkbox').nth(1)).toHaveAccessibleName(/^Words in Context, (?:Shaky|Building|Solid|New)/);
  // Read once: what is seen on a tile is in the name of its box already.
  await expect(group).toMatchAriaSnapshot(`
    - group "Craft and Structure":
      - /children: equal
      - heading "Craft and Structure"
      - checkbox /All of/
      - checkbox /Words in Context/
      - checkbox /Text Structure/
      - checkbox /Cross-Text/
  `);
  // The word of the strength is on the tile, too, beside a shape of its own.
  for (const words of await page.locator('.SkillTile__state > span').allTextContents()) expect(words).toMatch(/^(?:Shaky|Building|Solid|New)$/);
  await expect(page.locator('.SkillTile .BandMark')).toHaveCount(10);

  // After the buttons come the first unit and its tiles, one by one. WebKit on a Mac skips buttons, so only its check boxes are counted on.
  await button(page, chooseText.all).focus();
  const names: string[] = [];
  for (let k = 0; k < 14; k++) {
    await page.keyboard.press('Tab');
    names.push(await page.evaluate(() => document.activeElement!.getAttribute('aria-label')!.split(',')[0]));
    const seen = await page.evaluate(() => {
      const box = document.activeElement!.closest('.SkillTile, .ChooseHead')!.getBoundingClientRect();
      const top = document.querySelector('.TrainerPage__header')!.getBoundingClientRect().bottom, bottom = document.querySelector('.TrainerPage')!.getBoundingClientRect().bottom;
      return box.top >= top - 1 && box.bottom <= bottom + 1;
    });
    expect(seen, `${names[k]} is in view under the heading in ${browserName}`).toBe(true);
  }
  expect(names).toEqual(['All of Information and Ideas', 'Central Ideas and Details', 'Inferences', 'Command of Evidence', 'All of Craft and Structure', 'Words in Context', 'Text Structure and Purpose',
    'Cross-Text Connections', 'All of Expression of Ideas', 'Rhetorical Synthesis', 'Transitions', 'All of Standard English Conventions', 'Boundaries', 'Form']);
  await page.keyboard.press('Space');
  await expect(tile(page, 'Form, Structure, and Sense')).toBeChecked();
  await expect(page.locator('.ChoosePage__said')).toHaveText(chooseText.oneChosen);
  // Told by the tick, not by the colour alone.
  await expect(page.locator('.SkillTile:has(:checked) .Icon--check')).toHaveCount(1);
  await expect(page.locator('.SkillTile:not(:has(:checked)) .Icon--check')).toHaveCount(0);
  await expect(page.locator('.SkillTile:has(:focus-visible)')).toHaveCSS('outline-style', 'solid');
  await practise(page, 1).focus();
  await page.keyboard.press('Enter');
  await expect.poll(() => starts(page).then(all => all[all.length - 1])).toMatchObject({ mode: 'quick', skills: ['sat-rw-s-02'] });
});

test('Skills has the door, and the way back is where one came from', async ({ page, appUrl }) => {
  await open(page, appUrl, '', false);
  await go(page, 'skills');
  await button(page, chooseText.title).click();
  await expect(heading(page)).toBeFocused();
  await page.goBack();
  await expect(heading(page, trainerText.skills)).toBeFocused();

  // A set ends where the grid was opened, not on it.
  await button(page, chooseText.title).click();
  await tile(page, 'Chain rule').check();
  await practise(page, 1).click();
  const question = heading(page, fill(setText.question, { n: 1 }));
  await expect(question).toBeFocused();
  // Opened from a question, it leads back to it.
  await go(page, 'choose');
  await page.goBack();
  await expect(question).toBeFocused();
  await page.goBack();
  await expect(heading(page, trainerText.skills)).toBeFocused();
});

test('a set that cannot be saved says so and can be tried again, and with no program on there is nothing to choose', async ({ page, appUrl }) => {
  await open(page, appUrl, '', false);
  await tile(page, 'Chain rule').check();
  await page.evaluate(() => { window.progress!.failWrites = true; });
  await practise(page, 1).click();
  await expect(page.getByRole('status').first()).toContainText(skillsText.startFailed);
  await expect(tile(page, 'Chain rule')).toBeChecked();
  await page.evaluate(() => { window.progress!.failWrites = false; });
  await button(page, trainerText.tryAgain).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();

  await open(page, appUrl, 'programs=', false);
  await expect(page.getByText(startText.noProgram)).toBeVisible();
  await button(page, startText.openSettings).click();
  await expect(heading(page, trainerText.settings)).toBeFocused();
});

test('the filter says how many are chosen in each program, and moves nothing when it does', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await open(page, appUrl);
  const option = (program: keyof typeof programNames, count: number) => page.getByRole('radio', { name: fill(chooseText.chosenIn, { program: programNames[program], count }), exact: true });
  await page.getByRole('radio', { name: programNames['sat-rw'] }).check();
  const place = () => tile(page, 'Boundaries').evaluate(element => element.getBoundingClientRect().top + document.querySelector('.TrainerPage')!.scrollTop + scrollY);
  const before = await place();
  await tile(page, 'Boundaries').check();
  await expect(option('sat-rw', 1)).toBeChecked();
  expect(await place()).toBe(before);
  await page.getByRole('radio', { name: programNames.bc }).check();
  await expect(practise(page, 1)).toBeVisible();
  await tile(page, 'Chain rule').check();
  await tile(page, 'Substitution').check();
  await expect(option('bc', 2)).toBeChecked();
  await expect(page.locator('.ProgramFilter__count')).toHaveText(['2', '1']);
  await option('sat-rw', 1).check();
  await expect(tile(page, 'Boundaries')).toBeChecked();
  await button(page, chooseText.all).click();
  await expect(page.locator('.ProgramFilter__count')).toHaveCount(0);
});

test('a skill is found by its name or its unit, in every program, and the choice stays meanwhile', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await open(page, appUrl);
  await page.getByRole('radio', { name: programNames['sat-rw'] }).check();
  await tile(page, 'Boundaries').check();
  await search(page).fill('chain');
  await expect(page.locator('.SkillTile__title')).toHaveText(['Chain rule']);
  await expect(page.getByText(fill(chooseText.found, { count: 1 }), { exact: true })).toBeVisible();
  // Only a part of the unit is in view, so there is no box for all of it.
  await expect(page.getByRole('checkbox')).toHaveCount(1);
  await tile(page, 'Chain rule').check();
  await expect(practise(page, 2)).toBeVisible();
  // Enter in the search ends typing and begins nothing.
  await search(page).press('Enter');
  await expect(heading(page)).toBeVisible();

  await search(page).fill('integration accumulation');
  await expect(whole(page, SIX)).toBeVisible();
  await expect(page.locator('.SkillTile')).toHaveCount(10);
  await search(page).fill('quadrangle');
  await expect(page.getByText(fill(chooseText.noMatch, { query: 'quadrangle' }))).toBeVisible();
  await expect(page.locator('.SkillTile')).toHaveCount(0);
  await expect(practise(page, 2)).toBeVisible();
  await search(page).press('Escape');
  await expect(search(page)).toHaveValue('');
  expect(await ticked(page)).toEqual(['Boundaries']);
  expect(await starts(page)).toEqual([]);
  await practise(page, 2).click();
  await expect.poll(() => starts(page)).toEqual([expect.objectContaining({ mode: 'quick', skills: ['bc-u3-chain', 'sat-rw-s-01'] })]);
});

test('Enter on a tile begins, and on the filter it does not', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByRole('radio', { name: programNames.bc }).focus();
  await page.keyboard.press('Space');
  await page.keyboard.press('Enter');
  await expect(heading(page)).toBeVisible();
  await tile(page, 'Chain rule').focus();
  await page.keyboard.press('Space');
  await expect(tile(page, 'Chain rule')).toBeChecked();
  await page.keyboard.press('Enter');
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  expect(await starts(page)).toEqual([expect.objectContaining({ mode: 'quick', skills: ['bc-u3-chain'] })]);
});
