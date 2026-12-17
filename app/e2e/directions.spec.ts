import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectPixel, expectStyle, measure, pressCode, type Box, type Modifier } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { EPOCH, questionPackage, resumeFromHome, recordKey, storedRecord } from './support/sitting.ts';
import { VIEWPORTS } from './viewports.ts';
import { createEngine, type Command, type QuestionPackage, type Snapshot } from '../src/engine/index.ts';
import type { ContentBlock } from '../src/content/types.ts';
import { TOKENS } from '../src/styles/tokens.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The directions panel, the Section I intro and Section II's direct entry (#81) in the built app, over HTTP in both
 * browsers. Measured values come from specs/ui through the requirement helpers, so each assertion carries its id.
 * The panel's geometry is asserted at the 1909×951 shell reference viewport at device scale 1 (UI-DIR-01).
 */
const SHELL = { width: 1909, height: 951 } as const;
const INK = TOKENS.find(token => token.name === '--colour-ink')!.value;
const PACK = questionPackage();
const ID = 'e2e-directions';
const NAME = 'Robin';
test.use({ deviceScaleFactor: 1 });

type Stage = 'intro' | 'I' | 'II';
type Viewport = { width: number; height: number };
const size = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

/** A sitting written by the real engine: at the Section I intro, on question 2 of Section I, or on Section II after Skip Break. */
function record(stage: Stage, pack: QuestionPackage = PACK, at = EPOCH): Snapshot {
  const engine = createEngine({ clock: { now: () => at }, newId: () => ID, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  const send = (command: Command) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(`${command.type}: ${result.reason}`); };
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: NAME, options: { timing: 'standard', allowEarlyEnd: true, breakMinutes: pack.break_minutes, clockOnExit: 'runs' } });
  if (stage === 'intro') return engine.snapshot();
  send({ type: 'beginSection' });
  if (stage === 'I') { send({ type: 'goToQuestion', index: 1 }); return engine.snapshot(); }
  send({ type: 'openReview' });
  send({ type: 'endSection', confirmed: true });
  send({ type: 'skipBreak' });
  return engine.snapshot();
}

