import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import {
  beginPlan, endSection, leavePlan, openReview, planEntry, promptPane, questionButton, resumeButton, routePlans, savedPlans, startSection,
} from './support/plan-flow';
import { appRoot } from './support/paths';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

/**
 * #373 in the browser: the synthetic routed form fx-sat-routing sat through the framed plan sitting. Each module has its
 * own clock and runs out on its own; the ten-minute break between sections can be skipped; Reading and Writing prompts
 * show their passage in the split layout with a keyboard divider and no Math tools; marks and eliminations stick;
 * earlier modules are locked; leaving and resuming changes nothing, a passage highlight and its note (ADR 0007)
 * included, and the question review paints them to read; and the results of two paths, one per route
 * branch in each section, match the hand-counted fixture (e2e/fixtures/sat-routing-results.json). Focus order, a
 * 320 px window and 200% zoom keep the active controls in reach. Refresh the compiled form with
 * `uv run apcy compile-plan exams/fixtures/fx-sat-routing -o app/e2e/fixtures/plans/fx-sat-routing`.
 */

const FORM = 'fx-sat-routing';
const TITLE = 'Synthetic Adaptive Routing';
type Tally = [number, number];
interface Expected {
  scripts: Record<string, string>;
  routes: Record<string, { branch: 'lower' | 'upper'; correct: number; scorable: number }>;
  modules: Record<string, { correct: number; incorrect: number; omitted: number; scored: number; unscored: number }>;
  domains: Record<string, Tally>;
  skills: Record<string, Tally>;
  unclassified: Tally | null;
  total: Tally;
}
const FIXTURE = JSON.parse(readFileSync(join(appRoot, 'e2e', 'fixtures', 'sat-routing-results.json'), 'utf8')) as { paths: Record<string, Expected> };

const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const heading = (page: Page, name: string) => page.getByRole('heading', { name, exact: true });
const timer = (page: Page) => page.getByRole('timer', { name: 'Time remaining' });
const passage = (page: Page) => page.getByRole('region', { name: 'Passage for this question' });
const questionArea = (page: Page) => page.getByRole('region', { name: 'Question area' });
const divider = (page: Page) => page.getByRole('separator', { name: 'Resize panes' });
const choice = (page: Page, letter: string) => page.locator(`[role="radio"][data-option="${letter}"]`);
const item = (mid: string, number: number) => `${FORM}-${mid}-q${String(number).padStart(2, '0')}`;
const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
/** One surface of an item's highlights (ADR 0007): `stem`, `passage` or `choice:<letter>`. */
const surface = (page: Page, id: string, name: string) => page.locator(`[data-apcy-annotations="P:${id}:${name}"]`);

/** Select `words` in block `block` of one surface, as a drag over them would, then Annotate and Save with `note`. */
async function highlightWords(page: Page, id: string, name: string, block: number, words: string, note: string) {
  // The prompt may still be opening (startSection returns as the module begins).
  await expect(surface(page, id, name)).toContainText(words);
  await page.evaluate(([scope, block, words]) => {
    const run = Array.from(document.querySelectorAll(`[data-apcy-annotations="${scope}"] [data-apcy-block="${block}"] [data-apcy-o]`),
      element => element.firstChild).find((node): node is Text => node instanceof Text && node.data.includes(words))!;
    const range = document.createRange();
    range.setStart(run, run.data.indexOf(words));
    range.setEnd(run, run.data.indexOf(words) + words.length);
    getSelection()!.removeAllRanges();
    getSelection()!.addRange(range);
  }, [`P:${id}:${name}`, String(block), words]);
  const sheet = page.locator('.AnnotationSheet');
  await button(page, 'Annotate').click();
  await expect(sheet).toBeVisible();
  await expect(page.locator('.AnnotationSheet__quote')).toContainText(words);
  await page.getByRole('textbox', { name: 'Note' }).fill(note);
  await button(page, 'Save').click();
  await expect(sheet).toHaveCount(0);
  await expect.poll(async () => (await surface(page, id, name).locator('mark').allTextContents()).join('')).toContain(words);
}

async function open(page: Page, appUrl: string) {
  await routePlans(page, [await planEntry(FORM)]);
  await page.goto(appUrl);
}

