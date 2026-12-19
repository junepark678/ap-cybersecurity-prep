import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, measure, pressCode, type Box, type Modifier } from './harness.ts';
import { EPOCH, questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { platformOf } from '../src/shell/keys.ts';
import { annotationScope } from '../src/annotations/index.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The line reader of #88 together with the More menu of #86 and the annotate tool of #85, in the built app over HTTP
 * in both browsers. A sitting written by the real engine is seeded and reopened from Home; the switch is turned through
 * More > Assistive Technology and through the shortcuts, with the real dialogs and the annotation sheet open, and
 * read back from what the app saved. The mask must stay under every dialog, panel and the sheet, and keyboard focus
 * must keep its whole ring in view when the window changes size or focus moves between panes.
 */
const FLOW = { width: 1920, height: 1080 } as const;
const PACK = questionPackage();
const MINUTES = PACK.section1.minutes;
const indexOf = (number: number) => PACK.section1.questions.findIndex(question => question.number === number);
const ID = 'e2e-reader-more';
/** "Placeholder stem for question 1.": the words "stem for question". */
const STEM = { scope: 'q1-stem', start: 12, end: 29 } as const;
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };

const view = (page: Page) => ({
  header: page.locator('.ExamFrame__header'),
  footer: page.locator('.ExamFrame__footer'),
  content: page.locator('.ExamFrame__content'),
  overlay: page.locator('.ExamFrame__contentOverlay'),
  masks: page.locator('.LineReader'),
  band: page.locator('.LineReader__band'),
  left: page.locator('.SplitPanes__scroll--left'),
  right: page.locator('.SplitPanes__scroll--right'),
  leftMask: page.locator('.SplitPanes__pane--left .LineReader'),
  rightMask: page.locator('.SplitPanes__pane--right .LineReader'),
  timer: page.locator('.Timer__digits'),
  hide: page.locator('.Timer > .Pill'),
  notice: page.locator('.Timer__notice'),
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  annotate: page.locator('.ExamFrame__tool--annotate button'),
  menu: page.getByRole('menu', { name: text.moreMenu }),
  row: (label: string) => page.getByRole('menuitem', { name: label, exact: true }),
  dialog: page.getByRole('dialog'),
  panel: page.locator('.Dialog__panel'),
  switch: page.getByRole('dialog').getByRole('checkbox', { name: text.assistiveLineReader }),
  sheet: page.locator('.AnnotationSheet'),
  notes: page.getByRole('textbox', { name: text.note }),
  save: page.getByRole('button', { name: text.save, exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
});
type View = ReturnType<typeof view>;

async function open(page: Page, appUrl: string, number: number, viewport: Viewport = FLOW) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, index: indexOf(number) }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  // Home's Resume leaves the pointer over the content; park it on the header so no pane is pointed at.
  await page.mouse.move(5, 5);
  return view(page);
}

async function primary(page: Page): Promise<Modifier> {
  const reported = await page.evaluate(() => ({ platform: navigator.platform }));
  return platformOf(reported) === 'mac' ? 'Meta' : 'Control';
}
const toggle = async (page: Page) => pressCode(page, 'KeyL', [await primary(page)]);
/** The DEC-64 fallback: Control + comma, then L. */
async function fallback(page: Page) {
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, 'KeyL');
}
const savedSwitch = (page: Page) => expect.poll(async () => (await storedRecord(page, ID))?.attempt?.prefs.lineReader, { timeout: 2_000 });
const frames = (page: Page) => page.evaluate(() => new Promise<void>(done => requestAnimationFrame(() => requestAnimationFrame(() => done()))));

async function chooseFromMenu(page: Page, label: string) {
  const v = view(page);
  await v.more.click();
  await expect(v.menu).toBeVisible();
  await v.row(label).click();
}