/** Seeds the record before the first load. `install` runs the page clock from EPOCH so time can be advanced; otherwise it is frozen. */
async function open(page: Page, appUrl: string, stage: Stage, viewport: Viewport = SHELL, install = false) {
  await page.setViewportSize(viewport);
  if (install) await page.clock.install({ time: EPOCH });
  else await page.clock.setFixedTime(EPOCH);
  await page.addInitScript(([key, value]) => {
    if (sessionStorage.getItem('apcy-e2e-seeded')) return;
    localStorage.setItem(key, value);
    sessionStorage.setItem('apcy-e2e-seeded', '1');
  }, [recordKey(ID), JSON.stringify(record(stage))] as const);
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator(stage === 'intro' ? '.SectionIntro' : '.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

const ui = (page: Page) => ({
  toggle: page.locator('.ExamFrame__head .TextButton'),
  panel: page.locator('.DirectionsPanel'),
  caret: page.locator('.DirectionsPanel__caret'),
  text: page.locator('.DirectionsPanel__text'),
  close: page.locator('.DirectionsPanel .Pill'),
  scrim: page.locator('.Scrim--panel'),
  head: page.locator('.ExamFrame__head'),
  rule: page.locator('.ExamFrame__header > .Separator'),
  content: page.locator('.ExamFrame__content'),
  footer: page.locator('.ExamFrame__footer'),
  hide: page.getByRole('button', { name: text.hideTimer, exact: true }),
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  next: page.getByRole('button', { name: text.next, exact: true }),
});

const css = (locator: Locator, property: string) => locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
const requirement = (id: string) => readRequirement(requirementsDir(), id);
function near(id: string, actual: number, expected: number, what: string, tolerance = requirement(id).tolerance!) {
  expect(Math.abs(actual - expected), `${id}: ${what} is ${actual}, expected ${expected} ± ${tolerance}`).toBeLessThanOrEqual(tolerance);
}
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const centre = (box: Box) => ({ x: Math.round(box.x + box.width / 2), y: Math.round(box.y + box.height / 2) });

/** The directions chord for the platform the page reports (UI-KEY-04): Windows and Linux, or macOS. */
async function chord(page: Page) {
  const mac = await page.evaluate(() => /^mac/i.test(navigator.platform));
  const modifiers: Modifier[] = mac ? ['Meta', 'Control', 'Shift'] : ['Control', 'Alt', 'Shift'];
  await pressCode(page, 'KeyD', modifiers);
}

async function expectOpen(page: Page) {
  const d = ui(page);
  await expect(d.panel).toBeVisible();
  await expect(d.toggle).toHaveAttribute('aria-expanded', 'true');
  await expect(d.toggle.locator('.Icon--chevron-up')).toHaveCount(1);
  await expect(d.text, 'DEC-21: the directions text takes focus on open').toBeFocused();
}
async function expectClosed(page: Page) {
  const d = ui(page);
  await expect(d.panel).toHaveCount(0);
  await expect(d.scrim).toHaveCount(0);
  await expect(d.toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(d.toggle.locator('.Icon--chevron-down')).toHaveCount(1);
  await expect(d.toggle, 'focus returns to Directions').toBeFocused();
}

/** The fixture's directions, word for word, as the package spells them. */
const fixtureText = (section: 'I' | 'II') => ((section === 'I' ? PACK.section1.directions : PACK.section2.directions) as unknown as ContentBlock[]).flatMap(block =>
  block.type === 'paragraph' ? [String(block.text)] : block.type === 'list' ? block.items.map(String) : []);

test('the panel at 1909×951: width, position, pointer, dim, text and Close', {
  tag: ['@UI-DIR-01', '@UI-DIR-02', '@UI-DIR-03', '@UI-DIR-04', '@UI-DIR-05', '@UI-HEAD-04', '@UI-FOCUS-01', '@UI-FRAME-02', '@DEC-05', '@DEC-10', '@DEC-11', '@DEC-20', '@DEC-21'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl, 'I');
  const d = ui(page);
  await checkRequirement('DEC-20', async () => {
    await expect(d.panel, 'closed when a section starts').toHaveCount(0);
    await expect(d.toggle).toHaveAttribute('aria-expanded', 'false');
  });
  await d.toggle.click();
  await expectOpen(page);
  await checkRequirement('UI-HEAD-04', async () => {
    await expect(d.toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(d.toggle.locator('.Icon--chevron-up')).toHaveCount(1);
  });

  // UI-DIR-01: 862 × 593, left edge 38 px from the window, top just under the header rule, a pointer to the toggle.
  await expectBox(d.panel, 'UI-DIR-01');
  const [panel, rule, toggle, caret] = await Promise.all([d.panel, d.rule, d.toggle, d.caret].map(measure));
  await checkRequirement('UI-DIR-01', async () => {
    near('UI-DIR-01', panel.x, 38, 'the left edge');
    const below = panel.y - (rule.y + rule.height);
    expect(below, 'the top sits under the rule').toBeGreaterThanOrEqual(0);
    expect(below, 'just under it').toBeLessThanOrEqual(requirement('UI-DIR-01').tolerance! * 3);
    expect(await css(d.panel, 'background-color')).toBe(rgb('#ffffff'));
    const tip = centre(caret);
    expect(tip.x, 'the pointer is under the toggle').toBeGreaterThanOrEqual(toggle.x);
    expect(tip.x).toBeLessThanOrEqual(toggle.x + toggle.width);
    expect(caret.y, 'the pointer rises above the panel toward the toggle').toBeLessThan(panel.y);
    expect(caret.y).toBeGreaterThan(rule.y + rule.height - 1);
  });

  // UI-DIR-02: the content band and footer read about #b3b3b3; the header stays white.
  const [content, footer] = await Promise.all([d.content, d.footer].map(measure));
  const dimContent = { x: panel.x + panel.width + 80, y: content.y + content.height / 2 };
  const dimFooter = { x: Math.round(footer.x + footer.width / 2), y: Math.round(footer.y + footer.height - 6) };
  await expectPixel(page, dimContent, 'UI-DIR-02');
  await expectPixel(page, dimFooter, 'UI-DIR-02');
  await expectPixel(page, { x: Math.round(SHELL.width * 0.75), y: 10 }, 'UI-FRAME-02');
  await checkRequirement('UI-DIR-02', async () => {
    const scrim = await measure(d.scrim);
    expect(scrim.y + scrim.height, 'the dim reaches the bottom of the footer').toBeGreaterThanOrEqual(footer.y + footer.height);
    // The header paints over the dim: the point under a header control is still the control.
    const hit = await page.evaluate(([x, y]) => document.elementFromPoint(x, y)?.closest('.ExamFrame__header') !== null, [toggle.x + 4, toggle.y + 4]);
    expect(hit).toBe(true);
  });

  // UI-DIR-03, DEC-05: the package's directions in the reading face at 16 px on a 24 px pitch, a bold lead.
  const paragraphs = d.text.locator('.Blocks__paragraph');
  await expectStyle(paragraphs.first(), 'line-height', 'UI-DIR-03');
  await checkRequirement('UI-DIR-03', async () => {
    for (const line of fixtureText('I')) await expect(d.text).toContainText(line);
    expect(await d.text.locator('.Blocks').textContent(), 'the fixture text and nothing else').toBe(fixtureText('I').join(''));
    expect(await css(paragraphs.first(), 'font-size')).toBe('16px');
    expect(await css(paragraphs.first(), 'font-weight')).toBe('700');
    expect(await css(d.text.locator('.Blocks__item').first(), 'line-height')).toBe('24px');
  });
  await checkRequirement('DEC-05', async () => expect(await css(paragraphs.first(), 'font-family')).toMatch(/^"?Noto Serif"?,/));

  // UI-DIR-05, DEC-10: the scrolling text area carries the 3 px ring while focused; Close sits beneath, outside it.
  await expect(d.text).toBeFocused();
  await expectStyle(d.text, 'outline-width', 'UI-DIR-05');
  await expectStyle(d.text, 'outline-color', 'UI-FOCUS-01');
  const area = await measure(d.text);
  const close = await measure(d.close);
  await checkRequirement('UI-DIR-05', async () => {
    expect(await css(d.text, 'overflow-y')).toBe('auto');
    expect(await css(d.text, 'outline-style')).toBe('solid');
    expect(close.y, 'Close lies below the ringed area').toBeGreaterThanOrEqual(area.y + area.height);
  });
  await checkRequirement('DEC-10', async () => expect(await css(d.text, 'outline-style')).toBe('solid'));

  // UI-DIR-04, DEC-11: a yellow 84 × 39 pill at the bottom right, its right edge 30 px from the panel's.
  await expectBox(d.close, 'UI-DIR-04');
  await checkRequirement('UI-DIR-04', async () => {
    await expect(d.close).toHaveText(text.close);
    near('UI-DIR-04', panel.x + panel.width - (close.x + close.width), 30, 'the right inset');
    expect(close.y + close.height, 'at the bottom of the panel').toBeGreaterThan(panel.y + panel.height - 60);
    expect(await css(d.close, 'background-color')).toBe(rgb('#ffd832'));
    expect(await css(d.close, 'color'), 'a near-black label').toBe(rgb(INK));
    expect(await css(d.close, 'font-weight')).toBe('700');
    expect(Math.abs(Number.parseFloat(await css(d.close, 'font-size')) - 14)).toBeLessThanOrEqual(1);
  });
  await checkRequirement('DEC-11', async () => expect(await css(d.close, 'background-color')).toBe(rgb('#ffd832')));
  await checkRequirement('DEC-21', () => expect(d.text).toBeFocused());
  await page.mouse.move(SHELL.width - 10, SHELL.height / 2);
  await shot('panel-open-section-I-1909x951', 'viewport');
  await shot('panel-section-I', d.panel);
});

test('the panel opens and closes by click, its shortcut, Close, Escape and the scrim, returning focus to Directions', {
  tag: ['@UI-HEAD-04', '@UI-DIR-04', '@UI-DIR-07', '@UI-KEY-04', '@DEC-21'],
}, async ({ page, appUrl }) => {
  await open(page, appUrl, 'I');
  const d = ui(page);
  await checkRequirement('UI-HEAD-04', async () => {
    await d.toggle.click();
    await expectOpen(page);
    await d.toggle.click();
    await expectClosed(page);
  });
  await checkRequirement('UI-KEY-04', async () => {
    await d.content.focus();
    await chord(page);
    await expectOpen(page);
    await chord(page);
    await expectClosed(page);
  });
  await checkRequirement('UI-DIR-04', async () => {
    await d.toggle.click();
    await expectOpen(page);
    await d.close.click();
    await expectClosed(page);
  });
  await checkRequirement('UI-DIR-07', async () => {
    await d.toggle.click();
    await expectOpen(page);
    await page.keyboard.press('Escape');
    await expectClosed(page);
  });
  await checkRequirement('DEC-21', async () => {
    // A scrim press closes the panel and is consumed: Next under it does not move the sitting.
    await expect(d.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    const next = await measure(d.next);
    await d.toggle.click();
    await expectOpen(page);
    for (const band of [d.content, d.footer]) await expect(band).toHaveAttribute('inert', '');
    await expect(d.next).toHaveCount(0);
    await d.footer.locator('button').filter({ hasText: text.next }).evaluate(button => (button as HTMLElement).click());
    await expect(d.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    await page.mouse.click(next.x + next.width / 2, next.y + next.height / 2);
    await expectClosed(page);
    await expect(d.next).toBeVisible();
    await expect(d.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'question', section: 'I', index: 1 });
    // The header stays operable: the timer toggle leaves the panel open.
    await d.toggle.click();
    await expectOpen(page);
    await d.hide.click();
    await expect(page.getByRole('button', { name: text.showTimer, exact: true })).toBeVisible();
    await expect(d.panel).toBeVisible();
    await page.keyboard.press('Escape');
    await expectClosed(page);
  });
});

test('Directions yields focus and Escape to an active modal', async ({ page, appUrl }) => {
  await open(page, appUrl, 'I');
  const d = ui(page);
  await d.toggle.click();
  await expectOpen(page);
  await page.evaluate(() => {
    const dialog = document.createElement('div');
    dialog.setAttribute('role', 'dialog');
    dialog.setAttribute('aria-modal', 'true');
    dialog.tabIndex = -1;
    document.body.append(dialog);
    dialog.focus();
  });
  const modal = page.locator('[aria-modal="true"]');
  await expect(modal).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(d.text).toBeVisible();
  await modal.evaluate(node => {
    node.removeAttribute('aria-modal');
    const button = document.createElement('button');
    node.append(button);
    button.focus();
    node.remove();
  });
  await expect(d.text).toBeFocused();
});

test('keyboard close brings the toggle back into the small viewport', async ({ page, appUrl }) => {
  await open(page, appUrl, 'I', { width: 640, height: 384 });
  const d = ui(page);
  await d.toggle.click();
  await expectOpen(page);
  await page.keyboard.press('Tab');
  await expect(d.close).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(d.toggle).toBeFocused();
  await expect(d.toggle).toBeInViewport({ ratio: 1 });
});

test('focus is held in the header while the panel is open', { tag: ['@DEC-21', '@UI-DIR-07', '@DEC-10'] }, async ({ page, appUrl }) => {
  await open(page, appUrl, 'I');
  const d = ui(page);
  await d.toggle.focus();
  await page.keyboard.press('Enter');
  await expectOpen(page);
  await checkRequirement('DEC-21', async () => {
    // Tab walks the panel and the header's controls and wraps; it never reaches the dimmed content or footer.
    const order = [d.close, d.hide, page.locator('.ExamFrame__tool--annotate .ToolButton'), d.more, d.toggle, d.text];
    for (const control of [...order, ...order]) {
      await page.keyboard.press('Tab');
      await expect(control).toBeFocused();
    }
    for (const control of [d.toggle, d.more]) {
      await page.keyboard.press('Shift+Tab');
      await expect(control).toBeFocused();
    }
    // An inert region cannot take focus from a header control.
    await d.content.evaluate(element => (element as HTMLElement).focus());
    await expect(d.more).toBeFocused();
    await d.text.focus();
  });
  await checkRequirement('DEC-10', async () => expect(await d.text.evaluate(element => getComputedStyle(element).outlineWidth)).toBe('3px'));
  await page.keyboard.press('Escape');
  await expectClosed(page);
  await checkRequirement('UI-DIR-07', async () => expect(await d.toggle.evaluate(element => element.matches(':focus-visible'))).toBe(true));
});

test('the Section I intro: untimed, the package directions, then Start opens question 1 and starts the clock', {
  tag: ['@DEC-20', '@UI-DIR-06', '@UI-FLOW-30', '@UI-TIMER-01', '@DEC-22'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl, 'intro', SHELL, true);
  const intro = page.locator('.SectionIntro');
  const column = page.locator('.SectionIntro__column');
  const minutes = PACK.section1.minutes;
  await checkRequirement('DEC-20', async () => {
    await expect(intro.getByRole('heading', { level: 1 })).toHaveText(text.sectionI);
    await expect(intro).toContainText(`Time for this section: ${minutes}:00`);
    for (const line of fixtureText('I')) await expect(intro).toContainText(line);
    expect((await measure(column)).width, 'a 664 px column').toBeCloseTo(664, 0);
    const box = await measure(column);
    expect(Math.abs(box.x + box.width / 2 - SHELL.width / 2)).toBeLessThanOrEqual(1);
    await expect(intro.getByRole('button')).toHaveCount(1);
    await expect(intro.getByRole('button')).toHaveText(text.introStart);
  });
  await page.mouse.move(0, 0);
  await shot('intro-section-I-1909x951', 'viewport');

  // UI-DIR-06: the clock does not run while the intro shows, however long it stays up.
  await page.clock.fastForward(25 * 60_000);
  await checkRequirement('UI-DIR-06', async () => {
    await expect(intro).toContainText(`Time for this section: ${minutes}:00`);
    const saved = (await storedRecord(page, ID))!;
    expect(saved.phase).toEqual({ kind: 'sectionIntro', section: 'I' });
    expect(saved.attempt!.sections.I.status).toBe('notStarted');
    expect(saved.attempt!.sections.I.timer).toEqual({ mode: 'frozen', remainingMs: minutes * 60_000 });
  });
  const started = await page.evaluate(() => Date.now());
  await intro.getByRole('button', { name: text.introStart }).click();
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await checkRequirement('UI-FLOW-30', async () => {
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(`Question 1 of ${PACK.section1.questions.length}`);
    const saved = (await storedRecord(page, ID))!;
    expect(saved.phase).toEqual({ kind: 'question', section: 'I', index: 0 });
    const timer = saved.attempt!.sections.I.timer as { mode: string; deadline: number };
    expect(timer.mode).toBe('deadline');
    expect(Math.abs(timer.deadline - (started + minutes * 60_000))).toBeLessThan(1_000);
  });
  await expect(page.locator('.Timer__digits')).toHaveText(`${minutes}:00`);
  await page.clock.fastForward(1_000);
  await checkRequirement('DEC-22', () => expect(page.locator('.Timer__digits')).toHaveText(`${minutes - 1}:59`));
  await checkRequirement('UI-TIMER-01', async () => expect(page.locator('.SectionIntro')).toHaveCount(0));
});

test('Section II opens without an intro: its lead and panel show the package\'s Section II directions', {
  tag: ['@DEC-20', '@DEC-26', '@UI-FLOW-17', '@UI-DIR-01', '@UI-DIR-03', '@UI-HEAD-03', '@DEC-07'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl, 'II');
  const d = ui(page);
  const lead = page.locator('.DirectionsLead');
  await checkRequirement('UI-FLOW-17', async () => {
    await expect(page.locator('.SectionIntro')).toHaveCount(0);
    const saved = (await storedRecord(page, ID))!;
    expect(saved.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
    expect(saved.attempt!.break.skipped).toBe(true);
  });
  await checkRequirement('DEC-07', () => expect(page.locator('.ExamFrame__title')).toHaveText(text.sectionII));
  await checkRequirement('DEC-26', () => expect(page.locator('.Timer__digits')).toHaveText(`${PACK.section2.minutes}:00`));
  await checkRequirement('DEC-20', async () => {
    await expect(lead).toContainText(fixtureText('II')[0]);
    await expect(lead).toContainText(text.leadHint);
    await expect(d.panel).toHaveCount(0);
  });
  await page.mouse.move(0, SHELL.height / 2);
  await shot('section-II-direct-entry-lead-1909x951', 'viewport');
  await d.toggle.click();
  await expectOpen(page);
  await expectBox(d.panel, 'UI-DIR-01');
  await checkRequirement('UI-DIR-03', async () => {
    expect(await d.text.locator('.Blocks').textContent()).toBe(fixtureText('II').join(''));
    for (const line of fixtureText('I')) await expect(d.text).not.toContainText(line);
  });
  await page.mouse.move(SHELL.width - 10, SHELL.height / 2);
  await shot('panel-open-section-II-1909x951', 'viewport');
  await d.close.click();
  await expectClosed(page);
});

for (const viewport of VIEWPORTS) {
  test(`the open panel fits the window at ${viewport.width}×${viewport.height}`, { tag: ['@UI-DIR-01', '@UI-DIR-04', '@DEC-02', '@DEC-20'] }, async ({ page, appUrl, shot }) => {
    await open(page, appUrl, 'I', viewport);
    const d = ui(page);
    await d.toggle.click();
    await expectOpen(page);
    await expectNoHorizontalOverflow(page);
    await checkRequirement('UI-DIR-01', async () => {
      const [panel, close] = [await measure(d.panel), await measure(d.close)];
      near('UI-DIR-01', panel.x, 38, 'the left edge');
      expect(panel.x + panel.width).toBeLessThanOrEqual(viewport.width);
      expect(panel.y + panel.height).toBeLessThanOrEqual((await measure(d.footer)).y);
      expect(close.y + close.height, 'Close stays inside the panel').toBeLessThanOrEqual(panel.y + panel.height);
    });
    await expectBox(d.close, 'UI-DIR-04');
    await shot(`panel-open-section-I-${size(viewport)}`, 'viewport');
  });

  test(`the Section I intro fits the window at ${viewport.width}×${viewport.height}`, { tag: ['@DEC-20', '@DEC-02'] }, async ({ page, appUrl, shot }) => {
    await open(page, appUrl, 'intro', viewport);
    await checkRequirement('DEC-20', async () => {
      const column = await measure(page.locator('.SectionIntro__column'));
      expect(column.width).toBeCloseTo(Math.min(664, viewport.width - 64), 0);
      await expectNoHorizontalOverflow(page);
      await expect(page.getByRole('button', { name: text.introStart })).toBeVisible();
    });
    await shot(`intro-section-I-${size(viewport)}`, 'viewport');
  });
}