/** The attempt saved on this page (the only one, unless `id` names another). */
async function attempt(page: Page, id?: string): Promise<PlanSnapshot> {
  const rows = await savedPlans(page) as { snapshot: PlanSnapshot }[];
  return (id ? rows.find(row => row.snapshot.id === id) : rows[0])!.snapshot;
}

/** Move with Next to prompt `number` of the open module. */
async function nextTo(page: Page, number: number) {
  await button(page, 'Next').press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName(`Question ${number}`);
}

/**
 * Sit the open module from its script: one token per question, a letter chosen, '.' left blank, anything else typed
 * into the answer box. Waits until the attempt holds every response, then ends the module from its review page.
 */
async function sitScript(page: Page, mid: string, script: string) {
  await startSection(page);
  const tokens = script.split(' ');
  for (const [index, token] of tokens.entries()) {
    await expect(promptPane(page)).toHaveAccessibleName(`Question ${index + 1}`);
    if (token !== '.') {
      if (/^[A-D]$/.test(token)) await choice(page, token).check();
      else await page.getByRole('textbox').fill(token);
    }
    if (index < tokens.length - 1) await button(page, 'Next').press('Enter');
  }
  const answered = tokens.flatMap((token, index) => token === '.' ? [] : [[item(mid, index + 1), token] as const]);
  await expect.poll(async () => {
    const { items } = (await attempt(page)).state;
    return answered.every(([id, token]) => items[id]?.response === token);
  }).toBe(true);
  await endSection(page);
}

/** The keyboard order of the frame from `first`, as each stop's accessible name, role or text. */
async function tabOrder(page: Page, first: Locator, steps: number) {
  await first.focus();
  const order: string[] = [];
  for (let step = 0; step < steps; step++) {
    order.push(await page.evaluate(() => {
      const element = document.activeElement as HTMLElement;
      return element.getAttribute('aria-label') ?? element.getAttribute('role') ?? element.textContent!.trim();
    }));
    await page.keyboard.press('Tab');
  }
  return order;
}

