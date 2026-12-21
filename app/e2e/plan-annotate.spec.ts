import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { t, text } from '../src/text/catalogue.ts';
import { expect, test } from './fixtures.ts';
import { characterMiddle, drag, selectedText } from './support/choice-gestures.ts';
import { appRoot } from './support/paths.ts';
import {
  beginPlan, choosePlan, endSection, exportFromMore, leavePlan, planCard, planEntry, promptPane, resumeButton, routePlans,
  savedPlans, startSection, type PlanEntry,
} from './support/plan-flow.ts';

/**
 * Highlights and notes in a live plan sitting (#452, ADR 0007), in the built app over HTTP in Chromium and WebKit:
 * on a stem, a choice, a table, an inline formula and across a display formula; the note sheet; a choice's answer,
 * strike and mark left alone; the keyboard's whole-block offer; the reset of a payload this build cannot read; Export
 * and import; a save the attempt has no room for; a prompt included to read; the results; a handwritten prompt in
 * written parts (#360) whose part marks a highlight leaves alone; and a narrow and a zoomed window. What Save writes is read back from what the app stored. Each state is captured.
 */
test.use({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const MATH = 'Synthetic Math Notation';
const entries: PlanEntry[] = [];
/** #360's handwritten form, served alone so Home lists only its program. */
let frq: PlanEntry;
test.beforeAll(async () => {
  for (const form of ['fx-math', 'fx-paper4']) entries.push(await planEntry(form));
  frq = await planEntry('fx-bc-frq');
});

const item = (number: number, module = 'm1') => `fx-math-${module}-q${String(number).padStart(2, '0')}`;
const key = (id: string, surface: string) => `P:${id}:${surface}`;
const surface = (page: Page, id: string, name: string) => page.locator(`[data-apcy-annotations="${key(id, name)}"]`);
const view = (page: Page) => ({
  annotate: page.getByRole('button', { name: text.annotate, exact: true }),
  sheet: page.locator('.AnnotationSheet'),
  notes: page.getByRole('textbox', { name: text.note }),
  save: page.getByRole('button', { name: text.save, exact: true }),
  remove: page.getByRole('button', { name: text.deleteHighlight, exact: true }),
  underline: page.getByRole('button', { name: text.underline, exact: true }),
  hint: page.locator('.AnnotateHint[role="status"]'),
  blocks: page.locator('.AnnotateBlocks').getByRole('menu', { name: text.annotateBlocks }),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
});

async function open(page: Page, appUrl: string) {
  await routePlans(page, entries);
  await page.goto(appUrl);
  await expect(planCard(page, MATH)).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

/** Begin the formula fixture untimed: its first prompt opens. */
async function begin(page: Page) {
  await choosePlan(page, MATH);
  await page.getByRole('radio', { name: 'Untimed', exact: true }).check();
  await page.getByRole('button', { name: 'Begin', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
}

/** Next until question `to` of the first section is open. */
async function nextTo(page: Page, to: number) {
  for (;;) {
    const at = Number((await promptPane(page).getAttribute('data-question'))!);
    if (at === to) return;
    await (at < to ? view(page).next : view(page).back).click();
    await expect(promptPane(page)).toHaveAttribute('data-question', String(at < to ? at + 1 : at - 1));
  }
}

/** The saved attempt's item, as the app stored it. */
const stored = async (page: Page, id: string) => (await savedPlans(page))[0]?.snapshot.state.items[id];
/** Poll the saved highlights of `id`. */
const saved = (page: Page, id: string) => expect.poll(async () => (await stored(page, id))?.annotations, { timeout: 3_000 });

/** Select from the first text run of `surface` holding `first` to the last holding `last`, as a drag over them would. */
async function selectText(page: Page, id: string, name: string, first: string, last = first) {
  await page.evaluate(([scope, first, last]) => {
    const root = document.querySelector(`[data-apcy-annotations="${scope}"]`)!;
    const texts = Array.from(root.querySelectorAll('[data-apcy-o]:not([data-apcy-atom])'), run => run.firstChild)
      .filter((node): node is Text => node?.nodeType === Node.TEXT_NODE);
    const from = texts.find(node => node.data.includes(first))!;
    const to = texts.filter(node => node.data.includes(last)).pop()!;
    const range = document.createRange();
    range.setStart(from, from.data.indexOf(first));
    range.setEnd(to, to.data.indexOf(last) + last.length);
    getSelection()!.removeAllRanges();
    getSelection()!.addRange(range);
  }, [key(id, name), first, last]);
}

/** Select from inside formula `from` to inside formula `to` of `surface`: the selection takes each formula whole. */
async function selectFormulas(page: Page, id: string, name: string, from: number, to = from) {
  await page.evaluate(([scope, from, to]) => {
    const atoms = document.querySelector(`[data-apcy-annotations="${scope}"]`)!.querySelectorAll('[data-apcy-atom]');
    const textOf = (element: Element, last: boolean) => {
      const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
      let found: Text | null = null;
      while (walker.nextNode()) {
        found = walker.currentNode as Text;
        if (!last) break;
      }
      return found!;
    };
    const start = textOf(atoms[Number(from)], false);
    const end = textOf(atoms[Number(to)], true);
    const range = document.createRange();
    range.setStart(start, 0);
    range.setEnd(end, Math.min(1, end.data.length));
    getSelection()!.removeAllRanges();
    getSelection()!.addRange(range);
  }, [key(id, name), String(from), String(to)]);
}

/** Annotate on the selection, an optional note, Save; the sheet closes once the session has saved it. */
async function highlight(page: Page, note = '') {
  const v = view(page);
  await v.annotate.click();
  await expect(v.sheet).toBeVisible();
  if (note) await v.notes.fill(note);
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
}

const record = (start: number, end: number, order: number, extra: Record<string, unknown> = {}) => expect.objectContaining({
  anchor: { startBlock: '0', endBlock: '0', start, end }, order, ...extra,
});
const rest = (page: Page) => page.mouse.move(2, 2);

test('highlights on a stem, an inline formula, across a display formula, on a choice and a table, kept on resume', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page);
  const v = view(page);

  // A stem word, selected by a real double click, with a note.
  const words = surface(page, item(1), 'stem').locator('[data-apcy-o]:not([data-apcy-atom])').first();
  const middle = await characterMiddle(words, 2);
  await page.mouse.dblclick(Math.round(middle.x), middle.y);
  await v.annotate.click();
  await expect(v.sheet).toBeVisible();
  await expect(v.notes).toBeFocused();
  await expect(page.locator('.AnnotationSheet__quote')).toContainText('Simplify');
  await v.notes.fill('Common denominator first');
  await shot('note-sheet', 'viewport');
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
  // A double click takes the word, and in some engines the space after it.
  await saved(page, item(1)).toEqual({ v: 1, scopes: { stem: [expect.objectContaining({
    anchor: expect.objectContaining({ startBlock: '0', endBlock: '0', start: 0 }), note: 'Common denominator first', order: 1,
  })] } });
  await expect(surface(page, item(1), 'stem').locator('[data-apcy-mark~="1"]').first()).toContainText('Simplify');
  await rest(page);
  await shot('stem-highlight', 'viewport');

  // An inline formula: the selection takes it whole, and it is painted as one mark.
  await nextTo(page, 2);
  await selectFormulas(page, item(2), 'stem', 0);
  await highlight(page);
  const before = 'Which expression equals '.length;
  await saved(page, item(2)).toEqual({ v: 1, scopes: { stem: [record(before, before + '\\(\\sqrt{50}\\)'.length, 2)] } });
  await expect.poll(() => surface(page, item(2), 'stem').locator('mark[data-apcy-atom]')
    .evaluateAll(marks => marks.map(mark => mark.getAttribute('data-apcy-atom')))).toEqual(['\\(\\sqrt{50}\\)']);
  await rest(page);
  await shot('inline-formula-highlight', 'viewport');

  // Across the display formula between two paragraphs of one stem.
  await nextTo(page, 3);
  await selectText(page, item(3), 'stem', 'matrix', 'What');
  await highlight(page, 'Read the matrix first');
  await saved(page, item(3)).toEqual({ v: 1, scopes: { stem: [expect.objectContaining({ anchor: expect.objectContaining({ startBlock: '0', endBlock: '2' }), order: 3 })] } });
  await expect(surface(page, item(3), 'stem').locator('[data-apcy-block="1"] mark[data-apcy-atom]')).toHaveCount(1);
  await rest(page);
  await shot('across-display-highlight', 'viewport');

  // A choice's words, underlined: the answer stays as it was, and the highlight's stop sits after the radio group.
  await nextTo(page, 4);
  await selectText(page, item(4), 'choice:D', 'does not exist');
  await v.annotate.click();
  await v.underline.click();
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
  await saved(page, item(4)).toEqual({ v: 1, scopes: { 'choice:D': [expect.objectContaining({ style: { colour: 'yellow', underline: true }, order: 4 })] } });
  await expect(page.getByRole('radiogroup').getByRole('radio', { checked: true })).toHaveCount(0);
  expect((await stored(page, item(4))).response).toBeNull();
  await expect(page.locator('.Choices__highlight')).toHaveCount(1);
  await expect(page.getByRole('radiogroup').locator('.Choices__highlight')).toHaveCount(0);
  await rest(page);
  await shot('choice-highlight', 'viewport');

  // Table cells, from a header formula to a body formula.
  await nextTo(page, 8);
  await selectFormulas(page, item(8), 'stem', 1, 6);
  await highlight(page, 'Values double');
  await saved(page, item(8)).toEqual({ v: 1, scopes: { stem: [expect.objectContaining({ anchor: expect.objectContaining({ startBlock: '1', endBlock: '1' }), order: 5 })] } });
  await expect(surface(page, item(8), 'stem').locator('table mark')).not.toHaveCount(0);
  await rest(page);
  await shot('table-highlight', 'viewport');

  // Reload and resume: each is painted again from the stored attempt.
  const items = (await savedPlans(page))[0].snapshot.state.items;
  await page.reload();
  await resumeButton(page, MATH, 1).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-question', '8');
  await expect(surface(page, item(8), 'stem').locator('table mark')).not.toHaveCount(0);
  await nextTo(page, 4);
  await expect(surface(page, item(4), 'choice:D').locator('mark')).toContainText('does not exist');
  await nextTo(page, 1);
  await expect(surface(page, item(1), 'stem').locator('mark').first()).toContainText('Simplify');
  expect((await savedPlans(page))[0].snapshot.state.items).toEqual(items);
});

test('a highlight, note and removal on a choice never change its answer, strike or mark', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await begin(page);
  const v = view(page);
  const id = item(5);
  await nextTo(page, 5);
  await page.locator('.QuestionPane .Choice[data-option="B"]').click();
  await page.getByRole('button', { name: 'Mark for Review' }).click();
  await expect.poll(async () => (await stored(page, id))?.marked).toBe(true);
  // A strike, written into the stored attempt: the plan sitting has no strike tool to make one with.
  await leavePlan(page);
  await page.evaluate(attempt => {
    const name = Object.keys(localStorage).find(entry => entry.startsWith('apcy:v2:attempt:'))!;
    const record = JSON.parse(localStorage.getItem(name)!);
    record.snapshot.state.items[attempt].eliminated = ['A'];
    localStorage.setItem(name, JSON.stringify(record));
  }, id);
  await resumeButton(page, MATH, 1).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-question', '5');
  const work = async () => {
    const { response, marked, eliminated } = await stored(page, id);
    return { response, marked, eliminated };
  };
  const expected = { response: 'B', marked: true, eliminated: ['A'] };
  const unchanged = async () => {
    expect(await work()).toEqual(expected);
    await expect(page.locator('.QuestionPane .Choice[data-option="B"]')).toHaveAttribute('aria-checked', 'true');
    await expect(page.locator('.QuestionPane .Choice[aria-checked="true"]')).toHaveCount(1);
    await expect(page.locator('.QuestionPane .Choice--eliminated')).toHaveCount(1);
  };
  await unchanged();

  await selectText(page, id, 'choice:D', 'series diverges');
  await highlight(page);
  await saved(page, id).toEqual({ v: 1, scopes: { 'choice:D': [expect.objectContaining({ note: '' })] } });
  await unchanged();

  // A click on the saved mark opens it, and chooses nothing.
  await surface(page, id, 'choice:D').locator('mark').first().click();
  await expect(v.sheet).toHaveAttribute('data-mode', 'edit');
  await v.notes.fill('Geometric, ratio one half');
  await v.save.click();
  await expect(v.sheet).toHaveCount(0);
  await saved(page, id).toEqual({ v: 1, scopes: { 'choice:D': [expect.objectContaining({ note: 'Geometric, ratio one half' })] } });
  await unchanged();

  // Enter on its stop opens it from the keyboard, outside the radio group; Delete removes it.
  await page.locator('.Choices__highlight').focus();
  await page.keyboard.press('Enter');
  await expect(v.sheet).toHaveAttribute('data-mode', 'edit');
  await v.remove.click();
  await expect(v.sheet).toHaveCount(0);
  await saved(page, id).toEqual({ v: 1, scopes: {} });
  await expect(surface(page, id, 'choice:D').locator('mark')).toHaveCount(0);
  await unchanged();
});

test('from the keyboard alone, Annotate with nothing selected offers the blocks in view', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page);
  const v = view(page);
  await page.getByRole('button', { name: 'Directions', exact: true }).focus();
  await page.keyboard.press('Tab');
  await expect(v.annotate).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(v.blocks).toBeVisible();
  const rows = v.blocks.getByRole('menuitem');
  await expect(rows.first()).toBeFocused();
  await expect(rows.first()).toHaveText(/^Question, block 1: Simplify/);
  await expect(rows.nth(1)).toHaveText(/^Question, block 2: /);
  await expect(rows.nth(2)).toHaveText(/^Choice A: /);
  await expect(rows).toHaveCount(6);
  await expect(v.annotate).toHaveAttribute('aria-expanded', 'true');
  await shot('keyboard-blocks', 'viewport');
  // Escape closes the offer and returns to Annotate.
  await page.keyboard.press('Escape');
  await expect(v.blocks).toHaveCount(0);
  await expect(v.annotate).toBeFocused();

  await page.keyboard.press('Enter');
  await expect(rows.first()).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(v.sheet).toHaveAttribute('data-mode', 'new');
  await expect(v.notes).toBeFocused();
  await page.keyboard.type('Whole first paragraph');
  await shot('keyboard-sheet', 'viewport');
  await page.keyboard.press('Tab');
  await expect(v.save).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(v.sheet).toHaveCount(0);
  const text0 = await surface(page, item(1), 'stem').locator('[data-apcy-block="0"]').evaluate(block =>
    Array.from(block.querySelectorAll('[data-apcy-o]'), run => run.getAttribute('data-apcy-atom') ?? run.textContent).join(''));
  await saved(page, item(1)).toEqual({ v: 1, scopes: { stem: [record(0, text0.length, 1, { note: 'Whole first paragraph' })] } });

  // Its stop is in the tab order: Enter reopens it, Escape closes the sheet.
  const stop = surface(page, item(1), 'stem').locator('[data-apcy-start="1"]');
  await expect(stop).toHaveAttribute('tabindex', '0');
  await stop.focus();
  await page.keyboard.press('Enter');
  await expect(v.sheet).toHaveAttribute('data-mode', 'edit');
  await expect(v.notes).toHaveValue('Whole first paragraph');
  await page.keyboard.press('Escape');
  await expect(v.sheet).toHaveCount(0);
  await rest(page);
  await shot('keyboard-saved', 'viewport');
});

