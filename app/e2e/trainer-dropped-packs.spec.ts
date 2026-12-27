import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import { settle } from './support/trainer-page.ts';
import './support/trainer-dropped-boundary.ts';
import { droppedItem, droppedPack } from '../src/testing/dropped-pack.ts';
import { trainerText } from '../src/text/trainer.ts';
import { packsText } from '../src/text/trainer-packs.ts';
import { setText } from '../src/text/trainer-set.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncStates, syncText } from '../src/text/trainer-sync.ts';

/**
 * Dropped packs (#539). The harness opens the Trainer as the app does, over the built bank, the real log and the real
 * sync pass; only the private store and the sync folder are fakes. All packs here are made up.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const SIZES = [[360, 800], [412, 915], [960, 540], [1440, 900]] as const;

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-dropped-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
  });
  harness = script.text;
});

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const body = (page: Page) => page.locator('.TrainerPage__body');
const row = (page: Page) => page.locator('.SettingsRow button', { hasText: packsText.title });
const json = (value: unknown) => JSON.stringify(value);

async function start(page: Page, appUrl: string, folder: Record<string, string>, options = '') {
  await page.addInitScript(files => { window.FOLDER = files; }, folder);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}${options}`);
  await expect(page.locator('html')).toHaveAttribute('data-ready', 'yes');
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
/**
 * What the policy refused, with a picture in the middle. To hide the caret a screenshot adds a style sheet, which
 * WebKit refuses and reports; only what the picture itself added is left out.
 */
async function watchPolicy(page: Page, shot: (name: string, target: 'viewport') => Promise<string>) {
  const violations = await recordCspViolations(page);
  let foreign = 0;
  const refused = async () => (await violations()).slice(foreign);
  const picture = async (name: string) => {
    expect(await refused()).toEqual([]);
    await shot(name, 'viewport');
    foreign = (await violations()).length;
  };
  return { refused, picture };
}
const goTo = async (page: Page, place: 'start' | 'settings' | 'packs') => {
  await page.evaluate(to => window.dropped!.nav.go(to), place);
};
/** The screen takes a second press within a moment of a new page for a slip, so wait that out. */
async function press(page: Page, name: string) {
  await settle(page);
  await button(page, name).click();
}
const pass = (page: Page) => page.evaluate(() => window.dropped!.pass());
const drop = async (page: Page, name: string, text: string) => {
  await page.evaluate(([file, content]) => { window.dropped!.files.set(`packs/${file}.json`, content); }, [name, text]);
  await pass(page);
};
const ask = async (page: Page, ...items: [string, string][]) => {
  expect(await page.evaluate(steps => window.dropped!.ask(steps), items.map(([id, skill]) => ({ ask: id, skill })))).toBe(true);
};

/** Nothing leaves the window sideways, and every control is at least 40 px. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  const problems = await page.evaluate(() => {
    const wide = [...document.querySelectorAll('.TrainerPacks, .TrainerPacks *, .TrainerSettings *')].filter(element => {
      const box = element.getBoundingClientRect(), style = getComputedStyle(element);
      return style.clipPath === 'none' && box.width > 0 && (box.left < -0.5 || box.right > innerWidth + 0.5);
    });
    const small = [...document.querySelectorAll('.TrainerPacks button, .SettingsRow button')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 40 || box.height < 40);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  });
  expect(problems).toEqual({ wide: [], small: [] });
}

/** The page as it stands, at every size, light and dark; a long one also at its end. */
async function shots(page: Page, shot: (name: string, target?: 'viewport') => Promise<string>, name: string) {
  for (const scheme of ['light', 'dark'] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    for (const [width, height] of SIZES) {
      await page.setViewportSize({ width, height });
      await expectFits(page);
      const scroller = page.locator('.TrainerPage');
      await scroller.evaluate(element => element.scrollTo(0, 0));
      await shot(`${name}-${scheme}-${width}x${height}`, 'viewport');
      if (await scroller.evaluate(element => { element.scrollTo(0, element.scrollHeight); return element.scrollTop > 0; }))
        await shot(`${name}-end-${scheme}-${width}x${height}`, 'viewport');
    }
  }
  await page.emulateMedia({ colorScheme: 'light' });
}

const MINE = droppedPack('mine', [droppedItem('mine', 1), droppedItem('mine', 2)]);