test.describe('timed modules', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test('each module runs its own clock to expiry, and the break between sections can be skipped', async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    const clockStart = new Date('2024-01-01T00:00:00.000Z');
    await page.clock.install({ time: clockStart });
    await page.clock.pauseAt(clockStart);
    await open(page, appUrl);
    await beginPlan(page, TITLE, 'Standard');
    const parts = [
      { minutes: 32, maths: false, directions: 'Reading and Writing has two modules. Each module has 27 questions and 32 minutes of its own.' },
      { minutes: 32, maths: false, directions: 'Reading and Writing has two modules. Each module has 27 questions and 32 minutes of its own.' },
      { minutes: 35, maths: true, directions: 'Math has two modules. Each module has 22 questions and 35 minutes of its own.' },
      { minutes: 35, maths: true, directions: 'Math has two modules. Each module has 22 questions and 35 minutes of its own.' },
    ];
    for (const [index, { minutes, maths, directions }] of parts.entries()) {
      await expect(heading(page, `Section ${index + 1}`)).toBeFocused();
      await expect(page.getByText(directions)).toBeVisible();
      await startSection(page);
      // Each module's clock starts full when it opens, whatever the module before it used.
      await expect(timer(page)).toContainText(`${minutes}:00`);
      await expect(button(page, 'Calculator')).toHaveCount(maths ? 1 : 0);
      await expect(button(page, 'Reference')).toHaveCount(maths ? 1 : 0);
      if (index === 0) await shot('timed-reading-start', 'viewport');
      await page.clock.fastForward((minutes * 60 - 1) * 1000);
      await expect(timer(page)).toContainText('0:01');
      await expect(promptPane(page)).toBeVisible();
      await page.clock.fastForward(1000);
      if (index === 1) {
        // The skippable ten-minute break between the sections.
        await expect(heading(page, 'Section 2 is over. Take a short break.')).toBeFocused();
        await expect(page.getByRole('timer')).toContainText('10:00');
        await shot('break', 'viewport');
        await page.clock.fastForward(4 * 60_000);
        await expect(page.getByRole('timer')).toContainText('6:00');
        await button(page, 'Skip Break').press('Enter');
      }
    }
    await expect(heading(page, 'Practice exam complete')).toBeFocused();
    const { state } = await attempt(page);
    expect(state.locked).toEqual(['r1', 'r2-lower', 'm1', 'm2-lower']);
    // Every module ran out of time: its whole allowance, recorded once it locked.
    expect(state.times).toEqual({
      r1: { used: 32 * 60_000, endedBy: 'timeUp' }, 'r2-lower': { used: 32 * 60_000, endedBy: 'timeUp' },
      m1: { used: 35 * 60_000, endedBy: 'timeUp' }, 'm2-lower': { used: 35 * 60_000, endedBy: 'timeUp' },
    });
    for (const [index, minutes] of [32, 32, 35, 35].entries())
      await expect(figure(page, `time-${index + 1}`)).toHaveText(`${minutes}:00 of ${minutes}:00time ran out`);
    await figure(page, 'time-4').scrollIntoViewIfNeeded();
    await shot('timed-results', 'viewport');
  });

  test('a module ended early records the time it used, and the next module starts its own full clock', async ({ page, appUrl }) => {
    await page.clock.install();
    await open(page, appUrl);
    await page.getByRole('button', { name: `Choose ${TITLE}` }).press('Enter');
    await page.getByRole('radio', { name: 'Standard', exact: true }).check();
    await page.getByRole('switch', { name: 'Allow ending a section early' }).check();
    await button(page, 'Begin').press('Enter');
    await startSection(page);
    // The module's clock is running before time moves on: Start returns before the module has begun.
    await expect(timer(page)).toContainText('32:00');
    await page.clock.fastForward(10 * 60_000);
    await expect(timer(page)).toContainText('22:00');
    await endSection(page);
    await expect(heading(page, 'Section 2')).toBeFocused();
    await startSection(page);
    await expect(timer(page)).toContainText('32:00');
    // Ten minutes, plus the moments the early-end confirmation took on the page's own running clock.
    const { times } = (await attempt(page)).state;
    expect(Object.keys(times!)).toEqual(['r1']);
    expect(times!.r1.endedBy).toBe('student');
    expect(times!.r1.used).toBeGreaterThanOrEqual(10 * 60_000);
    expect(times!.r1.used).toBeLessThan(10 * 60_000 + 30_000);
  });
});