test('a saved payload this build cannot read removes every highlight, with a notice, and keeps answers, marks and strikes', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page);
  await page.locator('.QuestionPane .Choice[data-option="A"]').click();
  await page.getByRole('button', { name: 'Mark for Review' }).click();
  await selectText(page, item(1), 'stem', 'Simplify');
  await highlight(page, 'Kept until the reset');
  await saved(page, item(1)).toEqual(expect.objectContaining({ v: 1 }));
  await leavePlan(page);
  // A later build's payload on another item, and a strike on the first.
  await page.evaluate(([first, second]) => {
    const name = Object.keys(localStorage).find(entry => entry.startsWith('apcy:v2:attempt:'))!;
    const record = JSON.parse(localStorage.getItem(name)!);
    record.snapshot.state.items[first].eliminated = ['C'];
    record.snapshot.state.items[second].annotations = { v: 2, scopes: { stem: [] } };
    localStorage.setItem(name, JSON.stringify(record));
  }, [item(1), item(2)]);
  await page.reload();
  await resumeButton(page, MATH, 1).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(page.locator('.PlanAlert[role="alert"]')).toHaveText(text.planAnnotationsReset);
  await expect(page.locator('mark')).toHaveCount(0);
  const items = (await savedPlans(page))[0].snapshot.state.items;
  expect(items[item(1)]).toEqual({ response: 'A', marked: true, eliminated: ['C'] });
  expect(Object.values(items).every(value => !('annotations' in (value as object)))).toBe(true);
  await shot('reset-notice', 'viewport');
});