const bottom = (box: Box) => box.y + box.height;
const right = (box: Box) => box.x + box.width;
const intersects = (a: Box, b: Box) => a.x < right(b) - 0.5 && b.x < right(a) - 0.5 && a.y < bottom(b) - 0.5 && b.y < bottom(a) - 0.5;
function sameBox(actual: Box, expected: Box, what: string) {
  for (const key of ['x', 'y', 'width', 'height'] as const) expect(Math.abs(actual[key] - expected[key]), `${what}: ${key}`).toBeLessThanOrEqual(0.5);
}

/** Whether the element on top at each of a few points of `target` (its centre and inset corners) lies inside it. */
const onTop = (target: Locator) => target.evaluate(element => {
  const box = element.getBoundingClientRect();
  const inset = Math.min(8, box.width / 4, box.height / 4);
  const points = [[box.left + box.width / 2, box.top + box.height / 2], [box.left + inset, box.top + inset],
    [box.right - inset, box.top + inset], [box.left + inset, box.bottom - inset], [box.right - inset, box.bottom - inset]];
  return points.every(([x, y]) => { const hit = document.elementFromPoint(x, y); return !!hit && (hit === element || element.contains(hit)); });
});

/** Selects offsets [start, end) of a scope through the DOM contract, as a drag across those characters would. */
async function select(page: Page, id: string, start: number, end: number) {
  await page.evaluate(([name, from, to]) => {
    const root = document.querySelector(`[data-apcy-scope="${name}"]`)!;
    const point = (offset: number, bias: 'start' | 'end') => {
      for (const run of Array.from(root.querySelectorAll('[data-apcy-o]'))) {
        const at = Number(run.getAttribute('data-apcy-o'));
        const node = run.firstChild as Text;
        if (bias === 'start' ? offset >= at && offset < at + node.data.length : offset > at && offset <= at + node.data.length) return [node, offset - at] as const;
      }
      throw new Error(`No offset ${offset} in ${name}`);
    };
    const [a, i] = point(from, 'start');
    const [b, j] = point(to, 'end');
    document.getSelection()!.setBaseAndExtent(a, i, b, j);
  }, [id, start, end] as const);
}

/**
 * The focused element's box grown by its outward focus ring, and the part of the window that every box around it,
 * the frame included, leaves visible. `fits` says whether the ringed box could fit in that part on each axis.
 */
const ringed = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement | null;
  if (!element || element === document.body) return null;
  const style = getComputedStyle(element);
  const ring = style.outlineStyle === 'none' ? 0 : Math.max(0, parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset));
  const box = element.getBoundingClientRect();
  let [left, top, right, bottom] = [0, 0, innerWidth, innerHeight];
  for (let node = element.parentElement; node; node = node.parentElement) {
    const own = getComputedStyle(node);
    const rect = node.getBoundingClientRect();
    if (own.overflowX !== 'visible') { left = Math.max(left, rect.left + node.clientLeft); right = Math.min(right, rect.left + node.clientLeft + node.clientWidth); }
    if (own.overflowY !== 'visible') { top = Math.max(top, rect.top + node.clientTop); bottom = Math.min(bottom, rect.top + node.clientTop + node.clientHeight); }
  }
  const name = `${element.className} "${(element.getAttribute('data-option') ?? element.getAttribute('aria-label') ?? element.textContent ?? '').trim().slice(0, 20)}"`;
  return {
    name, ring, visible: element.matches(':focus-visible'),
    outline: style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0,
    pane: element.closest('.SplitPanes__scroll--left') ? 'left' : element.closest('.SplitPanes__scroll--right') ? 'right' : null,
    box: { left: box.left - ring, top: box.top - ring, right: box.right + ring, bottom: box.bottom + ring },
    view: { left, top, right, bottom },
    fits: { x: box.width + 2 * ring <= right - left, y: box.height + 2 * ring <= bottom - top },
  };
});
type Ringed = NonNullable<Awaited<ReturnType<typeof ringed>>>;
function expectRingInView(now: Ringed, what: string) {
  const where = `${what}: ${now.name} ringed ${JSON.stringify(now.box)} in ${JSON.stringify(now.view)}`;
  expect(now.outline, `${where} draws a ring`).toBe(true);
  if (now.fits.x) {
    expect(now.box.left, `${where}, left`).toBeGreaterThanOrEqual(now.view.left - 0.5);
    expect(now.box.right, `${where}, right`).toBeLessThanOrEqual(now.view.right + 0.5);
  }
  if (now.fits.y) {
    expect(now.box.top, `${where}, top`).toBeGreaterThanOrEqual(now.view.top - 0.5);
    expect(now.box.bottom, `${where}, bottom`).toBeLessThanOrEqual(now.view.bottom + 0.5);
  }
}