test.describe('the Reading and Writing sitting', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test('shows each passage beside its question, with a keyboard divider, marks, elimination and no Math tools', async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    await beginPlan(page, TITLE);
    await expect(page.getByText('Most questions show a short text on the left and the question on the right.', { exact: false })).toBeVisible();
    await startSection(page);
    await expect(passage(page)).toContainText('Synthetic passage r1, item 1.');
    await expect(questionArea(page).locator('.QuestionPane')).toHaveAccessibleName('Question 1');
    await expect(page.locator('.ExamFrame__content--panes')).toHaveCount(1);
    await expect(button(page, 'Calculator')).toHaveCount(0);
    await expect(button(page, 'Reference')).toHaveCount(0);
    await shot('split-passage', 'viewport');

    // DEC-39: five points a press, Home and End at 30% and 70%, Enter back to equal halves.
    const rule = divider(page);
    await expect(rule).toHaveAttribute('aria-valuenow', '50');
    await rule.focus();
    for (const [key, value] of [['ArrowLeft', '45'], ['End', '70'], ['Home', '30'], ['Enter', '50'], ['ArrowRight', '55'], ['ArrowRight', '60']] as const) {
      await page.keyboard.press(key);
      await expect(rule).toHaveAttribute('aria-valuenow', value);
    }
    // The divider keeps its place from prompt to prompt in the module; each prompt opens its own passage.
    await nextTo(page, 2);
    await expect(divider(page)).toHaveAttribute('aria-valuenow', '60');
    await expect(passage(page)).toContainText('Synthetic passage r1, item 2.');

    // A paired passage: two labelled texts in one passage.
    for (const number of [3, 4, 5, 6]) await nextTo(page, number);
    await expect(passage(page).getByText('Text 1', { exact: true })).toBeVisible();
    await expect(passage(page).getByText('Text 2', { exact: true })).toBeVisible();

    // Mark for Review and the Option Eliminator: a struck choice is saved with the attempt.
    await button(page, 'Mark for Review').press('Enter');
    await expect(button(page, 'Mark for Review')).toHaveAttribute('aria-pressed', 'true');
    const eliminator = button(page, 'Option Eliminator');
    await eliminator.press('Enter');
    await expect(eliminator).toHaveAttribute('aria-pressed', 'true');
    await button(page, 'Eliminate choice B').press('Enter');
    await expect(button(page, 'Undo: restore choice B')).toBeVisible();
    await choice(page, 'C').check();
    await expect.poll(async () => (await attempt(page)).state.items[item('r1', 6)]).toEqual({ response: 'C', marked: true, eliminated: ['B'] });
    await shot('paired-passage-marked-eliminated', 'viewport');

    // The navigator lists this module's 27 questions and shows the mark.
    await questionButton(page).press('Enter');
    const navigator = page.getByRole('dialog', { name: 'Section 1 Questions' });
    await expect(navigator.getByRole('button', { name: /^Question \d+/ })).toHaveCount(27);
    await expect(navigator.getByRole('button', { name: /^Question 6, .*marked for review/ })).toBeVisible();
    await page.keyboard.press('Escape');

    // Ending the module locks it: the next module lists only its own questions, has no way back, and opens at equal halves.
    await endSection(page);
    await expect(heading(page, 'Section 2')).toBeFocused();
    await startSection(page);
    await expect(passage(page)).toContainText('Synthetic passage r2-lower, item 1.');
    await expect(divider(page)).toHaveAttribute('aria-valuenow', '50');
    await expect(button(page, 'Back')).toHaveCount(0);
    await openReview(page);
    await expect(page.locator('.ReviewCard').getByRole('button', { name: /^Question \d+, / })).toHaveCount(27);
    expect((await attempt(page)).state.locked).toEqual(['r1']);
    await page.locator('.ReviewCard').getByRole('button', { name: /^Question 1, / }).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 1');
    // The eliminator's mode is the sitting's: it stays on in the next module.
    await expect(button(page, 'Option Eliminator')).toHaveAttribute('aria-pressed', 'true');

    // Math: no passage, so the single column, and the calculator and reference are offered.
    await endSection(page);
    await button(page, 'Skip Break').press('Enter');
    await expect(heading(page, 'Section 3')).toBeFocused();
    await expect(page.getByText('The calculator and the reference sheet are available from the toolbar in this section.')).toBeVisible();
    await startSection(page);
    await expect(page.locator('.SplitPanes')).toHaveCount(0);
    await expect(page.locator('.ExamFrame__content--panes')).toHaveCount(0);
    await expect(page.getByRole('textbox')).toBeVisible();
    await expect(button(page, 'Calculator')).toBeVisible();
    await expect(button(page, 'Reference')).toBeVisible();
    await shot('math-single-column', 'viewport');
  });

  test('focus order: header, passage, divider, question area, the prompt\'s controls, then the footer', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await beginPlan(page, TITLE);
    await startSection(page);
    await expect(passage(page)).toBeVisible();
    expect(await tabOrder(page, button(page, 'Directions'), 11)).toEqual([
      'Directions', 'Annotate', 'More', 'Passage for this question', 'Resize panes', 'Question area', 'Mark for Review',
      'Option Eliminator', 'radio', 'Question 1 of 27', 'Next',
    ]);
    // The Math single column: the header's tools, then the content band and the prompt.
    await endSection(page);
    await startSection(page);
    await endSection(page);
    await button(page, 'Skip Break').press('Enter');
    await startSection(page);
    await nextTo(page, 2);
    expect(await tabOrder(page, button(page, 'Directions'), 12)).toEqual([
      'Directions', 'Calculator', 'Reference', 'Annotate', 'More', 'Exam content', 'Mark for Review', 'Option Eliminator', 'radio',
      'Question 2 of 22', 'Back', 'Next',
    ]);
  });

  test('leaving and resuming keeps the attempt as it was, and a second attempt changes nothing in the first', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await beginPlan(page, TITLE);
    await startSection(page);
    await choice(page, 'A').check();
    await nextTo(page, 2);
    await button(page, 'Mark for Review').press('Enter');
    await button(page, 'Option Eliminator').press('Enter');
    await button(page, 'Eliminate choice D').press('Enter');
    await expect.poll(async () => (await attempt(page)).state.items[item('r1', 2)]).toEqual({ response: null, marked: true, eliminated: ['D'] });
    const before = await attempt(page);
    await leavePlan(page);
    await page.reload();
    await resumeButton(page, TITLE, 1).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 2');
    await expect(passage(page)).toContainText('Synthetic passage r1, item 2.');
    await expect(button(page, 'Mark for Review')).toHaveAttribute('aria-pressed', 'true');
    const after = await attempt(page);
    expect(after.state).toEqual({ ...before.state, now: after.state.now });

    // A second attempt of the same form, answered differently, leaves the first exactly as saved.
    await leavePlan(page);
    const first = await attempt(page);
    await beginPlan(page, TITLE);
    await startSection(page);
    await choice(page, 'B').check();
    await expect.poll(async () => (await savedPlans(page)).length).toBe(2);
    const second = (await savedPlans(page) as { snapshot: PlanSnapshot }[]).find(row => row.snapshot.id !== first.id)!.snapshot;
    await expect.poll(async () => (await attempt(page, second.id)).state.items[item('r1', 1)]?.response).toBe('B');
    await leavePlan(page);
    expect(await attempt(page, first.id)).toEqual(first);
    await resumeButton(page, TITLE, 1).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 2');
    expect((await attempt(page, first.id)).state.items).toEqual(first.state.items);
    expect((await attempt(page, second.id)).state.items[item('r1', 1)]?.response).toBe('B');
  });

  test('a passage highlight with a note and a struck choice come back unchanged after leaving, reloading and resuming (ADR 0007)', async ({ page, appUrl, shot }) => {
    const id = item('r1', 1);
    const marks = surface(page, id, 'passage').locator('mark');
    const sheet = page.locator('.AnnotationSheet');
    const notes = page.getByRole('textbox', { name: 'Note' });
    await open(page, appUrl);
    await beginPlan(page, TITLE);
    await startSection(page);
    await expect(passage(page)).toContainText('A city orchard project');

    // Words of the passage's second paragraph, highlighted with a note.
    await highlightWords(page, id, 'passage', 1, 'city orchard project', 'Where the trees did best');
    const painted = (await marks.allTextContents()).join('');
    expect(painted).toBe('city orchard project');
    await expect.poll(async () => (await attempt(page)).state.items[id]?.annotations).toEqual({ v: 1, scopes: { passage: [expect.objectContaining({
      anchor: expect.objectContaining({ startBlock: '1', endBlock: '1' }), note: 'Where the trees did best', order: 1,
    })] } });

    // Strike a choice; the highlight leaves the answer, the strike and the mark alone.
    await button(page, 'Option Eliminator').press('Enter');
    await button(page, 'Eliminate choice C').press('Enter');
    await expect(choice(page, 'C')).toHaveClass(/Choice--eliminated/);
    await expect.poll(async () => (await attempt(page)).state.items[id]).toMatchObject({ response: null, marked: false, eliminated: ['C'] });
    await page.mouse.move(2, 2);
    await shot('passage-highlight-eliminated', 'viewport');
    const before = (await attempt(page)).state.items;

    await leavePlan(page);
    await page.reload();
    await resumeButton(page, TITLE, 1).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 1');
    await expect(marks.first()).toContainText('city');
    expect((await marks.allTextContents()).join('')).toBe(painted);
    await expect(choice(page, 'C')).toHaveClass(/Choice--eliminated/);
    await expect(choice(page, 'C')).toHaveAttribute('aria-checked', 'false');
    expect((await attempt(page)).state.items).toEqual(before);
    // The note is the one saved: the mark reopens it, and Escape leaves it as it was.
    await marks.first().click();
    await expect(sheet).toHaveAttribute('data-mode', 'edit');
    await expect(notes).toHaveValue('Where the trees did best');
    await page.keyboard.press('Escape');
    await expect(sheet).toHaveCount(0);
    expect((await attempt(page)).state.items).toEqual(before);
    await page.mouse.move(2, 2);
    await shot('passage-highlight-resumed', 'viewport');
  });
});