test('a pack is loaded and another refused, its questions are marked, and it can go while one is on screen', async ({ page, appUrl, shot }) => {
  const { refused, picture } = await watchPolicy(page, shot);
  await start(page, appUrl, { 'packs/mine.json': json(MINE), 'packs/broken.json': '{"format": 1,,}' });
  await goTo(page, 'settings');
  await expect(row(page)).toContainText('1 not loaded');
  await row(page).click();
  await expect(heading(page, packsText.title)).toBeFocused();
  await expect(body(page).getByRole('listitem')).toHaveText([
    /^Folderpacks/, `broken.json${packsText.cutShort}`, 'mine.json2 questions']);

  // A file that is still arriving is listed as such, and is loaded once it is whole.
  const late = json(droppedPack('late'));
  await drop(page, 'late', late.slice(0, late.length / 2));
  await drop(page, 'other', json(droppedPack('other')));
  await expect(body(page)).toContainText('other.json');
  await expect(page.getByRole('region', { name: packsText.arriving })).toContainText('late.json');
  await drop(page, 'late', late);
  await expect(body(page)).toContainText('late.json1 question');

  await ask(page, ['x-mine-001', 'cy-1-1'], ['x-mine-002', 'cy-1-1']);
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
  await expect(body(page).locator('.TrainerSet__extra')).toHaveText(packsText.extra);
  await picture('question-extra');
  await page.setViewportSize({ width: 412, height: 915 });
  await picture('question-extra-phone');
  await page.setViewportSize({ width: 1440, height: 900 });

  await page.evaluate(() => window.dropped!.files.delete('packs/mine.json'));
  await pass(page);
  await page.locator('[data-option="a"]').click();
  await press(page, setText.check);
  await expect(body(page)).toContainText('This is the one that was asked for.');
  await expect.poll(() => page.evaluate(() => window.dropped!.lines('answer'))).toMatchObject([{ item: 'x-mine-001', skill: 'cy-1-1', d: 'm', ok: true }]);
  // The second question asked for went with its pack, so the set goes on with what is left.
  await press(page, setText.next);
  await expect.poll(() => page.evaluate(() => window.dropped!.view())).toMatchObject({ phase: 'question', pick: { item: expect.not.stringMatching(/^x-mine-/) } });
  await expect(body(page).getByRole('radiogroup').or(body(page).getByRole('textbox'))).toBeVisible();
  expect(await refused()).toEqual([]);
});

const HOSTILE = [
  '<img src=x onerror="window.pwned=1">', '</script><script>window.pwned=2</script>', '<svg onload="window.pwned=3"></svg>',
  '<a href="javascript:window.pwned=4">press</a>', '{{constructor.constructor("window.pwned=5")()}} &amp; &lt;b&gt;',
] as const;
const [IMG, SCRIPT, SVG, LINK, TEMPLATE] = HOSTILE;
const paragraph = (text: unknown) => ({ type: 'paragraph', text });

/** A cy question with every block it may hold, each string of them hostile. */
const CY = droppedItem('sinks', 1, 'cy-1-1', {
  passage: [paragraph([{ em: IMG }, { code: SCRIPT }, LINK])],
  stem: [
    paragraph(IMG),
    { type: 'code', text: SCRIPT },
    { type: 'table', caption: SVG, columns: [LINK, IMG], rows: [[SCRIPT, TEMPLATE]] },
    { type: 'log', caption: IMG, rows: [{ n: 1, text: SCRIPT }] },
    { type: 'list', style: 'unordered', items: [SVG] },
    { type: 'message', headers: [{ name: IMG, value: SCRIPT }], body: [paragraph(SVG)] },
    { type: 'excerpt', title: LINK, body: [paragraph(TEMPLATE)] },
  ],
  answer: {
    kind: 'choice', order: 'fixed',
    options: (['a', 'b', 'c', 'd'] as const).map((id, i) => ({ id, correct: i === 0, content: [paragraph(`${HOSTILE[i]} ${id}`)], feedback: `Feedback ${HOSTILE[i + 1]}` })),
  },
  explanation: [paragraph(TEMPLATE), paragraph(IMG)],
});
/** The other block set, with TeX, a diagram and a typed answer. */
const SAT = droppedItem('sinks', 2, 'sat-rw-i-01', {
  stem: [
    paragraph(IMG),
    { type: 'math-inline', tex: '\\text{<img src=x onerror=1>}', alt: SCRIPT },
    paragraph('Then \\(\\text{<svg onload=1>}\\) here.'),
    { type: 'table', columns: [SVG], rows: [[LINK]], alt: TEMPLATE },
    { type: 'diagram', kind: 'flow', alt: IMG, data: { nodes: [{ id: 'a', label: SCRIPT }, { id: 'b', label: SVG }], edges: [{ from: 'a', to: 'b' }] } },
  ],
  answer: { kind: 'short', accept: ['yes'], normalize: 'case', format: IMG, keyboard: 'text', near: [{ value: 'no', feedback: SCRIPT }] },
  explanation: [paragraph(LINK)],
});
const NUMBER = droppedItem('sinks', 3, 'sat-rw-i-01', {
  answer: { kind: 'numeric', accept: ['3'], tolerance: null, entry: 'plain', unit: SVG, near: [{ value: '4', feedback: LINK }] },
});

