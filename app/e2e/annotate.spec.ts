import type { Locator, Page } from '@playwright/test';
import { annotationScope, defaultStyle } from '../src/annotations/index.ts';
import { t, text } from '../src/text/catalogue.ts';
import { blockLine } from '../src/text/blocks.ts';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectPixel, expectStyle, measure, pressCode } from './harness.ts';
import { EPOCH, questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';

/**
 * The annotate tool of #85 in the built app, over HTTP in Chromium and WebKit (ADR 0002 section 7). A sitting written
 * by the real engine is seeded; what Save writes is read back from what the app stored. Measured records are asserted
 * at their reference viewport, 1920×1080 at device scale 1 (CAP-ANN); the new, edit and saved states are asserted
 * again at 200% webview zoom, modelled as in annotations.spec.ts by halving a 1280×768 window to 640×384 (ADR 0002).
 */
const REFERENCE = { width: 1920, height: 1080 } as const;
const ZOOMED = { width: 640, height: 384 } as const;
const PACK = questionPackage();
const SET_FIRST = PACK.section1.questions.findIndex(question => question.number === 10);
const SET_ID = (PACK.section1.questions[SET_FIRST].stimulus as { ref: string }).ref;
/** "Placeholder stem for question 1.": the words "stem for question". */
const STEM = { scope: 'q1-stem', start: 12, end: 29, words: 'stem for question' } as const;
const RECORD = 'e2e-annotate';
test.use({ deviceScaleFactor: 1 });

async function open(page: Page, appUrl: string, viewport: { width: number; height: number } = REFERENCE, index = 0) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: RECORD, index }));
  await page.goto(appUrl);
  await resumeFromHome(page, RECORD);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return view(page);
}