/** The results of a path, against the hand-counted fixture: the cards, routes, domains, skills and Unclassified row. */
async function checkResults(page: Page, expected: Expected) {
  const path = Object.keys(expected.scripts);
  for (const [index, mid] of path.entries()) {
    const counts = expected.modules[mid];
    const id = `section-${index + 1}`;
    await expect(figure(page, `${id}-correct`)).toHaveText(`${counts.correct}/${counts.scored} correct`);
    await expect(figure(page, `${id}-blank`)).toHaveText(`${counts.omitted} unanswered`);
    await expect(figure(page, `${id}-unscored`)).toHaveText(`${counts.unscored} unscored pretest questions`);
  }
  for (const [source, route] of Object.entries(expected.routes)) {
    const at = path.indexOf(source) + 1;
    await expect(figure(page, `section-${at}-route`)).toContainText(`${route.correct}/${route.scorable} correct`);
    await expect(figure(page, `section-${at}-route`)).toContainText(`Section ${at + 1} was the ${route.branch} module`);
  }
  for (const [domain, [correct, total]] of Object.entries(expected.domains))
    await expect(figure(page, `domain-${domain}`)).toHaveText(`${correct}/${total}`);
  if (expected.unclassified) await expect(figure(page, 'domains-unclassified')).toHaveText(`${expected.unclassified[0]}/${expected.unclassified[1]}`);
  else await expect(figure(page, 'domains-unclassified')).toHaveCount(0);
  await expect(figure(page, 'domains-total')).toHaveText(`${expected.total[0]}/${expected.total[1]}`);
  await expect(figure(page, 'sections-total')).toHaveText(`${expected.total[0]}/${expected.total[1]}`);
  // Skills open under their domain.
  const domains = page.locator('[data-table="domains"]');
  await domains.getByRole('button', { name: 'Skills in Craft and Structure' }).press('Enter');
  for (const skill of ['RW-C-01', 'RW-C-02', 'RW-C-03']) {
    const [correct, total] = expected.skills[skill];
    await expect(figure(page, `skill-${skill}`)).toHaveText(`${correct}/${total}`);
  }
  await expect(page.getByText('A scaled score cannot be worked out from them', { exact: false })).toBeVisible();
}