/** No element or handler that a string of a pack could have made. */
async function expectText(page: Page, ...shown: string[]) {
  for (const words of shown) await expect(page.locator('.Trainer')).toContainText(words);
  expect(await page.evaluate(() => ({
    ran: (window as unknown as { pwned?: number }).pwned ?? null,
    made: [...document.querySelectorAll('.Trainer :is(img, script, iframe, object, embed, style, a[href], svg[onload]), [onerror], [onload], [onclick]')]
      .map(element => element.outerHTML.slice(0, 80)),
  }))).toEqual({ ran: null, made: [] });
}

test('markup and script in every string of a pack are shown as text', async ({ page, appUrl, shot }) => {
  const { refused, picture } = await watchPolicy(page, shot);
  await start(page, appUrl, {
    'packs/sinks.json': json(droppedPack('sinks', [CY, SAT, NUMBER])),
    // Its own words come back in the reason for refusing it.
    'packs/skill.json': json(droppedPack('skill', [droppedItem('skill', 1, IMG)])),
    'packs/key.json': `{${json(SCRIPT)}: 1, ${json(SCRIPT)}: 2}`,
    'packs/name.json': json(droppedPack(SVG)),
  });
  await goTo(page, 'packs');
  await expect(body(page)).toContainText('sinks.json3 questions');
  await expectText(page, IMG, SCRIPT, SVG);

  await ask(page, ['x-sinks-001', 'cy-1-1'], ['x-sinks-002', 'sat-rw-i-01'], ['x-sinks-003', 'sat-rw-i-01']);
  await expect(page.locator('[data-option="b"]')).toBeVisible();
  await expectText(page, IMG, SCRIPT, SVG, LINK, TEMPLATE);
  await picture('sinks-cy');
  await page.locator('[data-option="b"]').click();
  await press(page, setText.check);
  await expect(body(page)).toContainText(`Feedback ${SVG}`);
  await expectText(page, TEMPLATE, IMG);
  await press(page, setText.next);

  await expect(body(page).getByRole('textbox')).toBeVisible();
  await expectText(page, IMG, SVG, LINK);
  await body(page).getByRole('textbox').fill('no');
  await press(page, setText.check);
  await expectText(page, SCRIPT, LINK);
  await press(page, setText.next);

  await expectText(page, SVG);
  await body(page).getByRole('textbox').fill('4');
  await press(page, setText.check);
  await expectText(page, LINK);
  expect(await refused()).toEqual([]);
});

test('Settings lists the packs when there are none, some, refused ones and more than twenty', async ({ page, appUrl, shot }) => {
  const long = 'x-'.repeat(40);
  await start(page, appUrl, {}, '?state=off');
  await goTo(page, 'packs');
  await expect(button(page, packsText.setUp)).toBeVisible();
  await shots(page, shot, 'packs-no-folder');

  await start(page, appUrl, {});
  await goTo(page, 'packs');
  await expect(body(page)).toContainText(packsText.none);
  await shots(page, shot, 'packs-none');

  await drop(page, 'mine', json(MINE));
  await drop(page, 'loops', json(droppedPack('loops')));
  await expect(page.getByRole('region', { name: packsText.loaded }).getByRole('listitem')).toHaveCount(2);
  await shots(page, shot, 'packs-loaded');

  // Written long enough ago that it is not taken to be still arriving.
  await page.evaluate(() => window.dropped!.old('packs/broken.json', '{\n  "format": 1,\n  oops\n}'));
  await pass(page);
  await drop(page, 'picture', json(droppedPack('picture', [droppedItem('picture', 1, 'cy-1-1', { stem: [{ type: 'figure', src: 'figures/a.svg', alt: 'a' }] })])));
  await drop(page, 'stranger', json(droppedPack('stranger', [droppedItem('stranger', 1, `cy-${long}`)])));
  await drop(page, 'huge', ' '.repeat(1_000_001));
  await expect(body(page).locator('.TrainerPacks__refused')).toHaveCount(4);
  await shots(page, shot, 'packs-refused');
  await goTo(page, 'settings');
  await expect(row(page)).toContainText('4 not loaded');
  await shots(page, shot, 'packs-settings-row');

  await goTo(page, 'packs');
  // Twenty load, in the order of their names. `stranger` comes after the sets, so it is one too many as well.
  for (let n = 1; n <= 21; n++) await drop(page, `set${String(n).padStart(2, '0')}`, json(droppedPack(`set${String(n).padStart(2, '0')}`)));
  await expect(body(page).locator('.TrainerPacks__refused', { hasText: packsText.overCount })).toHaveCount(4);
  await shots(page, shot, 'packs-many');
});