test('Export and import carry highlights into a new attempt, and the first is unchanged', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await begin(page);
  await selectText(page, item(1), 'stem', 'Simplify');
  await highlight(page, 'Travels in the file');
  await saved(page, item(1)).toEqual(expect.objectContaining({ v: 1 }));
  const download = page.waitForEvent('download');
  await exportFromMore(page);
  const file = JSON.parse(readFileSync(await (await download).path(), 'utf8'));
  expect(file).toMatchObject({ format: 'apcy-attempt', version: 2 });
  expect(file.snapshot.state.items[item(1)].annotations.scopes.stem[0].note).toBe('Travels in the file');
  await leavePlan(page);
  const first = (await savedPlans(page))[0];
  // An import needs an attempt ID not in use.
  file.snapshot.id = 'imported-highlights';
  await page.locator('.Home__file').setInputFiles({ name: 'attempt.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(file)) });
  await expect(page.locator('.Notice--action')).toBeVisible();
  await resumeButton(page, MATH, 2).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(surface(page, item(1), 'stem').locator('mark').first()).toContainText('Simplify');
  const plans = await savedPlans(page);
  expect(plans.find(plan => plan.snapshot.id === first.snapshot.id)!.snapshot).toEqual(first.snapshot);
});

test('results paint a written prompt\'s highlights, its diagram labels included, to read only', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page);
  await endSection(page);
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  const id = item(1, 'm2');
  await selectText(page, id, 'stem', 'Explain why');
  await highlight(page, 'The claim');
  await selectText(page, id, 'stem', 'Define');
  await highlight(page);
  await saved(page, id).toEqual({ v: 1, scopes: { stem: [record(0, 'Explain why'.length, 1, { note: 'The claim' }), expect.objectContaining({ anchor: expect.objectContaining({ startBlock: '1' }), order: 2 })] } });
  await endSection(page);
  await expect(page.getByRole('heading', { name: text.planFinished })).toBeFocused();
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  const results = page.locator('[data-results="plan"]');
  const stem = results.locator(`[data-apcy-annotations="${key(id, 'stem')}"]`);
  await expect(stem.locator('mark')).not.toHaveCount(0);
  await expect(stem.locator('mark').first()).toContainText('Explain why');
  await expect(stem.locator('figure mark')).not.toHaveCount(0);
  await expect(results.locator('[data-apcy-start]')).toHaveCount(0);
  await expect(page.locator('.ExamFrame__tool--annotate')).toHaveCount(0);
  await stem.locator('mark').first().click();
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  await stem.scrollIntoViewIfNeeded();
  await shot('results-read-only', 'viewport');
});

