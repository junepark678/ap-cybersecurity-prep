import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow, measure } from './harness.ts';
import { EPOCH, attemptRow, questionPackage, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-boundary.ts';
import type { LearnerName } from '../src/testing/trainer-learners.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { startText } from '../src/text/trainer-start.ts';

/**
 * The Trainer's layout, Start screen and history (#531). The states of the learner are drawn by the harness, which
 * mounts the real host over synthetic learners, with the fixture index registered the way its script does it; the way
 * in from Home runs in the built app, which reads its own.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const INDEX = readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled/index.js'), 'utf8');
const SIZES = [[320, 640], [360, 800], [412, 915], [960, 540], [1440, 900]] as const;

const heading = (page: Page, name: string = trainerText.area) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const tab = (page: Page, name: string) => page.getByRole('navigation', { name: trainerText.sections }).getByRole('button', { name, exact: true });
/** A destination's button: a tab, or Settings and Home in the heading's row of a narrow window. */
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });
const length = (page: Page, minutes: number) => page.getByRole('radio', { name: fill(startText.minutes, { minutes }), exact: true });
const FIRST_QUESTION = fill(setText.question, { n: 1 });

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
  });
  harness = script.text;
});

async function openTrainer(page: Page, appUrl: string, learner: LearnerName, options = '') {
  await page.addInitScript(INDEX);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?learner=${learner}${options}`);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
const openFromHome = async (page: Page, appUrl: string) => {
  await page.goto(appUrl);
  await button(page, trainerText.homeOpen).click();
  await expect(heading(page)).toBeFocused();
};
const records = (page: Page, type: string) => page.evaluate(wanted => window.trainer!.log.lines().map(line => JSON.parse(line.raw)).filter(record => record.type === wanted), type);

/** Nothing leaves the window sideways, on the page or inside its scrolling part, and every control is at least 44 px. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  const problems = await page.evaluate(() => {
    const wide = [...document.querySelectorAll('.Trainer, .Trainer *')].filter(element => {
      const box = element.getBoundingClientRect();
      const clipped = getComputedStyle(element).clipPath !== 'none';
      return !clipped && box.width > 0 && (box.left < -0.5 || box.right > innerWidth + 0.5 || (getComputedStyle(element).overflowX !== 'visible' && element.scrollWidth > element.clientWidth + 1));
    });
    const small = [...document.querySelectorAll('.Trainer button, .Trainer label:has(input)')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 44 || box.height < 44);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  });
  expect(problems).toEqual({ wide: [], small: [] });
}

const STATES: [LearnerName, string][] = [
  ['brand-new', 'Start 5 minutes: new skills'], ['three-due-two-weak', 'Start 5 minutes: 3 due, 2 weak'], ['nothing-due', 'Start 5 minutes: 2 weak'],
  ['one-program', 'Start 5 minutes: 1 due, 1 weak'], ['interrupted', 'Continue, 4 done'], ['open-on-phone', 'Start 5 minutes: 3 due, 2 weak'],
  ['many-due', 'Start 5 minutes: 8 due, 3 weak'],
];
for (const [width, height] of SIZES) {
  test(`every Start state fits ${width}x${height}`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    for (const [learner, action] of STATES) {
      await openTrainer(page, appUrl, learner);
      await expect(button(page, action)).toBeInViewport({ ratio: 1 });
      await expect(button(page, startText.resume)).toHaveCount(0);
      await expectFits(page);
      await shot(`start-${learner}-${width}x${height}`, 'viewport');
    }
    for (const [learner, words] of [['all-flagged', startText.nothingToAsk], ['no-program', startText.noProgram]] as const) {
      await openTrainer(page, appUrl, learner);
      await expect(page.getByText(words)).toBeVisible();
      await expectFits(page);
      await shot(`start-${learner}-${width}x${height}`, 'viewport');
    }
    for (const place of ['skills', 'sheets', 'settings'] as const) {
      await expect(way(page, trainerText[place])).toHaveCount(1);
      await way(page, trainerText[place]).click();
      await expect(heading(page, trainerText[place])).toBeFocused();
      await expect(page.getByRole('heading', { level: 1 })).toHaveCount(1);
      await expect(way(page, trainerText[place])).toHaveAttribute('aria-current', 'page');
      await expectFits(page);
      await shot(`${place}-${width}x${height}`, 'viewport');
    }
  });
}

test('one tap starts a set of the remembered length, and a double tap starts one set', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await openTrainer(page, appUrl, 'three-due-two-weak', '&minutes=10');
  await expect(length(page, 10)).toBeChecked();
  await button(page, 'Start 10 minutes: 3 due, 2 weak').dblclick();
  await expect(heading(page, FIRST_QUESTION)).toBeVisible();
  expect(await records(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'quick', minutes: 10, program: null, skills: [] })]);
  await expect(page.getByRole('navigation')).toHaveCount(0);
  await expectFits(page);
  await shot('set-360x800', 'viewport');

  // Left before an answer, the set is offered again; starting another closes it.
  await button(page, setText.leave).click();
  await expect(heading(page)).toBeFocused();
  await expect(button(page, 'Continue, none done yet')).toBeVisible();
  await button(page, 'Start 10 minutes: 3 due, 2 weak').click();
  await expect(heading(page, FIRST_QUESTION)).toBeFocused();
  const [first, second] = await records(page, 'set_start');
  expect(first.set).not.toBe(second.set);
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ set: first.set, reason: 'left' })]);
});

test('the length is a choice of one, by pointer or keyboard, and is saved with the preferences', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openTrainer(page, appUrl, 'three-due-two-weak');
  await length(page, 20).check();
  await expect(button(page, 'Start 20 minutes: 3 due, 2 weak')).toBeVisible();
  await page.keyboard.press('ArrowLeft');
  await expect(length(page, 10)).toBeChecked();
  await expect(length(page, 10)).toBeFocused();
  expect((await records(page, 'prefs')).map(record => record.minutes)).toEqual([20, 10]);
  await tab(page, trainerText.skills).click();
  await tab(page, trainerText.start).click();
  await expect(length(page, 10)).toBeChecked();
});

test('a change that arrives just as Start appears is on it', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, 'three-due-two-weak');
  await tab(page, trainerText.skills).click();
  await tab(page, trainerText.start).evaluate(element => new Promise<void>(done => {
    // Runs right after Start is in the page, before the browser draws it.
    new MutationObserver((_, watch) => {
      if (!document.querySelector('.TrainerStart')) return;
      watch.disconnect();
      const { log } = window.trainer!;
      const programs = { on: true, exam: null };
      void log.append({ type: 'prefs', programs: { cy: programs, bc: programs, 'sat-rw': programs, 'sat-math': programs }, minutes: 20, stars: [] });
      done();
    }).observe(document.body, { childList: true, subtree: true });
    (element as HTMLElement).click();
  }));
  await expect(length(page, 20)).toBeChecked();
});

test('an interrupted set continues with one tap, and one left open on the phone is not offered', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, 'interrupted');
  await button(page, 'Continue, 4 done').click();
  await expect(heading(page, fill(setText.question, { n: 5 }))).toBeFocused();
  expect(await records(page, 'set_start')).toHaveLength(1);
  await openTrainer(page, appUrl, 'open-on-phone');
  await expect(page.getByRole('button', { name: /^Continue/ })).toHaveCount(0);
});

test('a set that cannot be saved does not start, says so, and starts on a second try', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await openTrainer(page, appUrl, 'three-due-two-weak');
  await page.evaluate(() => window.trainer!.log.fail('no-space'));
  await button(page, 'Start 5 minutes: 3 due, 2 weak').click();
  await expect(page.getByRole('status')).toContainText(startText.startFailed);
  await expect(heading(page)).toBeVisible();
  await expectFits(page);
  await shot('notice-360x800', 'viewport');
  await page.setViewportSize({ width: 1440, height: 900 });
  await shot('notice-1440x900', 'viewport');
  await page.evaluate(() => window.trainer!.log.fail(null));
  await button(page, trainerText.tryAgain).click();
  await expect(heading(page, FIRST_QUESTION)).toBeFocused();
  expect(await records(page, 'set_start')).toHaveLength(1);
});

test('progress that cannot be opened is explained and can be tried again', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await openTrainer(page, appUrl, 'nothing-due', '&refuse=1');
  await expect(page.getByText(trainerText.openFailed)).toBeVisible();
  await expectFits(page);
  await shot('open-failed-360x800', 'viewport');
  await page.evaluate(() => { window.trainer!.control.refuseToOpen = false; });
  await button(page, trainerText.tryAgain).click();
  await expect(button(page, 'Start 5 minutes: 2 weak')).toBeVisible();
});

test('the browser, Escape and the host all go back the same way, and Start lets the system close the app', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, 'three-due-two-weak');
  const entries = () => page.evaluate(() => (history.state as { trainer?: boolean } | null)?.trainer ?? false);
  expect(await entries()).toBe(false);
  for (const back of [() => page.goBack(), () => page.keyboard.press('Escape'), () => page.evaluate(() => { window.trainer!.nav.back(); })]) {
    await tab(page, trainerText.skills).click();
    await tab(page, trainerText.sheets).click();
    await expect(heading(page, trainerText.sheets)).toBeFocused();
    await back();
    await expect(heading(page)).toBeFocused();
    await expect.poll(entries).toBe(false);
  }
  expect(await page.evaluate(() => window.trainer!.nav.back())).toBe(false);

  await button(page, 'Start 5 minutes: 3 due, 2 weak').click();
  await expect(heading(page, FIRST_QUESTION)).toBeFocused();
  await page.goBack();
  await expect(button(page, 'Continue, none done yet')).toBeVisible();
});

test('safe areas on all four sides keep every control and word clear', async ({ page, appUrl, shot }) => {
  const inset = { top: 44, right: 30, bottom: 34, left: 52 };
  for (const [width, height] of [[412, 915], [915, 412], [1440, 900]] as const) {
    await page.setViewportSize({ width, height });
    for (const place of ['start', 'set'] as const) {
      await openTrainer(page, appUrl, 'three-due-two-weak');
      await page.evaluate(sides => { for (const [side, value] of Object.entries(sides)) document.documentElement.style.setProperty(`--trainer-inset-${side}`, `${value}px`); }, inset);
      if (place === 'set') await button(page, 'Start 5 minutes: 3 due, 2 weak').click();
      await expect(heading(page, place === 'set' ? FIRST_QUESTION : trainerText.area)).toBeVisible();
      const outside = await page.evaluate(sides => [...document.querySelectorAll('.Trainer button, .Trainer label, .Trainer h1, .Trainer h2, .Trainer li')].filter(element => {
        const box = element.getBoundingClientRect();
        // The rows of a page may run on under the bottom edge, since the page scrolls. The tabs may not.
        if (!element.checkVisibility()) return false;
        return box.left < sides.left || box.right > innerWidth - sides.right || box.top < sides.top || (!!element.closest('nav') && box.bottom > innerHeight - sides.bottom);
      }).map(element => element.textContent), inset);
      expect(outside).toEqual([]);
      expect((await measure(page.locator('.TrainerPage'))).y, 'nothing scrolls up under the top edge').toBeGreaterThanOrEqual(inset.top);
      if (place === 'set') {
        const { y, height: tall } = await measure(page.locator('.TrainerPage'));
        expect(y + tall, 'nor down under the bottom edge, with no tabs there').toBeLessThanOrEqual(height - inset.bottom);
      }
      // The end of the page scrolls clear of the bottom edge.
      const last = page.locator('.TrainerPage :is(li, button, label)').last();
      await last.scrollIntoViewIfNeeded();
      await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
      expect((await measure(last)).y + (await measure(last)).height).toBeLessThanOrEqual(height - inset.bottom);
      await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, 0));
      await expectFits(page);
      await shot(`insets-${place}-${width}x${height}`, 'viewport');
    }
  }
});

test('works at 200% zoom, with forced colours and with reduced motion', async ({ page, appUrl, shot }) => {
  // As in ADR 0002, 200% is the effective CSS viewport at half the size. 640x916 at 200% is the 320 px floor.
  for (const [width, height, name] of [[480, 270, '960x540'], [720, 450, '1440x900'], [320, 458, '640x916']] as const) {
    await page.setViewportSize({ width, height });
    await openTrainer(page, appUrl, 'interrupted');
    await expect(button(page, 'Continue, 4 done')).toBeInViewport({ ratio: 1 });
    await expectFits(page);
    await shot(`zoom-200-${name}`, 'viewport');
    for (const target of [button(page, 'Start 5 minutes: 3 due, 2 weak'), way(page, trainerText.settings)]) {
      await target.focus();
      await target.scrollIntoViewIfNeeded();
      await expect(target).toBeInViewport({ ratio: 1 });
    }
    // Settings and the heading keep their corner clear of the rows that scroll past.
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
    await shot(`zoom-200-${name}-scrolled`, 'viewport');
  }
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  for (const [width, height] of [[360, 800], [1440, 900]] as const) {
    await page.setViewportSize({ width, height });
    await openTrainer(page, appUrl, 'interrupted');
    await expectFits(page);
    expect(await page.locator('.TrainerPage__action').evaluate(element => getComputedStyle(element, '::before').display), 'no fade').toBe('none');
    await shot(`forced-colours-${width}x${height}`, 'viewport');
  }
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

test('text at twice its size, as a phone’s settings can make it, fits both ways', async ({ page, appUrl, shot }) => {
  for (const [width, height] of [[412, 915], [915, 412]] as const) {
    await page.setViewportSize({ width, height });
    await openTrainer(page, appUrl, 'interrupted');
    await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
    await expectFits(page);
    const cut = await page.evaluate(() => [...document.querySelectorAll('.SetLengths__option, .TrainerNav__item')]
      .filter(element => (element as HTMLElement).offsetParent && element.scrollWidth > element.clientWidth).map(element => element.textContent));
    expect(cut).toEqual([]);
    await shot(`text-200-${width}x${height}`, 'viewport');
  }
});

test('a long page fades out above its action, and its heading row holds a count, a label and a button', async ({ page, appUrl, shot }) => {
  for (const [width, height] of [[320, 640], [360, 800], [412, 915], [960, 540], [1440, 900]] as const) {
    await page.setViewportSize({ width, height });
    await openTrainer(page, appUrl, 'brand-new', '&sample=1');
    await expect(button(page, 'Leave')).toBeInViewport({ ratio: 1 });
    await expectFits(page);
    const action = page.locator('.TrainerPage__action');
    const fade = await action.evaluate(element => { const { content, height: tall, pointerEvents } = getComputedStyle(element, '::before'); return { shown: content !== 'none', tall, pointerEvents }; });
    if (width < 720) {
      expect(fade).toEqual({ shown: true, tall: '16px', pointerEvents: 'none' });
      // What is under the fade is the passage, so a click there reaches it.
      const box = await measure(action);
      expect(await page.evaluate(([x, y]) => document.elementFromPoint(x, y)?.className, [box.x + 20, box.y - 8])).toBe('Passage');
    } else expect(fade.shown).toBe(false);
    await shot(`sample-long-${width}x${height}`, 'viewport');
  }
});

test('Escape at the moment the Trainer appears leads back Home', async ({ page, appUrl }) => {
  await page.goto(appUrl);
  await button(page, trainerText.homeOpen).evaluate(element => new Promise<void>(done => {
    // Runs right after the Trainer is in the page, before the browser draws it.
    new MutationObserver((_, watch) => {
      if (!document.querySelector('.Trainer')) return;
      watch.disconnect();
      document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', code: 'Escape', bubbles: true, cancelable: true }));
      done();
    }).observe(document.body, { childList: true, subtree: true });
    (element as HTMLElement).click();
  }));
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await expect(page.locator('.Trainer')).toHaveCount(0);
});

test('a Trainer opened again before the browser has stepped back stays open, and Back still leaves it once', async ({ page, appUrl }) => {
  await page.addInitScript(() => {
    const back = History.prototype.back;
    History.prototype.back = function (this: History) { setTimeout(() => back.call(this), 300); };
    addEventListener('popstate', () => { document.documentElement.dataset.pops = String(Number(document.documentElement.dataset.pops ?? 0) + 1); });
  });
  await openFromHome(page, appUrl);
  await page.keyboard.press('Escape');
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(heading(page)).toBeFocused();
  await expect(page.locator('html')).toHaveAttribute('data-pops', '1');
  await expect.poll(() => page.evaluate(() => (history.state as { trainer?: boolean } | null)?.trainer ?? false)).toBe(true);
  await expect(heading(page)).toBeFocused();
  await page.goBack();
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await expect(page).toHaveTitle('Practice Exam');
});

test('from Home two activations begin a set, and coming back puts focus on the button that opened it', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 960, height: 540 });
  await openFromHome(page, appUrl);
  await shot('from-home-960x540', 'viewport');
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(heading(page, FIRST_QUESTION)).toBeFocused();
  await page.goBack();
  await expect(heading(page)).toBeFocused();
  await length(page, 10).check();
  await page.goBack();
  await expect(button(page, trainerText.homeOpen)).toBeFocused();

  // The length and the open set are still there, and Home, Escape and Back all lead out.
  await button(page, trainerText.homeOpen).click();
  await expect(length(page, 10)).toBeChecked();
  await expect(button(page, 'Continue, none done yet')).toBeVisible();
  await tab(page, trainerText.home).click();
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(heading(page)).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await expect(page).toHaveTitle('Practice Exam');
});

test('Home shows the way in at every size, and a build without questions says so', async ({ page, appUrl, shot }) => {
  await page.route('**/trainer/index.js', route => route.fulfill({ status: 404, body: '' }));
  for (const [width, height] of SIZES) {
    await page.setViewportSize({ width, height });
    await page.goto(appUrl);
    await expect(button(page, trainerText.homeOpen)).toBeInViewport({ ratio: 1 });
    await expectNoHorizontalOverflow(page);
    // The entry sits beside the introduction on a wide window: neither may run into the other.
    expect(await page.evaluate(() => {
      const entry = document.querySelector('.Home__trainer')!.getBoundingClientRect();
      return [...document.querySelectorAll('.Home__lead')].filter(lead => {
        const box = lead.getBoundingClientRect();
        return box.left < entry.right && entry.left < box.right && box.top < entry.bottom && entry.top < box.bottom;
      }).length;
    })).toBe(0);
    await shot(`home-${width}x${height}`, 'viewport');
  }
  await page.setViewportSize({ width: 360, height: 800 });
  // The development build has the fixture's bank: without its index it is a build without questions.
  await page.route('**/trainer/index.js', route => route.fulfill({ status: 404, body: '' }));
  await button(page, trainerText.homeOpen).click();
  await expect(page.getByText(trainerText.noQuestions)).toBeVisible();
  await expectFits(page);
  await shot('from-home-no-questions-360x800', 'viewport');
});

test('a mock with a running clock keeps its state and deadline while the Trainer is open', async ({ page, appUrl }) => {
  const minutes = 60_000;
  const pack = questionPackage();
  const record = sittingRecord({ id: 'running', pack, index: 3, at: EPOCH, exit: true });
  // Fifteen minutes gone, and the few seconds the page itself takes.
  const left = new RegExp(`\\b(?:${pack.section1.minutes - 15}:00|${pack.section1.minutes - 16}:[45]\\d)`);
  await seedSitting(page, record, EPOCH + 5 * minutes, 'installed');
  await openFromHome(page, appUrl);
  const before = await storedRecord(page, 'running');
  expect(before).toEqual(JSON.parse(JSON.stringify(record)));
  await page.clock.fastForward(10 * minutes);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(heading(page, FIRST_QUESTION)).toBeFocused();
  expect(await storedRecord(page, 'running')).toEqual(before);
  await page.goBack();
  await tab(page, trainerText.home).click();
  await expect(attemptRow(page, 'running').locator('.Attempt__status')).toContainText(left);
  await attemptRow(page, 'running').getByRole('button', { name: /^Resume/ }).click();
  await expect(page.locator('.Timer__digits')).toContainText(left);
});