/** The two sizes at which the states of the review of #539 are looked at. The app is light only. */
async function pictures(page: Page, shot: (name: string, target?: 'viewport') => Promise<string>, name: string) {
  for (const [width, height] of [[412, 915], [960, 540]] as const) {
    await page.setViewportSize({ width, height });
    await expectFits(page);
    await shot(`${name}-${width}x${height}`, 'viewport');
  }
}

test('a folder that cannot be read is said to be so, not to hold no packs', async ({ page, appUrl, shot }) => {
  await start(page, appUrl, {}, '?state=missing');
  await goTo(page, 'settings');
  await expect(row(page)).toContainText(syncStates.missing.short);
  await row(page).click();
  await expect(body(page)).toContainText(syncStates.missing.words);
  await expect(body(page)).not.toContainText(packsText.none);
  await pictures(page, shot, 'packs-folder-missing');
  await button(page, packsText.openSync).click();
  await expect(heading(page, syncText.title)).toBeFocused();
  await expect(page.locator('.Trainer')).toContainText(syncStates.missing.words);
});

test('Continue says that the pack of the question has not loaded, and puts the question back once it has', async ({ page, appUrl, shot }) => {
  const mine = json(MINE);
  await start(page, appUrl, { 'packs/mine.json': mine });
  await expect.poll(() => page.evaluate(() => window.dropped!.files.size)).toBeGreaterThan(1);
  await ask(page, ['x-mine-001', 'cy-1-1']);
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
  await page.evaluate(() => { window.dropped!.files.delete('packs/mine.json'); return window.dropped!.restart(); });
  const resume = page.getByRole('button', { name: new RegExp(`^${startText.resume}`) });
  await resume.click();
  await expect(page.getByText(startText.packMissing)).toBeVisible();
  await expect(resume).toBeVisible();
  await pictures(page, shot, 'start-pack-missing');

  await page.evaluate(text => { window.dropped!.files.set('packs/mine.json', text); }, mine);
  await pass(page);
  await expect(page.getByText(startText.packMissing)).toHaveCount(0);
  await resume.click();
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
  expect(await page.evaluate(() => window.dropped!.lines('set_end'))).toEqual([]);
});

test('Continue is busy while the pack is waited for, and does not pull back a learner who has gone on', async ({ page, appUrl }) => {
  await start(page, appUrl, { 'packs/mine.json': json(MINE) });
  await ask(page, ['x-mine-001', 'cy-1-1']);
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
  await page.evaluate(() => { window.dropped!.hold(); return window.dropped!.restart(); });
  const resume = page.getByRole('button', { name: new RegExp(`^${startText.resume}`) });
  await resume.click();
  await expect(resume).toContainText(startText.resuming);
  await expect(page.locator('.SetRow[aria-busy="true"]')).toContainText(startText.resuming);
  await page.getByRole('button', { name: trainerText.skills, exact: true }).click();
  await page.evaluate(() => window.dropped!.release());
  await expect.poll(() => page.evaluate(() => window.dropped!.view().phase)).toBe('question');
  await settle(page);
  await expect(page.getByText('Made-up question 1 of the mine pack.')).toHaveCount(0);
  expect(await page.evaluate(() => window.dropped!.nav.place())).toBe('skills');
  await goTo(page, 'start');
  await resume.click();
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
});

test('a folder that is itself in trouble is what Start says, not the missing pack', async ({ page, appUrl, shot }) => {
  await start(page, appUrl, { 'packs/mine.json': json(MINE) });
  await ask(page, ['x-mine-001', 'cy-1-1']);
  await expect(body(page)).toContainText('Made-up question 1 of the mine pack.');
  await page.evaluate(() => { window.dropped!.state('missing'); return window.dropped!.restart(); });
  // The whole notice area: this learner began without Calculus BC, and Start says that too.
  const notice = page.locator('.TrainerPage__notice');
  await expect(notice).toContainText(syncStates.missing.words);
  const resume = page.getByRole('button', { name: new RegExp(`^${startText.resume}`) });
  // The wait ends with the pass, far inside the five seconds a silent folder is given.
  await resume.click();
  await expect(resume).not.toContainText(startText.resuming, { timeout: 2000 });
  await expect(notice).toContainText(syncStates.missing.words);
  await expect(page.getByText(startText.packMissing)).toHaveCount(0);
  await page.setViewportSize({ width: 412, height: 915 });
  await shot('start-folder-missing-412x915', 'viewport');
  expect(await page.evaluate(() => window.dropped!.lines('set_end'))).toEqual([]);
});