for (const name of ['upper-lower', 'lower-upper']) {
  test(`the results of the ${name} path match the hand-counted fixture, with a question review`, async ({ page, appUrl, shot }) => {
    test.setTimeout(180_000);
    const expected = FIXTURE.paths[name];
    const path = Object.keys(expected.scripts);
    await open(page, appUrl);
    await beginPlan(page, TITLE);
    await sitScript(page, 'r1', expected.scripts.r1);
    await sitScript(page, path[1], expected.scripts[path[1]]);
    await button(page, 'Skip Break').press('Enter');
    await sitScript(page, 'm1', expected.scripts.m1);
    await sitScript(page, path[3], expected.scripts[path[3]]);
    await expect(heading(page, 'Practice exam complete')).toBeFocused();
    const { state } = await attempt(page);
    expect(state.visited).toEqual(path);
    expect(Object.fromEntries(Object.entries(state.routes).map(([source, decision]) => [source, { branch: decision.branch, ...decision.counts }])))
      .toEqual(expected.routes);

    await checkResults(page, expected);
    await shot(`results-${name}`);

    // The question review: every question of the modules sat, with its outcome, domain and skill, answer, key and worked explanation.
    await page.getByRole('tab', { name: 'Question review' }).press('Enter');
    const review = page.locator('.PlanReview');
    await expect(review.getByRole('tab')).toHaveText(['Section 1', 'Section 2', 'Section 3', 'Section 4']);
    const first = review.locator(`[data-review="${item('r1', 1)}"]`);
    const token = expected.scripts.r1.split(' ')[0];
    await expect(first.locator('[data-figure="review-outcome"]')).toHaveText(token === 'A' ? 'Correct' : token === '.' ? 'Omitted' : 'Incorrect');
    await expect(first.locator('[data-figure="review-category"]')).toHaveText('Craft and Structure: Words in Context');
    await expect(first.locator('[data-figure="review-key"]')).toHaveText('A');
    await expect(review.locator(`[data-review="${item('r1', 26)}"] [data-figure="review-outcome"]`)).toHaveText('Unscored pretest question');
    await first.getByRole('button', { name: 'Show question 1 and its explanation' }).press('Enter');
    const detail = first.getByRole('region', { name: 'Question 1 and its explanation' });
    await expect(detail).toContainText('Synthetic passage r1, item 1.');
    await expect(detail).toContainText('Choice A is correct for item 1 of r1');
    await shot(`review-${name}`);
    // The module the route did not choose is not listed anywhere.
    const unseen = name === 'upper-lower' ? ['r2-lower', 'm2-upper'] : ['r2-upper', 'm2-lower'];
    for (const tab of ['Section 2', 'Section 4']) {
      await review.getByRole('tab', { name: tab }).press('Enter');
      for (const mid of unseen) await expect(review.locator(`[data-review^="${FORM}-${mid}-"]`)).toHaveCount(0);
    }
    await review.getByRole('tab', { name: 'Section 4' }).press('Enter');
    const last = review.locator(`[data-review="${item(path[3], 20)}"] [data-figure="review-category"]`);
    await expect(last).toHaveText(name === 'upper-lower' ? 'Geometry and Trigonometry: no skill given' : 'Unclassified: no domain given');
  });
}