test('a highlight on a handwritten prompt in parts and its part marks each keep the other, through leaving and resuming', async ({ page, appUrl, shot }) => {
  const FRQ = 'Synthetic Handwritten Free Response';
  const id = 'fx-bc-frq-frq-a-q01';
  const part = (letter: string) => page.getByRole('checkbox', { name: `I have finished part (${letter}) on paper`, exact: true });
  const marks = () => page.locator('.PaperPart').evaluateAll(parts => parts.map(entry =>
    `${(entry as HTMLElement).dataset.part}:${(entry as HTMLElement).dataset.done === undefined ? 'open' : 'done'}`));
  const response = () => expect.poll(async () => (await stored(page, id))?.response, { timeout: 3_000 });
  await routePlans(page, [frq]);
  await page.goto(appUrl);
  await expect(planCard(page, FRQ)).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await beginPlan(page, FRQ);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', id);
  // The question's stem is its `stem` surface. Each part's stem is drawn with its mark in the response, outside that
  // surface, so it has no annotation layer (ADR 0007 section 5).
  await expect(surface(page, id, 'stem')).toHaveCount(1);
  await expect(page.locator('.PaperPart')).toHaveCount(4);
  await expect(page.locator('.PaperPart [data-apcy-annotations]')).toHaveCount(0);

  await part('a').check();
  await response().toEqual(['a']);

  // A highlight with a note on the stem, its words selected by a real drag that starts away from the part's mark: the
  // part marks stay as they were.
  const start = 'Synthetic prompt 1. '.length;
  const words = 'Water flows into a tank';
  const edges = await surface(page, id, 'stem').locator('[data-apcy-o]:not([data-apcy-atom])').first().evaluate((element, [from, to]) => {
    const node = document.createTreeWalker(element, NodeFilter.SHOW_TEXT).nextNode()!;
    const range = document.createRange();
    const box = (at: number) => { range.setStart(node, at); range.setEnd(node, at + 1); return range.getBoundingClientRect(); };
    const first = box(from);
    const last = box(to - 1);
    return { from: { x: first.left + 1, y: first.top + first.height / 2 }, to: { x: last.right - 1, y: last.top + last.height / 2 } };
  }, [start, start + words.length]);
  await drag(page, edges.from, edges.to);
  expect(await selectedText(page)).toBe(words);
  await highlight(page, 'Rate, not amount');
  const annotations = { v: 1, scopes: { stem: [record(start, start + words.length, 1, { note: 'Rate, not amount' })] } };
  await saved(page, id).toEqual(annotations);
  expect((await stored(page, id)).response).toEqual(['a']);
  await expect.poll(marks).toEqual(['a:done', 'b:open', 'c:open', 'd:open']);

  // A part marked after it keeps the highlight.
  await part('c').check();
  await response().toEqual(['a', 'c']);
  expect((await stored(page, id)).annotations).toEqual(annotations);
  await expect(surface(page, id, 'stem').locator('mark').first()).toContainText(words);
  await rest(page);
  await page.locator('.QuestionPane__stem').evaluate(element => element.scrollIntoView({ block: 'start' }));
  await shot('frq-parts-highlight', 'viewport');

  // Leave and resume: both are drawn again from the stored attempt, and the item is as it was saved.
  const before = await stored(page, id);
  expect(before).toEqual({ response: ['a', 'c'], marked: false, eliminated: [], annotations });
  await leavePlan(page);
  await page.reload();
  await resumeButton(page, FRQ, 1).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', id);
  await expect.poll(marks).toEqual(['a:done', 'b:open', 'c:done', 'd:open']);
  await expect(part('a')).toBeChecked();
  await expect(part('c')).toBeChecked();
  const mark = surface(page, id, 'stem').locator('mark').first();
  await expect(mark).toContainText(words);
  expect(await stored(page, id)).toEqual(before);

  // Opening the highlight again shows its note; closing it changes neither.
  await mark.click();
  await expect(view(page).sheet).toHaveAttribute('data-mode', 'edit');
  await expect(view(page).notes).toHaveValue('Rate, not amount');
  await page.keyboard.press('Escape');
  await expect(view(page).sheet).toHaveCount(0);
  await expect.poll(marks).toEqual(['a:done', 'b:open', 'c:done', 'd:open']);
  expect(await stored(page, id)).toEqual(before);
});