const view = (page: Page) => ({
  annotate: page.locator('.ExamFrame__tool--annotate button'),
  annotateLabel: page.locator('.ExamFrame__tool--annotate .ToolButton__label'),
  footer: page.locator('.ExamFrame__footer'),
  frameBody: page.locator('.ExamFrame__body'),
  sheet: page.locator('.AnnotationSheet'),
  title: page.locator('.AnnotationSheet__title'),
  heading: page.locator('.AnnotationSheet__heading'),
  lead: page.locator('.AnnotationSheet__lead'),
  close: page.locator('.AnnotationSheet__close'),
  body: page.locator('.AnnotationSheet__body'),
  swatch: page.locator('.AnnotationSheet__swatch'),
  palette: page.getByRole('menu', { name: text.highlightColours }),
  underline: page.getByRole('button', { name: text.underline, exact: true }),
  notes: page.getByRole('textbox', { name: text.note }),
  save: page.getByRole('button', { name: text.save, exact: true }),
  cancel: page.getByRole('button', { name: text.cancel, exact: true }),
  remove: page.getByRole('button', { name: text.deleteHighlight, exact: true }),
  hint: page.locator('.AnnotateHint[role="status"]'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
});
type View = ReturnType<typeof view>;

test('another window taking ownership closes the draft and prevents editing saved marks', async ({ page, appUrl }) => {
  const v = await open(page, appUrl);
  await select(page, STEM.scope, STEM.start, STEM.end);
  await v.annotate.click();
  await v.notes.fill('Saved note');
  await v.save.click();
  // Let the debounced save reach storage before the other window claims it.
  await savedItems(page, annotationScope.stem(1)).toEqual([expect.objectContaining({ order: 1, note: 'Saved note' })]);
  await marks(page, 1).first().click();
  await v.notes.fill('Unsaved edit');
  const other = await page.context().newPage();
  await other.clock.setFixedTime(EPOCH);
  await other.goto(appUrl);
  await resumeFromHome(other, RECORD);
  await expect(page.locator('.ReadOnlyNotice')).toBeVisible();
  await expect(v.sheet).toHaveCount(0);
  await marks(page, 1).first().click();
  await v.annotate.click();
  await expect(v.sheet).toHaveCount(0);
  await marks(other, 1).first().click();
  await expect(view(other).notes).toHaveValue('Saved note');
  await other.close();
});

const scope = (page: Page, id: string) => page.locator(`[data-apcy-scope="${id}"]`);
const marks = (page: Page, order: number) => page.locator(`[data-apcy-mark~="${order}"]`);
const painted = (page: Page, order: number) => marks(page, order).evaluateAll(list => list.map(mark => mark.textContent).join(''));
const css = (locator: Locator, property: string, pseudo?: string) =>
  locator.evaluate((element, [name, after]) => getComputedStyle(element, after).getPropertyValue(name), [property, pseudo ?? null] as const);
const savedItems = (page: Page, key: string) => expect.poll(async () => {
  const record = await storedRecord(page, RECORD);
  return (record?.attempt?.annotations[key] as { items?: unknown[] } | undefined)?.items;
}, { timeout: 3_000 });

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

/** Drags the pointer across characters [start, end) of a scope, as a student selects text. */
async function drag(page: Page, id: string, start: number, end: number) {
  const box = (offset: number) => page.evaluate(([name, at]) => {
    const root = document.querySelector(`[data-apcy-scope="${name}"]`)!;
    for (const run of Array.from(root.querySelectorAll('[data-apcy-o]'))) {
      const first = Number(run.getAttribute('data-apcy-o'));
      const node = run.firstChild as Text;
      if (at < first || at >= first + node.data.length) continue;
      const range = document.createRange();
      range.setStart(node, at - first);
      range.setEnd(node, at - first + 1);
      const rect = range.getBoundingClientRect();
      return { x: rect.left, y: rect.top, width: rect.width, height: rect.height };
    }
    throw new Error(`No character ${at} in ${name}`);
  }, [id, offset] as const);
  const from = await box(start);
  const to = await box(end - 1);
  await page.mouse.move(from.x + from.width * 0.25, from.y + from.height / 2);
  await page.mouse.down();
  await page.mouse.move(to.x + to.width * 0.75, to.y + to.height / 2, { steps: 10 });
  await page.mouse.up();
  await expect.poll(() => page.evaluate(() => document.getSelection()?.toString() ?? '')).toBe((await scope(page, id).textContent())!.slice(start, end));
}

async function chooseColour(v: View, label: string) {
  await v.swatch.click();
  await expect(v.palette).toBeVisible();
  await v.palette.getByRole('menuitemradio', { name: label }).click();
  await expect(v.palette).toHaveCount(0);
}

test('the sheet matches its measured and decided geometry and colours, and Save, edit and Delete reach storage', {
  tag: ['@UI-ANN-01', '@UI-ANN-02', '@UI-ANN-03', '@UI-ANN-04', '@UI-ANN-05', '@UI-ANN-06', '@UI-ANN-07', '@UI-ANN-08',
    '@UI-ANN-09', '@UI-ANN-10', '@UI-ANN-11', '@UI-ANN-12', '@UI-ANN-13', '@UI-ANN-14', '@UI-ANN-17', '@UI-ANN-18',
    '@UI-ANN-19', '@UI-ANN-21', '@UI-ANN-22', '@UI-ANN-23', '@UI-ANN-25', '@UI-ANN-26', '@DEC-47', '@DEC-48', '@DEC-49', '@DEC-50'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl);
  const stemKey = annotationScope.stem(1);
  await drag(page, STEM.scope, STEM.start, STEM.end);
  await checkRequirement('DEC-47', async () => {
    await expect(v.annotate).toBeEnabled();
    expect(await css(v.annotate, 'color')).toBe('rgb(28, 28, 28)');
  });
  await shot('selection-active-tool', 'viewport');

  await v.annotate.click();
  const dialog = page.getByRole('dialog', { name: `${text.sheetNew} ${t('sheetQuote', { quote: STEM.words })}` });
  await checkRequirement('UI-ANN-01', async () => {
    await expect(dialog).toBeVisible();
    expect(await painted(page, 1)).toBe(STEM.words);
    expect(await page.evaluate(() => document.getSelection()!.isCollapsed)).toBe(true);
    await expect(v.notes).toBeFocused();
  });
  await expectBox(v.sheet, 'UI-ANN-02', { property: 'height' });
  await checkRequirement('UI-ANN-17', async () => {
    const [sheet, footer] = [await measure(v.sheet), await measure(v.footer)];
    expect(sheet).toEqual({ x: 0, y: REFERENCE.height - 300, width: REFERENCE.width, height: 300 });
    expect(footer.y).toBeGreaterThanOrEqual(sheet.y);
    expect(footer.y + footer.height).toBeLessThanOrEqual(sheet.y + sheet.height);
    await expect(page.locator('.Scrim')).toHaveCount(0);
    await expect(v.footer).toHaveAttribute('inert', '');
  });
  await expectBox(v.title, 'UI-ANN-03', { property: 'height' });
  await expectStyle(v.title, 'background-color', 'UI-ANN-04');
  await expectStyle(v.body, 'background-color', 'UI-ANN-05');
  await expectPixel(page, { x: 100, y: (await measure(v.body)).y + 6 }, 'UI-ANN-05');
  await checkRequirement('UI-ANN-06', async () => {
    expect(await css(v.lead, 'font-weight')).toBe('700');
    await expect(v.heading).toHaveText(`${text.sheetNew} ${t('sheetQuote', { quote: STEM.words })}`);
    const [heading, close] = [await measure(v.heading), await measure(v.close)];
    expect(close.x).toBeGreaterThan(heading.x + heading.width);
    expect(REFERENCE.width - (close.x + close.width)).toBeLessThanOrEqual(24);
  });
  await checkRequirement('UI-ANN-21', async () => {
    await expect(v.close).toHaveText(text.close);
    expect(await css(v.close, 'text-transform')).toBe('uppercase');
    expect(await css(v.close, 'font-weight')).toBe('700');
    expect(await css(v.close, 'color')).toBe('rgb(255, 255, 255)');
    await expect(v.close.locator('svg')).toHaveCount(1);
  });
  await checkRequirement('UI-ANN-07', async () => {
    const [swatch, notes, save] = [await measure(v.swatch), await measure(v.notes), await measure(v.save)];
    expect(swatch.y + swatch.height).toBeLessThan(notes.y);
    expect(notes.y + notes.height).toBeLessThan(save.y);
  });
  await expectBox(v.notes, 'UI-ANN-08');
  await checkRequirement('UI-ANN-08', async () => {
    expect(await css(v.notes, 'border-top-width')).toBe('1px');
    expect(await css(v.notes, 'resize')).toBe('none');
    await expect(v.notes).toHaveAttribute('maxlength', '250');
  });
  await expectBox(v.save, 'UI-ANN-09');
  await expectStyle(v.save, 'background-color', 'UI-ANN-10');
  await checkRequirement('UI-ANN-09', async () => {
    expect(await css(v.save, 'color')).toBe('rgb(255, 255, 255)');
    expect(await css(v.save, 'font-weight')).toBe('700');
  });
  for (const control of [v.swatch, v.notes, v.save]) await expectBox(control, 'UI-ANN-11', { property: 'x' });
  await expectStyle(v.swatch, 'background-color', 'UI-ANN-12');
  await expectBox(v.swatch, 'UI-ANN-25', { property: 'width' });
  await expectBox(v.swatch, 'UI-ANN-25', { property: 'height' });
  await checkRequirement('UI-ANN-25', async () => {
    expect(await css(v.swatch, 'border-top-left-radius')).toBe('50%');
    expect(await css(v.swatch, 'border-top-color')).toBe('rgb(28, 28, 28)');
  });
  await expectBox(v.underline, 'UI-ANN-26');
  await checkRequirement('DEC-49', async () => {
    await expect(v.underline).toHaveAttribute('aria-pressed', 'false');
    expect(await css(v.underline, 'background-color')).toBe('rgb(255, 255, 255)');
  });
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-13');
  await page.mouse.move(5, 300);
  await expectStyle(v.annotate, 'color', 'UI-ANN-18');
  await checkRequirement('UI-ANN-18', async () => {
    expect(await css(v.annotate, 'color')).toBe('rgb(118, 118, 118)');
    expect(await css(v.annotateLabel, 'background-color', '::after')).toBe('rgba(0, 0, 0, 0)');
    await expect(v.annotate).toHaveAttribute('aria-expanded', 'true');
    await v.annotate.hover();
    expect(await css(v.annotate, 'color')).toBe('rgb(108, 108, 108)');
    await page.mouse.down();
    expect(await css(v.annotate, 'color')).toBe('rgb(99, 99, 99)');
    await page.mouse.move(5, 300);
    await page.mouse.up();
  });
  await checkRequirement('UI-ANN-22', async () => {
    const [save, cancel] = [await measure(v.save), await measure(v.cancel)];
    expect(cancel.x).toBeGreaterThan(save.x + save.width);
    expect(await css(v.cancel, 'font-weight')).toBe('700');
    expect(await css(v.cancel, 'background-color')).toBe('rgba(0, 0, 0, 0)');
    expect(await css(v.cancel, 'border-top-width')).toBe('0px');
  });
  await checkRequirement('DEC-50', () => expect(v.remove).toHaveCount(0));
  await page.mouse.move(5, 300);
  await shot('sheet-new', 'viewport');

  await v.notes.fill('Compare with the log');
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
  await savedItems(page, stemKey).toEqual([expect.objectContaining({ order: 1, note: 'Compare with the log', style: { colour: 'yellow', underline: false } })]);
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-23');
  await checkRequirement('DEC-48', async () => {
    const edge = await css(marks(page, 1).first(), 'box-shadow');
    expect(edge).toContain('rgb(200, 184, 122)');
    expect(edge).toContain('-1px');
    await expect(v.annotate).toHaveAttribute('aria-expanded', 'false');
    expect(await css(v.annotate, 'color')).toBe('rgb(28, 28, 28)');
  });
  await page.mouse.move(5, 300);
  await shot('saved-highlight-at-rest', 'viewport');

  await marks(page, 1).first().click();
  const editing = page.getByRole('dialog', { name: `${text.sheetEdit} ${t('sheetQuote', { quote: STEM.words })}` });
  await checkRequirement('DEC-50', async () => {
    await expect(editing).toBeVisible();
    await expect(v.notes).toHaveValue('Compare with the log');
    const [cancel, remove] = [await measure(v.cancel), await measure(v.remove)];
    expect(remove.x).toBeGreaterThan(cancel.x + cancel.width);
  });
  await checkRequirement('UI-ANN-19', async () => {
    expect(await css(v.remove, 'color')).toBe('rgb(171, 35, 53)');
    expect(await css(v.remove, 'font-weight')).toBe('700');
  });
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-13');
  await shot('sheet-edit', 'viewport');

  await chooseColour(v, text.colourPink);
  await checkRequirement('DEC-48', async () => {
    expect(await css(v.swatch, 'background-color')).toBe('rgb(248, 201, 220)');
    await expect(v.swatch).toHaveAccessibleName(t('highlightColourIs', { colour: text.colourPink }));
  });
  await v.underline.click();
  await checkRequirement('DEC-49', async () => {
    await expect(v.underline).toHaveAttribute('aria-pressed', 'true');
    expect(await css(v.underline, 'background-color')).toBe('rgb(0, 106, 189)');
    expect(await css(v.underline, 'color')).toBe('rgb(255, 255, 255)');
  });
  await v.notes.fill('Port 22 only');
  await v.save.click();
  await checkRequirement('UI-ANN-14', async () => {
    await savedItems(page, stemKey).toEqual([expect.objectContaining({ order: 1, note: 'Port 22 only', style: { colour: 'pink', underline: true } })]);
    expect(await css(marks(page, 1).first(), 'background-color')).toBe('rgb(248, 201, 220)');
    const line = await css(marks(page, 1).first(), 'box-shadow');
    expect(line).toContain('-2px');
    expect(line).toContain('rgb(28, 28, 28)');
    await marks(page, 1).first().click();
    await v.remove.click();
    await expect(v.sheet).toHaveCount(0);
    await expect(scope(page, STEM.scope).locator('mark')).toHaveCount(0);
    await savedItems(page, stemKey).toEqual([]);
  });
});

test('the sheet is a keyboard-operable dialog; highlights reopen with Enter and Space; every dismissal discards', {
  tag: ['@DEC-47', '@DEC-48', '@DEC-49', '@DEC-50', '@DEC-52', '@DEC-14', '@UI-ANN-16', '@UI-ANN-24'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl);
  const stemKey = annotationScope.stem(1);
  await checkRequirement('DEC-47', async () => {
    await v.annotate.focus();
    await page.keyboard.press('Enter');
    await expect(v.sheet).toHaveCount(0);
    await expect(v.hint).toHaveText(text.annotateNeedsSelection);
    await select(page, STEM.scope, 0, 4);
    await expect(v.hint).toHaveText('');
  });

  await select(page, STEM.scope, STEM.start, STEM.end);
  await v.annotate.focus();
  await page.keyboard.press('Enter');
  await checkRequirement('DEC-47', async () => {
    await expect(page.getByRole('dialog')).toHaveAccessibleName(`${text.sheetNew} ${t('sheetQuote', { quote: STEM.words })}`);
    await expect(v.notes).toBeFocused();
  });
  await page.keyboard.type('Keyboard note');
  await page.keyboard.press('Shift+Tab');
  await expect(v.underline).toBeFocused();
  await page.keyboard.press('Space');
  await page.keyboard.press('Shift+Tab');
  await expect(v.swatch).toBeFocused();
  await page.keyboard.press('Enter');
  await checkRequirement('DEC-48', async () => {
    await expect(v.palette.getByRole('menuitemradio', { name: text.colourYellow })).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(v.palette.getByRole('menuitemradio', { name: text.colourBlue })).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(v.palette).toHaveCount(0);
    await expect(v.swatch).toBeFocused();
    await expect(v.swatch).toHaveAccessibleName(t('highlightColourIs', { colour: text.colourBlue }));
  });
  await page.keyboard.press('Enter');
  await page.keyboard.press('Escape');
  await expect(v.palette).toHaveCount(0);
  await expect(v.sheet).toBeVisible();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  await expect(v.notes).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(v.save).toBeFocused();
  await page.keyboard.press('Enter');
  await savedItems(page, stemKey).toEqual([expect.objectContaining({ note: 'Keyboard note', style: { colour: 'blue', underline: true } })]);
  await expect(v.annotate).toBeFocused();

  const start = page.locator('[data-apcy-start="1"]');
  await checkRequirement('UI-ANN-16', async () => {
    await start.hover();
    await start.focus();
    await expect(v.sheet).toHaveCount(0);
    await expect(start).toHaveAttribute('role', 'button');
  });
  await page.keyboard.press('Enter');
  await checkRequirement('DEC-52', async () => {
    await expect(v.notes).toHaveValue('Keyboard note');
    await v.notes.fill('Not kept');
    await page.keyboard.press('Escape');
    await expect(v.sheet).toHaveCount(0);
    await expect(start).toBeFocused();
    await savedItems(page, stemKey).toEqual([expect.objectContaining({ note: 'Keyboard note' })]);
  });
  await checkRequirement('UI-ANN-24', async () => {
    await page.keyboard.press('Space');
    await v.notes.fill('Not kept either');
    await v.close.click();
    await start.focus();
    await page.keyboard.press('Space');
    await expect(v.notes).toHaveValue('Keyboard note');
  });
  await shot('sheet-edit-keyboard', 'viewport');
  await checkRequirement('DEC-50', async () => {
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await expect(v.remove).toBeFocused();
    await page.keyboard.press('Enter');
    await savedItems(page, stemKey).toEqual([]);
  });

  // DEC-52 and DEC-14: a new draft leaves nothing behind after Cancel, CLOSE, Escape or Annotate again.
  await checkRequirement('DEC-14', async () => {
    for (const dismiss of [() => v.cancel.click(), () => v.close.click(), () => page.keyboard.press('Escape'), () => v.annotate.click()]) {
      await select(page, STEM.scope, STEM.start, STEM.end);
      await v.annotate.click();
      await expect(marks(page, 1)).toHaveText(STEM.words);
      await dismiss();
      await expect(v.sheet).toHaveCount(0);
      await expect(page.locator('.QuestionPane mark')).toHaveCount(0);
    }
    expect((await storedRecord(page, RECORD))!.attempt!.annotations[stemKey]).toEqual({ v: 1, items: [] });
  });
});

test('a highlight on a set stimulus shows on every question of the set and survives a reload', {
  tag: ['@DEC-51', '@UI-ANN-20', '@UI-SPLIT-09', '@DEC-50'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl, REFERENCE, SET_FIRST);
  const stimulus = scope(page, `stimulus-${SET_ID}`);
  const key = annotationScope.stimulus(SET_ID);
  const text0 = (await stimulus.textContent())!;
  const from = text0.indexOf('placeholder event 2');
  await drag(page, `stimulus-${SET_ID}`, from, from + 'placeholder event 2'.length);
  await v.annotate.click();
  await v.notes.fill('Shared across the set');
  await v.save.click();
  await savedItems(page, key).toEqual([expect.objectContaining({ note: 'Shared across the set' })]);
  // A note on question 10's stem stays with question 10 (UI-ANN-20).
  await select(page, 'q10-stem', 0, 11);
  await v.annotate.click();
  await v.save.click();
  await checkRequirement('DEC-51', async () => {
    await v.next.click();
    await expect(scope(page, 'q11-stem')).toBeAttached();
    expect(await painted(page, 1)).toBe('placeholder event 2');
    await expect(page.locator('[data-apcy-mark~="2"]')).toHaveCount(0);
  });
  await page.reload();
  await resumeFromHome(page, RECORD);
  await expect(scope(page, 'q11-stem')).toBeAttached();
  await checkRequirement('UI-SPLIT-09', async () => {
    expect(await painted(page, 1)).toBe('placeholder event 2');
    await marks(page, 1).first().click();
    await expect(v.notes).toHaveValue('Shared across the set');
    await expect(v.heading).toContainText('placeholder event 2');
  });
  await shot('set-stimulus-reloaded', 'viewport');
  await v.cancel.click();
  await checkRequirement('UI-ANN-20', async () => {
    await v.back.click();
    await expect(scope(page, 'q10-stem')).toBeAttached();
    expect(await painted(page, 2)).toBe((await scope(page, 'q10-stem').textContent())!.slice(0, 11));
    expect(await painted(page, 1)).toBe('placeholder event 2');
  });
  await checkRequirement('DEC-50', async () => {
    // A click on a highlight inside an answer choice opens the highlight and does not choose the answer.
    await select(page, 'q10-option-C', 0, 6);
    await v.annotate.click();
    await v.save.click();
    await marks(page, 3).first().click();
    await expect(v.sheet).toBeVisible();
    await expect(page.locator('.Choice[aria-checked="true"]')).toHaveCount(0);
    await v.cancel.click();
  });
});

test('a drag that starts inside a saved highlight selects text, and Annotate then edits that highlight', {
  tag: ['@DEC-50', '@DEC-47'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl, { width: 1280, height: 800 });
  await select(page, STEM.scope, STEM.start, STEM.end);
  await v.annotate.click();
  await v.notes.fill('First');
  await v.save.click();
  await checkRequirement('DEC-50', async () => {
    // The saved mark is a keyboard stop, but pressing on it to start a drag still selects text and opens nothing.
    await drag(page, STEM.scope, STEM.start + 2, STEM.end + 2);
    await expect(v.sheet).toHaveCount(0);
    await v.annotate.click();
    await expect(page.getByRole('dialog')).toHaveAccessibleName(`${text.sheetEdit} ${t('sheetQuote', { quote: STEM.words })}`);
    await expect(v.notes).toHaveValue('First');
    await expect(page.locator('[data-apcy-mark]')).toHaveCount(1);
  });
});

test('at 200% zoom the new, edit and saved states keep their sizes, anchored to the frame', {
  tag: ['@DEC-02', '@UI-ANN-02', '@UI-ANN-03', '@UI-ANN-08', '@UI-ANN-09', '@UI-ANN-13', '@UI-ANN-23', '@DEC-50'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl, ZOOMED);
  await select(page, STEM.scope, STEM.start, STEM.end);
  await v.annotate.click();
  await checkRequirement('DEC-02', async () => {
    expect(await page.evaluate(() => [innerWidth, innerHeight])).toEqual([640, 384]);
    await expect(page.getByRole('dialog')).toHaveAccessibleName(`${text.sheetNew} ${t('sheetQuote', { quote: STEM.words })}`);
    // Below the 960 × 540 floor the whole frame scrolls (ADR 0001 section 13); the sheet sits at its bottom.
    const [sheet, body] = [await measure(v.sheet), await measure(v.frameBody)];
    expect(Math.abs(sheet.y + sheet.height - (body.y + body.height))).toBeLessThanOrEqual(1);
    expect(sheet.width).toBe(body.width);
    await expect(v.notes).toBeFocused();
    await expect(v.notes).toBeInViewport();
  });
  await expectBox(v.sheet, 'UI-ANN-02', { property: 'height' });
  await expectBox(v.title, 'UI-ANN-03', { property: 'height' });
  await expectBox(v.notes, 'UI-ANN-08');
  await expectBox(v.save, 'UI-ANN-09');
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-13');
  await shot('sheet-new-200', 'viewport');
  await v.notes.fill('Zoomed');
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-23');
  await marks(page, 1).first().scrollIntoViewIfNeeded();
  await shot('saved-highlight-200', 'viewport');
  await marks(page, 1).first().click();
  await checkRequirement('DEC-50', async () => {
    await expect(page.getByRole('dialog')).toHaveAccessibleName(`${text.sheetEdit} ${t('sheetQuote', { quote: STEM.words })}`);
    await expect(v.notes).toHaveValue('Zoomed');
    await expect(v.remove).toBeVisible();
  });
  await expectStyle(marks(page, 1).first(), 'background-color', 'UI-ANN-13');
  await shot('sheet-edit-200', 'viewport');
  await v.remove.click();
  await expect(page.locator('.QuestionPane mark')).toHaveCount(0);
});

for (const [number, width, height] of [[50, 1280, 768], [35, 1366, 768], [10, 960, 540]]) {
  test(`Q${number} keeps keyboard focus and the full choice ring above the sheet at ${width}×${height}`, {
    tag: ['@DEC-10', '@DEC-33', '@UI-ANN-17'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, { width, height }, number - 1);
    const choices = page.getByRole('radio');
    await choices.last().click();
    await expect(choices.last()).toHaveAttribute('aria-checked', 'true');
    await select(page, `q${number}-stem`, 0, 11);
    await v.annotate.click();
    await expect(v.notes).toBeFocused();
    for (let step = 0; step < 4; step++) await page.keyboard.press('Shift+Tab');
    const visibleChoice = async (radio: Locator) => {
      await expect(radio).toBeFocused();
      const ring = Number.parseFloat(await css(radio, 'outline-width'));
      expect(ring).toBe(3);
      const { y, height } = await measure(radio);
      const band = await measure(page.locator('.ExamFrame__content'));
      expect(y - ring).toBeGreaterThanOrEqual(band.y);
      expect(y + height + ring).toBeLessThanOrEqual((await measure(v.sheet)).y);
    };
    await visibleChoice(choices.last());
    await page.keyboard.press('Space');
    await expect(page.getByRole('radio', { checked: true })).toHaveCount(0);
    await page.keyboard.press('Home');
    await visibleChoice(choices.first());
    await page.keyboard.press('ArrowDown');
    await visibleChoice(choices.nth(1));
    await page.keyboard.press('Escape');
    await expect(v.sheet).toHaveCount(0);
  });
}

test('Q20 quotes table headings as separate words when adding and editing', {
  tag: ['@UI-ANN-06', '@DEC-50'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl, REFERENCE, 19);
  const table = page.locator('.Table__head [data-apcy-o]');
  const start = Number(await table.first().getAttribute('data-apcy-o'));
  const end = Number(await table.last().getAttribute('data-apcy-o')) + (await table.last().textContent())!.length;
  const id = await table.first().evaluate(el => el.closest('[data-apcy-scope]')!.getAttribute('data-apcy-scope')!);
  await select(page, id, start, end);
  await v.annotate.click();
  const quote = t('sheetQuote', { quote: 'name mode owner' });
  await expect(v.heading).toHaveText(`${text.sheetNew} ${quote}`);
  await v.save.click();
  expect(await painted(page, 1)).toBe('namemodeowner');
  await marks(page, 1).last().click();
  await expect(v.heading).toHaveText(`${text.sheetEdit} ${quote}`);
});

test('Q10 reveals every fitting log fragment on new and edit, and returns from a later fragment to its keyboard stop', {
  tag: ['@UI-ANN-06', '@UI-ANN-17', '@DEC-50', '@DEC-52'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl, { width: 960, height: 540 }, SET_FIRST);
  const id = `stimulus-${SET_ID}`;
  const rows = await scope(page, id).locator('.Log__text').allTextContents();
  const passage = [rows[3].slice(-7), rows[4], rows[5]];
  const end = (await scope(page, id).textContent())!.length;
  await select(page, id, end - passage.join('').length, end);
  await v.annotate.click();
  const checkPassage = async (lead: string) => {
    await expect(v.notes).toBeFocused();
    const pane = await measure(page.locator('.SplitPanes__scroll--left'));
    const sheet = await measure(v.sheet);
    const fragments = marks(page, 1);
    await expect(fragments).toHaveCount(3);
    for (const fragment of await fragments.all()) {
      const { y, height } = await measure(fragment);
      expect(y).toBeGreaterThanOrEqual(pane.y);
      expect(y + height).toBeLessThanOrEqual(sheet.y);
    }
    await expect(v.heading).toHaveText(`${lead} ${t('sheetQuote', { quote: passage.join(' ') })}`);
  };
  await checkPassage(text.sheetNew);
  await v.save.click();
  await marks(page, 1).last().click();
  await checkPassage(text.sheetEdit);
  await v.cancel.click();
  const stop = page.locator('[data-apcy-start="1"]');
  await expect(stop).toBeFocused();
  await expect(stop).toHaveAccessibleName(/Edit highlight.*event 4.*event 5.*event 6/);
  await page.keyboard.press('Space');
  await expect(v.notes).toBeFocused();
});

test('coincident and overlapping saved highlights each have a named, independent keyboard stop', {
  tag: ['@DEC-50', '@DEC-51', '@DEC-52'],
}, async ({ page, appUrl }) => {
  const record = sittingRecord({ id: RECORD });
  const key = annotationScope.stem(1);
  const items = [11, 20, 20].map((end, i) => ({
    order: i + 1, style: defaultStyle, note: `Note ${i + 1}`, anchor: { scope: key, startBlock: '0', endBlock: '0', start: 0, end },
  }));
  record.attempt!.annotations = { [key]: { v: 1, items } };
  await seedSitting(page, record);
  await page.goto(appUrl);
  await resumeFromHome(page, RECORD);
  const v = view(page);
  const stem = scope(page, STEM.scope);
  await expect(stem.locator('[data-apcy-start]')).toHaveCount(3);
  await expect(stem.locator('mark mark, [role="button"] [role="button"]')).toHaveCount(0);
  const original = 'Placeholder stem for question 1.';
  expect(await stem.textContent()).toBe(original);
  await page.locator('.QuestionBar__eliminator button').focus();
  for (const { order, note, anchor } of items) {
    await page.keyboard.press('Tab');
    const stop = stem.locator(`[data-apcy-start="${order}"]`);
    await expect(stop).toBeFocused();
    await expect(stop).toHaveAccessibleName(new RegExp(`Edit highlight ${order}.*${original.slice(0, anchor.end)}`));
    await page.keyboard.press(order === 2 ? 'Space' : 'Enter');
    await expect(v.notes).toHaveValue(note);
    if (order === 2) {
      await v.notes.fill('Only the second');
      await v.save.click();
    } else await page.keyboard.press('Escape');
    await expect(stop).toBeFocused();
  }
  await savedItems(page, key).toEqual([items[0], { ...items[1], note: 'Only the second' }, items[2]]);
  await select(page, STEM.scope, 0, 5);
  await v.annotate.click();
  await expect(v.notes).toHaveValue('Note 1');
});

test('a saved choice highlight has its own button outside the radio and preserves the answer and radio name', {
  tag: ['@DEC-33', '@DEC-50'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl);
  const radios = page.getByRole('radio');
  await radios.first().click();
  await drag(page, 'q1-option-B', 0, 11);
  await v.annotate.click();
  await v.notes.fill('On choice B');
  await v.save.click();
  await expect(page.locator('[role="radio"] :is(button, [role="button"], [data-apcy-start])')).toHaveCount(0);
  await expect(radios.nth(1)).toHaveAccessibleName('B Placeholder option B for question 1.');
  const stop = page.locator('[data-apcy-start="1"]');
  await expect(stop).toHaveAccessibleName(/Edit highlight.*Placeholder/);
  await radios.first().focus();
  await page.keyboard.press('Tab');
  await expect(stop).toBeFocused();
  await expect(page.locator('[role="radio"][tabindex="0"]')).toHaveCount(1);
  await page.keyboard.press('Space');
  await expect(v.notes).toHaveValue('On choice B');
  await v.cancel.click();
  await expect(stop).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(radios.first()).toBeFocused();
  await marks(page, 1).first().click();
  await expect(v.notes).toHaveValue('On choice B');
  await v.cancel.click();
  await expect(stop).toBeFocused();
  await expect(radios.first()).toHaveAttribute('aria-checked', 'true');
});

test('Q10 split keeps the selected radio, four eliminator controls and each choice highlight independent', {
  tag: ['@DEC-12', '@DEC-33', '@DEC-35', '@DEC-37', '@DEC-50', '@DEC-52', '@UI-SPLIT-09'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl, { width: 1280, height: 800 }, SET_FIRST);
  const pane = page.locator('.SplitPanes__scroll--right');
  const group = pane.getByRole('radiogroup');
  const b = group.locator('[data-option="B"]');
  const toggle = pane.getByRole('button', { name: text.optionEliminator, exact: true });
  const mark = pane.getByRole('button', { name: text.markForReview, exact: true });
  const control = (letter: string) => pane.locator(`.ChoiceControl[data-control="${letter}"]`);
  const answer = group.locator('[data-option="C"]');
  const original = await scope(page, 'q10-option-B').textContent();
  await mark.click();
  await toggle.click();
  await answer.click();
  await control('B').click();
  const checkAnswer = async () => {
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
    await expect(answer).toHaveAttribute('aria-checked', 'true');
    await expect(b).toHaveAccessibleName(`B ${original}`);
    await expect(b).toHaveAccessibleDescription(text.choiceEliminated);
    await expect(control('B')).toHaveAccessibleName(t('undoElimination', { letter: 'B' }));
  };
  // A real drag on a struck choice must neither choose it nor undo its strike.
  await drag(page, 'q10-option-B', 0, 6);
  await v.annotate.click();
  await checkAnswer();
  await v.notes.fill('On struck B');
  await v.save.click();
  await drag(page, 'q10-option-A', 0, 6);
  await v.annotate.click();
  await v.notes.fill('On A');
  await v.save.click();
  await expect(group.getByRole('button')).toHaveCount(0);
  await toggle.press('Tab');
  await expect(answer).toBeFocused();
  for (const letter of ['A', 'B', 'C', 'D']) {
    await page.keyboard.press('Tab');
    await expect(control(letter)).toBeFocused();
  }
  // The same prefix occurs in both rows. Visit A then B even though B was saved first.
  for (const [order, note, letter] of [[2, 'On A', 'A'], [1, 'On struck B', 'B']] as const) {
    await page.keyboard.press('Tab');
    const stop = pane.locator(`button[data-apcy-start="${order}"]`);
    await expect(stop).toBeFocused();
    await expect(stop).toHaveCSS('opacity', '1');
    await expect(stop).toHaveCSS('outline-width', '3px');
    await expect(stop).toHaveAccessibleName(blockLine('editHighlight', { order, quote: await painted(page, order) }));
    const box = await measure(group.locator(`[data-option="${letter}"]`));
    const button = await measure(stop);
    expect(button.y).toBeGreaterThanOrEqual(box.y);
    expect(button.y + button.height).toBeLessThanOrEqual(box.y + box.height);
    if (order === 1) await shot('split-eliminator-highlight-focus', 'viewport');
    await page.keyboard.press(order === 1 ? 'Space' : 'Enter');
    await expect(v.notes).toHaveValue(note);
    await v.notes.fill('Discard this edit');
    await v.underline.click();
    await v.cancel.click();
    await expect(stop).toBeFocused();
    await expect(marks(page, order)).not.toHaveClass(/--underline/);
    await checkAnswer();
  }
  await marks(page, 1).click();
  await expect(v.notes).toHaveValue('On struck B');
  await checkAnswer();
  await shot('split-eliminator-highlight-edit', 'viewport');
  await page.keyboard.press('Escape');
  await savedItems(page, annotationScope.choice(10, 'B')).toEqual([expect.objectContaining({ note: 'On struck B', style: defaultStyle })]);
  await control('B').press('Space');
  await expect(b).not.toHaveAccessibleDescription(text.choiceEliminated);
  await expect(answer).toHaveAttribute('aria-checked', 'true');
  await control('B').press('Enter');
  await checkAnswer();
  await b.press('Space');
  await expect(b).toHaveAttribute('aria-checked', 'true');
  await expect(b).not.toHaveAccessibleDescription(text.choiceEliminated);
  await expect(b.locator('mark')).toHaveCount(1);
});

test('clicking a different mark in the same split choice after Cancel edits the exact passage', {
  tag: ['@DEC-50', '@DEC-52', '@UI-SPLIT-09'],
}, async ({ page, appUrl }) => {
  const record = sittingRecord({ id: RECORD, index: SET_FIRST });
  const key = annotationScope.choice(10, 'B');
  const items = [[10, 0, 5], [1, 6, 11]].map(([order, start, end]) => ({
    order, style: defaultStyle, note: `Note ${order}`, anchor: { scope: key, startBlock: '0', endBlock: '0', start, end },
  }));
  record.attempt!.annotations = { [key]: { v: 1, items } };
  await seedSitting(page, record);
  await page.goto(appUrl);
  await resumeFromHome(page, RECORD);
  const v = view(page);
  for (const { order, note } of items) {
    await marks(page, order).click();
    await expect(v.notes).toHaveValue(note);
    await v.notes.fill('Discard');
    await v.cancel.click();
    await expect(page.locator(`button[data-apcy-start="${order}"]`)).toBeFocused();
  }
  await page.keyboard.press('Enter');
  await expect(v.notes).toHaveValue('Note 1');
  await v.notes.fill('Only this passage');
  await v.save.click();
  await savedItems(page, key).toEqual([{ ...items[1], note: 'Only this passage' }, items[0]]);
});

test('Directions, navigator and annotation replace one another without reviving discarded drafts', {
  tag: ['@DEC-14', '@DEC-21', '@DEC-43', '@DEC-52', '@UI-ANN-17'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl, { width: 1280, height: 800 }, SET_FIRST);
  const directions = page.getByRole('button', { name: text.directions, exact: true });
  const panel = page.locator('.DirectionsPanel__text');
  const pill = v.footer.locator('.Pill--question');
  const nav = page.locator('.Navigator');
  const dialogs = page.locator('[role="dialog"]');
  const key = annotationScope.choice(10, 'B');
  const mac = await page.evaluate(() => /^mac/i.test(navigator.platform));
  const toggleDirections = () => pressCode(page, 'KeyD', mac ? ['Meta', 'Control', 'Shift'] : ['Control', 'Alt', 'Shift']);

  await select(page, 'q10-option-B', 0, 6);
  await v.annotate.click();
  await v.notes.fill('Saved note');
  await v.save.click();
  await savedItems(page, key).toEqual([expect.objectContaining({ note: 'Saved note' })]);
  await marks(page, 1).click();
  await v.notes.fill('Discard on Directions');
  await v.underline.click();
  await expect(v.footer).toHaveAttribute('inert', '');
  // Even a previously held reference to the covered pill cannot open the navigator.
  await pill.evaluate(element => (element as HTMLButtonElement).click());
  await expect(nav).toHaveCount(0);
  await expect(v.sheet).toBeVisible();
  await directions.click();
  await expect(panel).toBeFocused();
  await expect(dialogs).toHaveCount(1);
  await expect(v.sheet).toHaveCount(0);
  await expect(marks(page, 1)).not.toHaveClass(/--underline|--editing/);
  // An event dispatched directly at a dimmed passage must not get through the document capture handler.
  await marks(page, 1).dispatchEvent('click');
  await expect(panel).toBeFocused();
  await expect(dialogs).toHaveCount(1);
  await page.keyboard.press('Escape');
  await expect(directions).toBeFocused();
  await marks(page, 1).click();
  await expect(v.notes).toHaveValue('Saved note');
  await v.cancel.click();

  await select(page, 'q10-option-D', 0, 5);
  await v.annotate.click();
  await v.notes.fill('Discard on the Directions chord');
  // A typing field protects the draft. The same chord works on a sheet control.
  await toggleDirections();
  await expect(v.notes).toBeFocused();
  await expect(v.notes).toHaveValue('Discard on the Directions chord');
  await expect(panel).toHaveCount(0);
  await v.underline.focus();
  await toggleDirections();
  await expect(panel).toBeFocused();
  await expect(dialogs).toHaveCount(1);
  await expect(marks(page, 2)).toHaveCount(0);
  await page.keyboard.press('Escape');
  await pill.click();
  await expect(nav).toBeVisible();
  await toggleDirections();
  await expect(panel).toBeFocused();
  await expect(nav).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(dialogs).toHaveCount(0);
  await pill.click();
  // DEC-43 consumes an outside pointer press. A keyboard activation still opens the named record.
  await v.annotate.click();
  await expect(pill).toBeFocused();
  await expect(v.hint).toHaveText('');
  await pill.press('Enter');
  await expect(nav).toBeVisible();
  await page.locator('button[data-apcy-start="1"]').press('Space');
  await expect(v.notes).toHaveValue('Saved note');
  await expect(dialogs).toHaveCount(1);
  await expect(nav).toHaveCount(0);
  await v.cancel.click();
  await expect(dialogs).toHaveCount(0);
  await expect(v.footer).not.toHaveAttribute('inert', '');
  expect((await storedRecord(page, RECORD))!.attempt!.annotations[annotationScope.choice(10, 'D')]).toBeUndefined();
});

test('the five-minute notice preserves a split choice note and expiry drops the unsaved edit', {
  tag: ['@DEC-14', '@DEC-24', '@DEC-52', '@UI-TIMER-20'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl, { width: 1280, height: 800 }, SET_FIRST);
  const deadline = EPOCH + PACK.section1.minutes * 60_000;
  const observe = async (time: number) => {
    await page.clock.setFixedTime(time);
    await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
  };
  const key = annotationScope.choice(10, 'C');
  await select(page, 'q10-option-C', 0, 6);
  await v.annotate.click();
  await v.notes.fill('Before expiry');
  await v.save.click();
  await savedItems(page, key).toEqual([expect.objectContaining({ note: 'Before expiry' })]);
  await marks(page, 1).click();
  await v.notes.fill('Unsaved edit');
  await observe(deadline - 300_000);
  const notice = page.locator('.Timer__notice');
  await expect(notice).toBeVisible();
  await expect(v.notes).toBeFocused();
  await notice.getByRole('button', { name: text.close }).click();
  await expect(v.notes).toBeFocused();
  await expect(v.notes).toHaveValue('Unsaved edit');
  await observe(deadline);
  await expect(page.locator('.TimeUp__frame')).toHaveAttribute('inert', '');
  await expect(v.sheet).toHaveCount(0);
  const saved = await storedRecord(page, RECORD);
  expect(saved!.phase).toEqual({ kind: 'break', ended: false });
  expect(saved!.attempt!.annotations[key]).toMatchObject({ items: [{ note: 'Before expiry' }] });
});