test('the question review shows a numeric entry exactly as typed, and why the grader refused it', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  for (let module = 0; module < 2; module++) {
    await startSection(page);
    await endSection(page);
  }
  await button(page, 'Skip Break').press('Enter');
  await startSection(page);
  // A leading space: the shared grader refuses the entry, so 0.5 with a space before it is not correct (#372).
  await page.getByRole('textbox').fill(' 0.5');
  await expect.poll(async () => (await attempt(page)).state.items[item('m1', 1)]?.response).toBe(' 0.5');
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await expect(heading(page, 'Practice exam complete')).toBeFocused();
  await page.getByRole('tab', { name: 'Question review' }).press('Enter');
  const review = page.locator('.PlanReview');
  await review.getByRole('tab', { name: 'Section 3' }).press('Enter');
  const first = review.locator(`[data-review="${item('m1', 1)}"]`);
  await expect(first.locator('[data-figure="review-outcome"]')).toHaveText('Incorrect');
  // The space is drawn, and read as "space", before the digits; the reason is the response field's own.
  const space = first.locator('[data-figure="review-response"] .PlanReview__space');
  await expect(space).toHaveCount(1);
  await expect(space).toBeVisible();
  expect((await space.boundingBox())!.width).toBeGreaterThan(4);
  await expect(first.locator('.PlanReview__entry')).toHaveText('space0.5');
  await expect(first.locator('[data-figure="review-problem"]')).toHaveText('Not a valid entry, so it cannot be correct. Take out the spaces.');
  // The key lists 0.5, .5 and 1/2: one value, named once.
  await expect(first.locator('[data-figure="review-key"]')).toHaveText('0.5, or any equal value');
  await shot('review-invalid-entry', first);
});

test('the question review paints the passage and stem highlights to read, with nothing to reopen (ADR 0007)', async ({ page, appUrl, shot }) => {
  const id = item('r1', 1);
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await highlightWords(page, id, 'passage', 1, 'city orchard project', 'Where the trees did best');
  await highlightWords(page, id, 'stem', 0, 'prompt', 'The question itself');
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await button(page, 'Skip Break').press('Enter');
  for (let module = 0; module < 2; module++) {
    await startSection(page);
    await endSection(page);
  }
  await expect(heading(page, 'Practice exam complete')).toBeFocused();
  await page.getByRole('tab', { name: 'Question review' }).press('Enter');
  const first = page.locator(`.PlanReview [data-review="${id}"]`);
  await first.getByRole('button', { name: 'Show question 1 and its explanation' }).press('Enter');
  const detail = first.getByRole('region', { name: 'Question 1 and its explanation' });
  for (const [name, words] of [['passage', 'city orchard project'], ['stem', 'prompt']]) {
    const painted = detail.locator(`[data-apcy-annotations="P:${id}:${name}"]`);
    await expect.poll(async () => (await painted.locator('mark').allTextContents()).join('')).toBe(words);
    // To read only: no keyboard stop, and a click on a mark opens no note.
    await expect(painted.locator('[tabindex="0"]')).toHaveCount(0);
    await painted.locator('mark').first().click();
    await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  }
  // The rest of the review is as it was: the outcome and the category beside the highlights.
  await expect(first.locator('[data-figure="review-outcome"]')).toHaveText('Omitted');
  await expect(first.locator('[data-figure="review-category"]')).toHaveText('Craft and Structure: Words in Context');
  await page.mouse.move(2, 2);
  await shot('review-highlights', first);
});