test.describe('through the plan frame harness', () => {
  async function harness(page: Page, appUrl: string, query: Record<string, string>) {
    const { outputFiles: [script] } = await build({
      entryPoints: [join(appRoot, 'e2e', 'support', 'plan-frame-harness.tsx')],
      bundle: true, write: false, loader: { '.css': 'empty' },
    });
    await routePlans(page, entries);
    await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script.text }));
    const url = new URL(appUrl);
    url.searchParams.set('form', 'cyber/1/fx-paper4');
    for (const [name, value] of Object.entries(query)) url.searchParams.set(name, value);
    await page.goto(url.href);
    await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
  }
  const FIRST = 'fx-paper4-m1-q01';

  test('a save the attempt has no room for keeps the sheet open, says so, and Retry saves it', async ({ page, appUrl, shot }) => {
    await harness(page, appUrl, { budget: '' });
    await startSection(page);
    const v = view(page);
    const words = await surface(page, FIRST, 'stem').evaluate(root => root.textContent!.trim().split(/\s+/)[0]);
    await selectText(page, FIRST, 'stem', words);
    await v.annotate.click();
    await v.notes.fill('No room yet');
    await page.evaluate(() => { window.planFrame!.control.refuse = true; });
    await v.save.click();
    const refused = v.sheet.getByRole('alert');
    await expect(refused).toContainText(text.sheetRefused);
    await expect(v.sheet).toBeVisible();
    await expect(v.notes).toHaveValue('No room yet');
    await expect(surface(page, FIRST, 'stem').locator('mark.Blocks__mark--editing')).not.toHaveCount(0);
    expect(await page.evaluate(id => window.planFrame!.session.getState().items[id].annotations, FIRST)).toBeUndefined();
    await shot('refused-save', 'viewport');
    await page.evaluate(() => { window.planFrame!.control.refuse = false; });
    await refused.getByRole('button', { name: text.planRetry }).click();
    await expect(v.sheet).toHaveCount(0);
    expect(await page.evaluate(id => window.planFrame!.session.getState().items[id].annotations, FIRST))
      .toEqual({ v: 1, scopes: { stem: [expect.objectContaining({ note: 'No room yet', order: 1 })] } });
  });

  test('a prompt included to read paints its highlights with no stops, and Annotate says it cannot change them', async ({ page, appUrl, shot }) => {
    await harness(page, appUrl, { all: 'm4' });
    await page.evaluate(async id => {
      const { session } = window.planFrame!;
      await session.dispatch({ type: 'begin' });
      await session.dispatch({ type: 'annotate', id, payload: { v: 1, scopes: { stem: [
        { anchor: { startBlock: '0', endBlock: '0', start: 0, end: 4 }, style: { colour: 'blue', underline: true }, note: 'From section 1', order: 1 },
      ] } } });
      for (const step of ['m1', 'm2', 'break', 'm3']) {
        if (step === 'break') { await session.dispatch({ type: 'skipBreak' }); continue; }
        if (step !== 'm1') await session.dispatch({ type: 'begin' });
        await session.dispatch({ type: 'review' });
        await session.dispatch({ type: 'finish', confirmed: true });
      }
      await session.dispatch({ type: 'begin' });
      await session.dispatch({ type: 'review' });
      await session.dispatch({ type: 'go', id });
    }, FIRST);
    await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 1');
    const stem = surface(page, FIRST, 'stem');
    await expect(stem.locator('mark')).not.toHaveCount(0);
    await expect(stem.locator('[data-apcy-start]')).toHaveCount(0);
    await stem.locator('mark').first().click();
    await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
    await selectText(page, FIRST, 'stem', await stem.evaluate(root => root.textContent!.trim().split(/\s+/)[1]));
    await view(page).annotate.click();
    await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
    await expect(view(page).hint).toHaveText(text.annotateReadOnly);
    await shot('included-read-only', 'viewport');
  });
});