/** The mask covers the content band exactly and none of the frame's fixed controls. */
async function expectMaskOnContent(v: View, what: string) {
  await expect(v.masks, what).toHaveCount(1);
  const [mask, content] = await Promise.all([measure(v.masks), measure(v.content)]);
  sameBox(mask, content, `${what}: the mask covers the content band exactly`);
  for (const [name, control] of [['header', v.header], ['footer', v.footer], ['timer', v.timer], ['Hide', v.hide], ['More', v.more],
    ['Annotate', v.annotate], ['question pill', v.position], ['Back', v.back], ['Next', v.next]] as const) {
    if (!await control.isVisible()) continue;
    expect(intersects(mask, await measure(control)), `${what}: the mask stays off the ${name}`).toBe(false);
    expect(await onTop(control), `${what}: the ${name} is drawn above the mask`).toBe(true);
  }
}

test.describe('the line reader with More, the annotation sheet and dialogs (#88, #86, #85)', () => {
  test('More > Assistive Technology and the shortcuts turn one switch, and the panel stays above the mask', {
    tag: ['@DEC-16', '@DEC-53', '@DEC-64', '@UI-LNR-01', '@UI-KEY-11'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 1);
    await expect(v.masks).toHaveCount(0);
    await checkRequirement('DEC-16', async () => {
      await chooseFromMenu(page, text.moreAssistive);
      await expect(v.dialog).toBeVisible();
      await expect(v.switch).not.toBeChecked();
      await v.switch.check();
      await expect(v.masks, 'the switch draws the mask under the open panel').toHaveCount(1);
      await savedSwitch(page).toBe(true);
      expect(await onTop(v.panel), 'the Assistive Technology panel is drawn above the mask').toBe(true);
      await v.dialog.getByRole('button', { name: text.close }).click();
      await expect(v.dialog).toHaveCount(0);
      await expect(v.more, 'Close returns focus to More').toBeFocused();
      await expectMaskOnContent(v, 'after Close');
    });
    await checkRequirement('DEC-64', async () => {
      await chooseFromMenu(page, text.moreAssistive);
      await expect(v.switch).toBeChecked();
      const band = await measure(v.band);
      await toggle(page);
      await fallback(page);
      await v.switch.focus();
      await page.keyboard.press('ArrowDown');
      await expect(v.switch, 'no shortcut acts behind the modal panel').toBeChecked();
      await expect(v.masks).toHaveCount(1);
      expect((await measure(v.band)).y, 'keys in the panel leave the band alone').toBeCloseTo(band.y, 0);
      await savedSwitch(page).toBe(true);
      await page.keyboard.press('Escape');
      await expect(v.dialog).toHaveCount(0);
      await expect(v.more, 'Escape returns focus to More').toBeFocused();
    });
    await checkRequirement('UI-LNR-01', async () => {
      await toggle(page);
      await expect(v.masks, 'the shortcut turns off what the panel turned on').toHaveCount(0);
      await savedSwitch(page).toBe(false);
      await chooseFromMenu(page, text.moreAssistive);
      await expect(v.switch, 'the panel shows the switch the shortcut set').not.toBeChecked();
      await page.keyboard.press('Escape');
      await v.content.focus();
      await fallback(page);
      await expect(v.masks, 'the fallback turns it on again').toHaveCount(1);
      await savedSwitch(page).toBe(true);
      await chooseFromMenu(page, text.moreAssistive);
      await expect(v.switch).toBeChecked();
      await v.switch.uncheck();
      await expect(v.masks).toHaveCount(0);
      await page.keyboard.press('Escape');
      await savedSwitch(page).toBe(false);
      await v.next.click();
      await expect(v.masks, 'off stays off on the next question').toHaveCount(0);
    });
  });

  test('a reload reopened from Home finds the switch the panel set', { tag: ['@UI-LNR-01', '@DEC-16'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 1);
    await chooseFromMenu(page, text.moreAssistive);
    await v.switch.check();
    await page.keyboard.press('Escape');
    await savedSwitch(page).toBe(true);
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(page.locator('.QuestionPane')).toBeVisible();
    await page.mouse.move(5, 5);
    await checkRequirement('UI-LNR-01', async () => {
      await expectMaskOnContent(v, 'after the reload');
      await chooseFromMenu(page, text.moreAssistive);
      await expect(v.switch).toBeChecked();
    });
  });

  test('the mask ends above the annotation sheet, and the note keeps its keys', {
    tag: ['@UI-ANN-17', '@DEC-53', '@DEC-64'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 1);
    await toggle(page);
    await expectMaskOnContent(v, 'before the sheet');
    await select(page, STEM.scope, STEM.start, STEM.end);
    await v.annotate.click();
    await expect(v.sheet).toBeVisible();
    await checkRequirement('UI-ANN-17', async () => {
      const [mask, content, sheet] = await Promise.all([measure(v.masks), measure(v.content), measure(v.sheet)]);
      sameBox(mask, content, 'the mask follows the content band as the sheet shortens it');
      expect(bottom(mask), 'the mask ends at the top of the sheet').toBeLessThanOrEqual(sheet.y + 0.5);
      expect(intersects(mask, sheet)).toBe(false);
      expect(await onTop(v.sheet), 'the sheet is drawn above the mask').toBe(true);
      expect(intersects(mask, await measure(v.header))).toBe(false);
    });
    await checkRequirement('DEC-64', async () => {
      await v.notes.click();
      await page.keyboard.type('Read slowly');
      const band = await measure(v.band);
      await toggle(page);
      await fallback(page);
      await page.keyboard.press('ArrowUp');
      await page.keyboard.press('ArrowDown');
      await expect(v.masks, 'no shortcut acts from the note').toHaveCount(1);
      expect((await measure(v.band)).y, 'arrows in the note leave the band alone').toBeCloseTo(band.y, 0);
      await expect(v.notes).toHaveValue('Read slowly');
      await savedSwitch(page).toBe(true);
    });
    await v.save.click();
    await expect(v.sheet).toHaveCount(0);
    await expect.poll(async () => {
      const record = await storedRecord(page, ID);
      return (record?.attempt?.annotations[annotationScope.stem(1)] as { items?: { note?: string }[] } | undefined)?.items?.map(item => item.note);
    }, { timeout: 3_000 }).toEqual(['Read slowly']);
    await expectMaskOnContent(v, 'after Save the mask reaches the footer again');
    await chooseFromMenu(page, text.moreAssistive);
    await checkRequirement('DEC-16', async () => {
      await expect(v.switch).toBeChecked();
      await v.switch.uncheck();
      await expect(v.masks).toHaveCount(0);
    });
    await page.keyboard.press('Escape');
    await savedSwitch(page).toBe(false);
  });

  test('a split question\'s active pane is dimmed down to the sheet, never over it', {
    tag: ['@UI-ANN-17', '@DEC-53', '@UI-LNR-03'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, { width: 1280, height: 800 });
    await toggle(page);
    await expect(v.leftMask).toHaveCount(1);
    // Pointing at the question pane makes it the active one; the selection there opens the sheet.
    const pane = await measure(v.right);
    await page.mouse.move(pane.x + pane.width / 2, pane.y + 40);
    await expect(v.rightMask).toHaveCount(1);
    await expect(v.leftMask).toHaveCount(0);
    await select(page, 'q10-option-A', 0, 6);
    await v.annotate.click();
    await expect(v.sheet).toBeVisible();
    await checkRequirement('UI-ANN-17', async () => {
      await expect(v.rightMask, 'the question pane stays the active one').toHaveCount(1);
      const [mask, scroll, sheet] = await Promise.all([measure(v.rightMask), measure(v.right), measure(v.sheet)]);
      sameBox(mask, scroll, 'the mask covers the pane\'s scroll region exactly');
      expect(bottom(mask), 'the mask ends at the top of the sheet').toBeLessThanOrEqual(sheet.y + 0.5);
      expect(await onTop(v.sheet), 'the sheet is drawn above the mask').toBe(true);
      for (const control of [v.timer, v.hide, v.more, v.annotate]) expect(intersects(mask, await measure(control))).toBe(false);
    });
    await v.notes.fill('Option A');
    await v.save.click();
    await expect(v.sheet).toHaveCount(0);
    await expect(v.rightMask).toHaveCount(1);
    const [mask, scroll, footer] = await Promise.all([measure(v.rightMask), measure(v.right), measure(v.footer)]);
    sameBox(mask, scroll, 'after Save');
    expect(bottom(mask)).toBeLessThanOrEqual(footer.y + 0.5);
  });

  test('the timer\'s notice, the controls and the Exit dialog stay above the mask', {
    tag: ['@DEC-53', '@DEC-64', '@UI-LNR-03'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 1);
    await toggle(page);
    await checkRequirement('DEC-53', async () => {
      await expectMaskOnContent(v, 'with the timer running');
      // Five minutes left: the timer opens its notice, which hangs below the header over the content band.
      await page.clock.setFixedTime(EPOCH + (MINUTES - 5) * 60_000 + 1_000);
      await expect(v.notice).toBeVisible();
      expect(await onTop(v.notice), 'the timer\'s notice is drawn above the mask').toBe(true);
      await expectMaskOnContent(v, 'with the notice open');
    });
    await checkRequirement('DEC-64', async () => {
      await chooseFromMenu(page, text.moreExit);
      await expect(v.dialog).toBeVisible();
      expect(await onTop(v.panel), 'the Exit dialog is drawn above the mask').toBe(true);
      await toggle(page);
      await fallback(page);
      await expect(v.masks, 'no shortcut acts behind the Exit dialog').toHaveCount(1);
      await savedSwitch(page).toBe(true);
      await page.keyboard.press('Escape');
      await expect(v.dialog).toHaveCount(0);
      await expect(v.more).toBeFocused();
      await toggle(page);
      await expect(v.masks, 'the shortcut works again once the dialog is gone').toHaveCount(0);
    });
  });

  test('focus keeps its whole ring in view as it moves between panes and the window shrinks', {
    tag: ['@DEC-10', '@DEC-53', '@DEC-02'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, { width: 1280, height: 768 });
    await toggle(page);
    await checkRequirement('DEC-10', async () => {
      const seen = new Set<string>();
      for (let press = 0; press < 40 && !seen.has('right'); press += 1) {
        await page.keyboard.press('Tab');
        await frames(page);
        const now = await ringed(page);
        if (!now?.pane) continue;
        seen.add(now.pane);
        expect(now.visible, `${now.name} shows the keyboard ring`).toBe(true);
        expectRingInView(now, `Tab to ${now.name}`);
        await expect(now.pane === 'left' ? v.leftMask : v.rightMask, `the mask follows focus into the ${now.pane} pane`).toHaveCount(1);
        await expect(now.pane === 'left' ? v.rightMask : v.leftMask).toHaveCount(0);
      }
      expect([...seen], 'Tab passed through both panes').toEqual(['left', 'right']);
      for (const viewport of [{ width: 1024, height: 614 }, { width: 853, height: 512 }, { width: 640, height: 384 }]) {
        await page.setViewportSize(viewport);
        await frames(page);
        await expect.poll(async () => { const now = await ringed(page); return now !== null && now.box.bottom <= now.view.bottom + 0.5 && now.box.top >= now.view.top - 0.5; },
          { message: `the focused control and its ring in a ${viewport.width}×${viewport.height} window`, timeout: 2_000 }).toBe(true);
        expectRingInView((await ringed(page))!, `${viewport.width}×${viewport.height}`);
        await expect(v.rightMask, 'the mask stays on the focused pane').toHaveCount(1);
      }
      await page.setViewportSize({ width: 1280, height: 768 });
      await frames(page);
      await page.keyboard.press('Shift+Tab');
      for (let press = 0; press < 40; press += 1) {
        const now = await ringed(page);
        if (now?.pane === 'left') break;
        await page.keyboard.press('Shift+Tab');
        await frames(page);
      }
      const back = (await ringed(page))!;
      expect(back.pane, 'Shift+Tab returns to the stimulus pane').toBe('left');
      expectRingInView(back, 'back in the stimulus pane');
      await expect(v.leftMask).toHaveCount(1);
      await expect(v.rightMask).toHaveCount(0);
    });
  });

  test('a pointer at rest over the pane does not take the band back when the keyboard scrolls the pane', {
    tag: ['@DEC-53', '@UI-LNR-04'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 35, { width: 1280, height: 600 });
    const room = await v.content.evaluate(element => element.scrollHeight - element.clientHeight);
    expect(room, 'question 35 overflows a 600 px window').toBeGreaterThan(44);
    await toggle(page);
    const content = await measure(v.content);
    // The student points at the middle of the pane, then reads on with the keyboard without moving the mouse.
    await page.mouse.move(content.x + 40, content.y + content.height / 2);
    const centreOff = async (y: number) => { const band = await measure(v.band); return Math.abs(band.y + band.height / 2 - y); };
    await expect.poll(() => centreOff(content.y + content.height / 2), { message: 'the band follows the pointer' }).toBeLessThanOrEqual(1);
    await v.content.focus();
    await checkRequirement('DEC-53', async () => {
      for (let press = 0; press < Math.ceil(content.height / 22) + 2; press += 1) await page.keyboard.press('ArrowDown');
      await frames(page);
      expect(bottom(await measure(v.band)), 'the band rests on the bottom edge').toBeCloseTo(bottom(content), 0);
      expect(await v.content.evaluate(element => element.scrollTop), 'and the pane scrolled under the resting pointer').toBeGreaterThan(0);
      for (let press = 0; press < Math.ceil((content.height + room) / 22) + 2; press += 1) await page.keyboard.press('ArrowUp');
      await frames(page);
      expect((await measure(v.band)).y, 'the band reached the top edge').toBeCloseTo(content.y, 0);
      expect(await v.content.evaluate(element => element.scrollTop)).toBe(0);
      // Moving the mouse is pointing again.
      await page.mouse.move(content.x + 40, content.y + content.height / 2 + 30);
      await expect.poll(() => centreOff(content.y + content.height / 2 + 30)).toBeLessThanOrEqual(1);
    });
  });

  test('the note keeps its ring in view when the window shrinks with the sheet open', {
    tag: ['@DEC-10', '@UI-ANN-17'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 1, { width: 1280, height: 768 });
    await toggle(page);
    await select(page, STEM.scope, STEM.start, STEM.end);
    await v.annotate.click();
    await expect(v.sheet).toBeVisible();
    await v.notes.focus();
    await checkRequirement('DEC-10', async () => {
      for (const viewport of [{ width: 1024, height: 614 }, { width: 853, height: 512 }, { width: 640, height: 384 }]) {
        await page.setViewportSize(viewport);
        await frames(page);
        await expect(v.notes).toBeFocused();
        await expect.poll(async () => { const now = await ringed(page); return now !== null && now.box.bottom <= now.view.bottom + 0.5 && now.box.top >= now.view.top - 0.5; },
          { message: `the note and its ring in a ${viewport.width}×${viewport.height} window`, timeout: 2_000 }).toBe(true);
        expectRingInView((await ringed(page))!, `${viewport.width}×${viewport.height}`);
        const [mask, sheet] = await Promise.all([measure(v.masks), measure(v.sheet)]);
        expect(bottom(mask), 'the mask still ends at the sheet').toBeLessThanOrEqual(sheet.y + 0.5);
      }
    });
  });
});