// Below the 960 × 540 floor the frame scrolls as a whole (ADR 0001 section 13), so each control must come into view
// when it takes focus. The last case is 200% webview zoom of a 1280 × 768 window, as ADR 0002 models it: half the CSS
// pixels at twice the device scale.
for (const { width, height, scale, label, name } of [
  { width: 320, height: 420, scale: 1, label: 'a 320 px window at 100% zoom', name: '100' },
  { width: 320, height: 420, scale: 2, label: 'a 320 px window at 200% zoom', name: '200' },
  { width: 640, height: 384, scale: 2, label: 'a 1280 × 768 window at 200% zoom', name: 'zoom-200' },
]) {
  test.describe(label, () => {
    test.use({ viewport: { width, height }, deviceScaleFactor: scale });

    test('keeps the passage, divider and prompt controls in reach by keyboard', async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      await startSection(page);
      await expect(passage(page)).toContainText('Synthetic passage r1, item 1.');
      // The passage pane scrolls on its own by keyboard.
      const pane = passage(page);
      await pane.focus();
      await expect(pane).toBeFocused();
      await page.keyboard.press('End');
      await expect.poll(() => pane.evaluate(element => element.scrollTop)).toBeGreaterThan(0);
      await page.keyboard.press('Tab');
      await expect(divider(page)).toBeFocused();
      await expect(divider(page)).toBeInViewport();
      await page.keyboard.press('ArrowRight');
      await expect(divider(page)).toHaveAttribute('aria-valuenow', '55');
      for (const name of ['Mark for Review', 'Option Eliminator']) {
        await button(page, name).focus();
        await expect(button(page, name)).toBeInViewport();
      }
      await choice(page, 'A').focus();
      await page.keyboard.press('Space');
      await expect(choice(page, 'A')).toBeChecked();
      await button(page, 'Next').focus();
      await expect(button(page, 'Next')).toBeInViewport();
      expect(await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth, devicePixelRatio])).toEqual([width, width, scale]);
      await shot(`narrow-split-${name}`, 'viewport');
      await page.keyboard.press('Enter');
      await expect(promptPane(page)).toHaveAccessibleName('Question 2');
    });

    test('keeps the results and the question review in reach by keyboard', async ({ page, appUrl, shot }) => {
      test.setTimeout(120_000);
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      for (let module = 0; module < 4; module++) {
        await startSection(page);
        await endSection(page);
        if (module === 1) await button(page, 'Skip Break').press('Enter');
      }
      await expect(heading(page, 'Practice exam complete')).toBeFocused();
      await expect(figure(page, 'section-1-correct')).toHaveText('0/25 correct');
      await expect(figure(page, 'section-1-route')).toContainText('Section 2 was the lower module');
      const tab = page.getByRole('tab', { name: 'Question review' });
      await tab.focus();
      await expect(tab).toBeInViewport();
      await page.keyboard.press('Enter');
      const show = page.getByRole('button', { name: 'Show question 1 and its explanation' });
      await show.focus();
      await expect(show).toBeInViewport();
      await page.keyboard.press('Enter');
      await expect(page.getByRole('region', { name: 'Question 1 and its explanation' })).toContainText('Synthetic passage r1, item 1.');
      expect(await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth, devicePixelRatio])).toEqual([width, width, scale]);
      await shot(`narrow-review-${name}`, 'viewport');
    });
  });
}