for (const [name, size] of [['narrow', { width: 320, height: 640 }], ['zoomed', { width: 640, height: 384 }]] as const) {
  test.describe(`a ${name} window (${size.width}×${size.height})`, () => {
    // 200% webview zoom is modelled, as in annotate.spec.ts, by halving a 1280×768 window.
    test.use({ viewport: size });

    test('the sheet, a saved highlight and the block offer', async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await begin(page);
      const v = view(page);
      await selectText(page, item(1), 'stem', 'Simplify');
      await v.annotate.click();
      await expect(v.sheet).toBeVisible();
      await expect(v.notes).toBeFocused();
      await v.notes.fill(t('sheetQuote', { quote: name }));
      await v.save.scrollIntoViewIfNeeded();
      await expect(v.save).toBeInViewport();
      await shot(`${name}-sheet`, 'viewport');
      await v.save.click();
      await expect(v.sheet).toHaveCount(0);
      await saved(page, item(1)).toEqual({ v: 1, scopes: { stem: [record(0, 'Simplify'.length, 1)] } });
      await surface(page, item(1), 'stem').locator('mark').first().scrollIntoViewIfNeeded();
      await shot(`${name}-saved`, 'viewport');
      await page.evaluate(() => getSelection()!.removeAllRanges());
      await v.annotate.focus();
      await page.keyboard.press('Enter');
      await expect(v.blocks).toBeVisible();
      await expect(v.blocks.getByRole('menuitem').first()).toBeFocused();
      await expect(v.blocks.getByRole('menuitem').first()).toBeInViewport();
      await shot(`${name}-blocks`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(v.blocks).toHaveCount(0);
    });
  });
}
