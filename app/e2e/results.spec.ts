import { readFileSync } from 'node:fs';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectInside, expectNoHorizontalOverflow, expectStyle, measure } from './harness.ts';
import {
  EPOCH, answersPackage, attemptRow, finishedRecord, questionPackage, recordKey, resumeFromHome, seedRecords, sittingRecord, storedRecord
} from './support/sitting.ts';
import { createEngine, displayComposite, type Command, type OptionId, type Results, type Snapshot } from '../src/engine/index.ts';
import { filterItems, formatDuration, NO_FILTERS, reviewItems, type ReviewFilters } from '../src/screens/results/model.ts';
import { serializeAttempt } from '../src/storage/files.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * Results, question review and Section II self-scoring (#95, docs/decisions/practice-and-results.md) in the built app
 * over HTTP in both browsers. Every attempt is scripted on fx-full by the real engine (support/sitting.ts) and opened
 * from Home's Results button, the one way in (B3.1); every figure is compared with the engine's own scoring of the
 * same record. The decisions record carries no requirement ids, so checks of the shared rules it relies on (type
 * faces, focus ring, local save status, the save on the way home) are tagged with their DEC and UI ids.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FULL = questionPackage('fx-full');
const ANSWERS = answersPackage('fx-full');
const ID = 'e2e-results';
/** Each six fx-full questions key B C A B C A; this answers B, C, blank, B, D, A: 40 right, 10 wrong, 10 blank. */
const SCRIPT = 'BC-BDA'.repeat(10);
const MINUTES: [number, number] = [34, 21];
const doc = (...runs: [string, ('bold' | 'italic' | 'underline')[]][]) => ({ v: 1 as const, paragraphs: [{ indent: 0, runs: runs.map(([value, marks]) => ({ text: value, marks })) }] });

/** The scripted sitting: answers by SCRIPT, three marks (a blank, a correct and a wrong answer), strikes, a note and two responses. */
function scripted(decisions: (0 | 1)[] = [], id = ID): Snapshot {
  const answers: Command[] = [...SCRIPT].flatMap((option, index) => option === '-' ? [] : [{ type: 'selectOption', question: index + 1, option: option as OptionId } as Command]);
  return finishedRecord({
    id, decisions, minutes: MINUTES,
    section1: [
      ...answers,
      ...[3, 4, 5].map(question => ({ type: 'setMarked', question, marked: true }) as Command),
      { type: 'setEliminated', question: 5, option: 'A', eliminated: true },
      { type: 'setEliminated', question: 10, option: 'D', eliminated: true },
      { type: 'setAnnotations', scope: 'I:q:5:stem', payload: { v: 1, items: [{ order: 1, note: 'Check the row count first.',
        anchor: { scope: 'I:q:5:stem', start: 0, end: 11, startBlock: '0', endBlock: '0' }, style: { colour: 'blue', underline: false } }] } },
    ],
    section2: [
      { type: 'setResponse', part: 'A', doc: doc(['The rows show ', []], ['repeated failures', ['bold']], [' from one address.', []]) },
      { type: 'setResponse', part: 'C', doc: doc(['Block the address at the edge.', ['italic']]) },
    ],
  });
}

/** What the engine itself scores for a record, with the validated answers: the figures every displayed number must equal. */
function engineResults(record: Snapshot): Results {
  const engine = createEngine({ clock: { now: () => record.attempt!.lastObservedNow }, newId: () => 'x', getQuestions: exam => exam === FULL.exam ? FULL : undefined });
  expect(engine.restore(JSON.parse(JSON.stringify(record)))).toEqual({ ok: true });
  expect(engine.dispatch({ type: 'openResults', answers: ANSWERS })).toEqual({ ok: true });
  return engine.getState().attempt!.results!;
}

const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
const tab = (page: Page, name: string) => page.getByRole('tab', { name, exact: true });
const criterion = (page: Page, id: string) => page.locator(`[data-criterion="${id}"]`);
const choice = (page: Page, id: string, label: string) => criterion(page, id).getByRole('radio', { name: label, exact: true });
const judge = (page: Page, id: string, label: string) => choice(page, id, label).click();

async function expectSegmentFocus(input: Locator) {
  await expect(input).toBeFocused();
  await expect(input).toBeChecked();
  const segment = input.locator('..');
  await expectStyle(segment, 'outline-color', 'UI-FOCUS-01');
  await checkRequirement('DEC-10', () => expect(segment).toHaveCSS('outline-width', '3px'));
}

/** Home's Results button for the attempt, then the Results heading (B3.1: the one route in). */
async function openResults(page: Page, appUrl: string, id = ID) {
  await page.goto(appUrl);
  await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
  await attemptRow(page, id).getByRole('button', { name: new RegExp(`^${text.results}, .*attempt ID ${id}$`) }).click();
  await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeFocused();
  await page.evaluate(() => document.fonts.ready);
}

async function seedAndOpen(page: Page, appUrl: string, record = scripted()) {
  await seedRecords(page, { [record.attempt!.id]: record });
  await openResults(page, appUrl, record.attempt!.id);
}

async function scoringTab(page: Page, part = 'A') {
  await tab(page, text.resultsTabScoring).click();
  await page.getByRole('tab', { name: new RegExp(`^Part ${part},`) }).click();
}

async function reviewQuestion(page: Page, number: number) {
  await tab(page, text.resultsTabReview).click();
  await page.locator('.ReviewList__item', { hasText: new RegExp(`^${number}$`) }).click();
  await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', String(number));
}

test.describe('the summary', () => {
  test('the numeric header, values and totals align on the right in both expanded tables', async ({ page, appUrl }) => {
    await seedAndOpen(page, appUrl);
    for (const button of await page.getByRole('button', { name: /^Skills in / }).all()) await button.click();
    for (const heading of [text.summaryTime, text.summaryByUnit, text.summaryBySkill])
      await expect(page.getByRole('heading', { level: 2, name: heading })).toBeVisible();
    await expect(page.locator('.Tally__category th').first()).toHaveCSS('display', 'table-cell');
    for (const table of await page.locator('.Tally').all()) {
      const edges = await table.locator('tr > :last-child').evaluateAll(cells => cells.map(cell => {
        const range = document.createRange();
        range.selectNodeContents(cell);
        return { align: getComputedStyle(cell).textAlign, right: range.getBoundingClientRect().right };
      }));
      for (const edge of edges) {
        expect(edge.align).toBe('right');
        expect(Math.abs(edge.right - edges[0].right)).toBeLessThan(1);
      }
    }
  });

  test('every number equals the engine\'s scoring of the scripted fx-full attempt', async ({ page, appUrl, shot }) => {
    const record = scripted();
    const results = engineResults(record);
    await seedAndOpen(page, appUrl, record);
    const blank = Object.values(record.attempt!.questions).filter(question => question.selected === null).length;
    const { correct, total } = results.mcq;
    expect([correct, total, blank]).toEqual([40, 60, 10]);
    await expect(figure(page, 'mcq-correct')).toHaveText(t('summaryCorrect', { correct, total }));
    await expect(figure(page, 'mcq-incorrect')).toHaveText(t('summaryIncorrect', { count: total - correct - blank }));
    await expect(figure(page, 'mcq-blank')).toHaveText(t('summaryBlank', { count: blank }));
    for (const unit of ['1', '2', '3', '4', '5'])
      await expect(figure(page, `unit-${unit}`)).toHaveText(t('summaryTally', results.byUnit[unit] as unknown as Record<string, number>));
    for (const [category, tally] of Object.entries(results.bySkillCategory))
      await expect(figure(page, `category-${category}`)).toHaveText(t('summaryTally', tally as unknown as Record<string, number>));
    await expect(figure(page, 'units-total')).toHaveText(t('summaryTally', { correct, total }));
    await expect(figure(page, 'categories-total')).toHaveText(t('summaryTally', { correct, total }));
    // Each top-level table sums to C and 60.
    for (const rows of [results.byUnit, results.bySkillCategory]) {
      expect(Object.values(rows).reduce((sum, row) => sum + row.correct, 0)).toBe(correct);
      expect(Object.values(rows).reduce((sum, row) => sum + row.total, 0)).toBe(total);
    }
    // Skill codes start collapsed, then each category expands to its codes.
    await expect(page.locator('.Tally__skill').first()).toBeHidden();
    for (const button of await page.getByRole('button', { name: /^Skills in / }).all()) {
      await expect(button).toHaveAttribute('aria-expanded', 'false');
      await button.click();
      await expect(button).toHaveAttribute('aria-expanded', 'true');
    }
    for (const [skill, tally] of Object.entries(results.bySkill))
      await expect(figure(page, `skill-${skill}`)).toHaveText(t('summaryTally', tally as unknown as Record<string, number>));
    await expect(page.locator('.Tally__skill')).toHaveCount(Object.keys(results.bySkill).length);
    // Time used per section, from the locked clocks: 34 and 21 minutes of 90 and 60.
    await expect(figure(page, 'time-I')).toContainText(t('summaryTimeUsed', { used: formatDuration(MINUTES[0] * 60), allowed: formatDuration(FULL.section1.minutes * 60) }));
    await expect(figure(page, 'time-II')).toContainText(t('summaryTimeUsed', { used: formatDuration(MINUTES[1] * 60), allowed: formatDuration(FULL.section2.minutes * 60) }));
    // Section II: progress only; neither points nor composite until 14 judgments.
    await expect(figure(page, 'frq-scored')).toHaveText(t('summaryScored', { scored: 0, total: 14 }));
    await expect(figure(page, 'frq-points')).toHaveCount(0);
    await expect(figure(page, 'composite')).toHaveCount(0);
    await expect(page.getByText(text.resultsNoScale)).toBeVisible();
    await expect(page.locator('.Results')).not.toContainText(/\b[1-5] ?(out of|\/) ?5\b|grade|cutoff/i);
    await shot('summary');
    await page.setViewportSize({ width: 1920, height: 1080 });
    await shot('summary-1920x1080');
    for (const viewport of [{ width: 1024, height: 640 }, { width: 960, height: 540 }]) {
      await page.setViewportSize(viewport);
      await expectNoHorizontalOverflow(page);
    }
    await shot('summary-960x540');
  });

  test('a fully judged attempt shows F/14 and the composite with its formula', async ({ page, appUrl, shot }) => {
    const decisions = [...Array(9).fill(1), ...Array(5).fill(0)] as (0 | 1)[];
    const record = scripted(decisions);
    const results = engineResults(record);
    await seedAndOpen(page, appUrl, record);
    await expect(figure(page, 'frq-points')).toHaveText(t('summaryPoints', { points: results.frqPoints, total: 14 }));
    await expect(figure(page, 'composite')).toHaveText(t('summaryCompositeValue', { value: displayComposite(results)! }));
    expect(displayComposite(results)).toBe('65.95');
    await expect(figure(page, 'formula')).toHaveText(t('summaryFormula', { correct: 40, mcq: 60, points: 9, criteria: 14 }));
    await shot('summary-complete');
  });

  test('the no-official-scale statement is on the summary and in print, which shows the summary alone', async ({ page, appUrl, shot, browserName }, info) => {
    await page.addInitScript(() => { (window as unknown as { printed: number }).printed = 0; window.print = () => { (window as unknown as { printed: number }).printed++; }; });
    await seedAndOpen(page, appUrl, scripted([...Array(9).fill(1), ...Array(5).fill(0)]));
    await page.getByRole('button', { name: text.resultsPrint }).click();
    expect(await page.evaluate(() => (window as unknown as { printed: number }).printed)).toBe(1);
    // Print from another view: the summary still prints, and nothing else does.
    await tab(page, text.resultsTabReview).click();
    await page.emulateMedia({ media: 'print' });
    await expect(page.getByText(text.resultsNoScale)).toBeVisible();
    await expect(figure(page, 'mcq-correct')).toBeVisible();
    await expect(page.locator('.Tally__skill').first()).toBeVisible();
    await expect(page.locator('.Summary__table').first()).toHaveCSS('break-inside', 'avoid');
    for (const hidden of ['.Results__actions', '.Results__tabs', '.Results__panel--review', '.Results__panel--scoring', '.ResultsNotice'])
      await expect(page.locator(hidden)).toBeHidden();
    await shot('print-summary');
    await page.emulateMedia({ media: null });
    await expect(page.getByText(text.resultsNoScale)).toBeHidden();
    await tab(page, text.resultsTabSummary).click();
    await expect(page.getByText(text.resultsNoScale)).toBeVisible();
    // Print media emulation cannot check pagination. Chromium's PDF output has one /Page dictionary per sheet.
    if (browserName === 'chromium') {
      await expect(figure(page, 'composite')).toHaveText('65.95%');
      await tab(page, text.resultsTabScoring).click();
      const margin = { top: '0.4in', bottom: '0.4in', left: '0.4in', right: '0.4in' };
      for (const format of ['Letter', 'A4'] as const) {
        const pdf = await page.pdf({ format, margin });
        await info.attach(`summary-${format}.pdf`, { body: pdf, contentType: 'application/pdf' });
        expect(pdf.toString('latin1').match(/\/Type\s*\/Page\b/g), format).toHaveLength(1);
      }
    }
  });
});

test.describe('the grading copy', () => {
  /** Records the document's title at every print, in place of a dialog. */
  const watchPrints = (page: Page) => page.addInitScript(() => {
    const titles: string[] = [];
    Object.assign(window, { titles });
    window.print = () => { titles.push(document.title); };
  });
  const prints = (page: Page) => page.evaluate(() => (window as unknown as { titles: string[] }).titles);

  test('one print holds every prompt, response and criterion, with blank boxes whatever was judged', async ({ page, appUrl, shot }) => {
    await watchPrints(page);
    await seedAndOpen(page, appUrl, scripted([...Array(9).fill(1), ...Array(5).fill(0)]));
    const title = await page.title();
    await page.getByRole('button', { name: text.gradingPrint, exact: true }).click();
    await expect.poll(() => prints(page), 'the shell names the PDF by this title').toEqual(['practice-grading']);
    await expect(page).toHaveTitle(title);
    // On screen nothing changes: the copy is neither seen nor read out, and adds no scrolling.
    const copy = page.locator('.GradingPrint');
    await expect(copy).toBeHidden();
    await expect(page.getByRole('heading', { name: text.gradingTitle })).toHaveCount(0);
    await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeVisible();
    await expectNoHorizontalOverflow(page);

    await page.emulateMedia({ media: 'print' });
    await expect(copy).toBeVisible();
    for (const element of await page.locator('body > :not(.GradingPrint):not(script)').all()) await expect(element).toBeHidden();
    // The score sheet: whose work it is, every part's points, their total, and no official scale.
    const sheet = copy.locator('.GradingSheet');
    for (const fact of [text.gradingTitle, 'Robin', ID, text.resultsNoScale]) await expect(sheet).toContainText(fact);
    const criteria = Object.keys(engineResults(scripted()).criteria);
    await expect(sheet.locator('tbody tr')).toHaveCount(await copy.locator('.GradingGuide').count());
    await expect(sheet.locator('tfoot td').first()).toHaveText(String(criteria.length));
    await expect(sheet.locator('tfoot td').last()).toHaveText('');
    // Every criterion, in the engine's order, with two empty boxes and no control or judgment.
    expect(await copy.locator('[data-criterion]').evaluateAll(all => all.map(one => (one as HTMLElement).dataset.criterion))).toEqual(criteria);
    await expect(copy.locator('[data-criterion] .GradingCriterion__boxes li')).toHaveText(criteria.flatMap(() => [text.scoringEarned, text.scoringNotEarned]));
    await expect(copy.locator('input, button, mark')).toHaveCount(0);
    // Each part's page has its own prompt, and its own criteria and model answer in words, from the exam's files.
    const part = (letter: string) => copy.locator(`[data-page="${letter}"]`);
    for (const [index, { part: letter, sub, earn_rules, model_response }] of ANSWERS.scoring.parts.entries()) {
      for (const block of FULL.section2.parts[index].prompt) await expect(part(letter)).toContainText('text' in block ? String(block.text) : '');
      const guide = part(letter).locator(`[data-subpart="${sub ? `${letter}-${sub}` : letter}"]`);
      for (const rule of earn_rules) await expect(guide.locator(`[data-criterion="${letter}${sub ? `.${sub}` : ''}.${rule.id}"]`)).toContainText(rule.text);
      await expect(guide).toContainText(model_response[0].text);
    }
    // The responses, formatting kept, each on its own part's page; a part left empty says so.
    await expect(part('A').locator('.ResponseView')).toHaveText('The rows show repeated failures from one address.');
    await expect(part('A').locator('.ResponseView strong')).toHaveText('repeated failures');
    await expect(part('C').locator('.ResponseView')).toHaveText('Block the address at the edge.');
    await expect(part('B')).toContainText(text.scoringEmpty);
    for (const source of FULL.section2.sources) await expect(copy.locator('[data-page="grading"]')).toContainText(source.title);
    await shot('grading-copy');
  });

  test('Print summary afterwards prints the summary alone, and leaving takes the copy away', async ({ page, appUrl }) => {
    await watchPrints(page);
    await seedAndOpen(page, appUrl);
    const title = await page.title();
    const grade = page.getByRole('button', { name: text.gradingPrint, exact: true });
    await grade.dblclick();
    await expect.poll(() => prints(page), 'a double click is one print').toEqual(['practice-grading']);
    await page.getByRole('button', { name: text.resultsPrint }).click();
    expect(await prints(page)).toEqual(['practice-grading', title]);
    await expect(page.locator('.GradingPrint')).toHaveCount(0);
    await page.emulateMedia({ media: 'print' });
    await expect(figure(page, 'mcq-correct')).toBeVisible();
    await page.emulateMedia({ media: null });
    await grade.click();
    await expect.poll(async () => (await prints(page)).length).toBe(3);
    await expect(page.locator('.GradingPrint')).toHaveCount(1);
    await page.getByRole('button', { name: text.resultsHome }).click();
    await expect(page.locator('.Results')).toHaveCount(0);
    await expect(page.locator('.GradingPrint')).toHaveCount(0);
  });

  test('nothing is wider than the paper, and every part asks for a new page', async ({ page, appUrl, browserName }, info) => {
    await watchPrints(page);
    await seedAndOpen(page, appUrl);
    await page.getByRole('button', { name: text.gradingPrint, exact: true }).click();
    await expect.poll(() => prints(page)).toHaveLength(1);
    await page.emulateMedia({ media: 'print' });
    const copy = page.locator('.GradingPrint');
    const over = await copy.evaluate(host => {
      const edge = host.getBoundingClientRect().right;
      return [...host.querySelectorAll('*')].filter(one => one.getBoundingClientRect().right > edge + 1).map(one => `${one.tagName}.${one.className}`);
    });
    expect(over).toEqual([]);
    for (const one of await copy.locator('.GradingPage').all()) await expect(one).toHaveCSS('break-before', 'page');
    if (browserName !== 'chromium') return;
    const margin = { top: '0.4in', bottom: '0.4in', left: '0.4in', right: '0.4in' };
    for (const format of ['Letter', 'A4'] as const) {
      const pdf = await page.pdf({ format, margin });
      await info.attach(`grading-${format}.pdf`, { body: pdf, contentType: 'application/pdf' });
      // The score sheet, then at least a page for each part and for the sources.
      expect(pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)!.length, format).toBeGreaterThan(await copy.locator('.GradingPage').count());
    }
  });
});

test.describe('answer data', () => {
  test('the answers file is never requested during a sitting and is requested when Results opens', async ({ page, appUrl }) => {
    const requested: string[] = [];
    page.on('request', request => requested.push(request.url()));
    const answersScripts = () => requested.filter(url => /\.answers\.js(\?|$)/.test(url));
    await seedRecords(page, { 'e2e-frame': sittingRecord({ index: 2, exit: true }), [ID]: scripted() });
    await page.goto(appUrl);
    await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
    await resumeFromHome(page);
    await expect(page.locator('.ExamFrame')).toBeVisible();
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await page.getByRole('button', { name: text.next, exact: true }).click();
    expect(answersScripts(), 'a sitting loads no answers').toEqual([]);
    expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA?: object }).APCY_DATA ?? {}))).not.toContain('fx-full/answers');
    await page.reload();
    expect(answersScripts(), 'Home loads no answers').toEqual([]);
    await openResults(page, appUrl);
    expect(answersScripts().map(url => new URL(url).pathname.split('/').pop())).toEqual(['fx-full.answers.js']);
    // Leaving Results releases them (ADR 0001 section 4); a second visit requests them again.
    await page.getByRole('button', { name: text.resultsHome }).click();
    await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
    expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA?: object }).APCY_DATA ?? {}))).not.toContain('fx-full/answers');
    await attemptRow(page, ID).getByRole('button', { name: new RegExp(`^${text.results}, `) }).click();
    await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeVisible();
    expect(answersScripts()).toHaveLength(2);
  });
});

test.describe('self-scoring', () => {
  test('late criteria keep progress and the shared response in view, including long keyboard-scrolled work',
    { tag: ['@DEC-02', '@DEC-10', '@UI-FOCUS-01'] }, async ({ page, appUrl, shot }) => {
      const record = finishedRecord({ id: ID, section2: [
        { type: 'setResponse', part: 'B', doc: doc(['The source shows repeated failures. '.repeat(300), []]) },
      ] });
      await seedAndOpen(page, appUrl, record);
      await scoringTab(page, 'B');
      const work = page.getByRole('region', { name: t('scoringWork', { part: 'B' }) });
      const guide = page.locator('[data-subpart="B-ii"]');
      const last = guide.getByRole('radio', { name: text.scoringUnscored }).last();
      await expect(page.getByRole('heading', { level: 2, name: 'Part B', exact: true })).toBeVisible();
      for (const name of [text.scoringPrompt, text.scoringResponse, text.scoringGuidelines])
        await expect(page.getByRole('heading', { level: 3, name, exact: true })).toBeVisible();
      for (const viewport of [{ width: 1280, height: 800 }, { width: 960, height: 540 }]) {
        await page.setViewportSize(viewport);
        await last.evaluate(element => element.scrollIntoView({ block: 'center' }));
        await checkRequirement('DEC-02', async () => {
          await expectNoHorizontalOverflow(page);
          const progress = await measure(page.locator('.Scoring__progress'));
          const pane = await measure(work);
          expect(progress.y).toBeCloseTo(0);
          expect(pane.y).toBeGreaterThanOrEqual(progress.height);
          expect(pane.x + pane.width).toBeLessThan((await measure(guide)).x);
          await expect(work.locator('.PartScoring__prompt').last()).toBeInViewport();
          await expect(work.locator('.ResponseView')).toBeInViewport();
          await expect(last).toBeInViewport({ ratio: 1 });
        });
        await shot(`self-scoring-late-${viewport.width}`, 'viewport');
      }
      await page.getByRole('tab', { name: /^Part B,/ }).press('Tab');
      await expect(work).toBeFocused();
      await expectStyle(work, 'outline-color', 'UI-FOCUS-01');
      await checkRequirement('DEC-10', () => expect(work).toHaveCSS('outline-width', '3px'));
      await page.keyboard.press('End');
      await expect.poll(() => work.evaluate(el => el.scrollHeight - el.clientHeight - el.scrollTop)).toBeLessThan(2);
      await expect(work.getByRole('button', { name: text.scoringSourcesShow })).toBeInViewport();
    });

  test('judging 9 of 14 as earned shows 9 and the composite, saved with the attempt', async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    const ids = Object.keys(engineResults(scripted()).criteria);
    expect(ids).toHaveLength(14);
    await tab(page, text.resultsTabScoring).click();
    const progress = figure(page, 'scoring-progress');
    await expect(progress).toHaveText(t('scoringProgress', { scored: 0, total: 14 }));
    await shot('self-scoring-part-A-unscored');
    for (const [index, id] of ids.entries()) {
      const part = id.split('.')[0];
      await page.getByRole('tab', { name: new RegExp(`^Part ${part},`) }).click();
      // An unjudged criterion is unscored, never zero.
      await expect(choice(page, id, text.scoringUnscored)).toBeChecked();
      await judge(page, id, index < 9 ? text.scoringEarned : text.scoringNotEarned);
      await expect(choice(page, id, index < 9 ? text.scoringEarned : text.scoringNotEarned)).toBeChecked();
      await expect(progress, 'the total updates live').toContainText(t('scoringProgress', { scored: index + 1, total: 14 }));
      if (index === 1) await shot('self-scoring-part-A');
    }
    await expect(progress).toContainText(text.scoringDone);
    await shot('self-scoring-complete');
    const back = page.getByRole('link', { name: text.scoringSummary });
    await expect(back).toBeInViewport();
    await page.getByRole('tab', { name: /^Part E,/ }).press('Shift+Tab');
    await expect(back).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(tab(page, text.resultsTabSummary)).toBeFocused();
    await expect(figure(page, 'frq-points')).toHaveText(t('summaryPoints', { points: 9, total: 14 }));
    // 70 × 40/60 + 30 × 9/14 = 1385/21 percent, rounded half up.
    await expect(figure(page, 'composite')).toHaveText(t('summaryCompositeValue', { value: '65.95' }));
    await expect.poll(async () => (await storedRecord(page, ID))?.attempt?.decisions).toEqual(Object.fromEntries(ids.map((id, i) => [id, i < 9 ? 1 : 0])));
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
    // A reload reopens nothing; Results again rebuilds the same figures from the stored judgments.
    await page.reload();
    await openResults(page, appUrl);
    await expect(figure(page, 'composite')).toHaveText(t('summaryCompositeValue', { value: '65.95' }));
  });

  test('a criterion not yet judged shows as unscored, and clearing one withholds points and the composite', async ({ page, appUrl, shot }) => {
    const record = scripted([...Array(9).fill(1), ...Array(5).fill(0)] as (0 | 1)[]);
    const ids = Object.keys(engineResults(record).criteria);
    await seedAndOpen(page, appUrl, record);
    await expect(figure(page, 'composite')).toHaveText('65.95%');
    await scoringTab(page, 'E');
    const last = ids[13];
    await judge(page, last, text.scoringUnscored);
    await expect(choice(page, last, text.scoringUnscored)).toBeChecked();
    await expect(criterion(page, last)).toHaveClass(/Criterion--unscored/);
    await expect(figure(page, 'scoring-progress')).toHaveText(t('scoringProgress', { scored: 13, total: 14 }));
    await expect(page.getByRole('link', { name: text.scoringSummary })).toHaveCount(0);
    await shot('self-scoring-unscored');
    await tab(page, text.resultsTabSummary).click();
    await expect(figure(page, 'frq-scored')).toHaveText(t('summaryScored', { scored: 13, total: 14 }));
    await expect(figure(page, 'frq-points')).toHaveCount(0);
    await expect(figure(page, 'composite')).toHaveCount(0);
    await expect(page.getByText(text.summaryFinishScoring)).toBeVisible();
    await shot('summary-13-of-14');
    await expect.poll(async () => Object.keys((await storedRecord(page, ID))?.attempt?.decisions ?? {})).toHaveLength(13);
    // Judging it zero brings back the total: 9/14 and 65.95%; changing it to one gives 10/14 and 68.10%.
    await page.getByRole('button', { name: text.summaryOpenScoring }).press('Enter');
    await expect(tab(page, text.resultsTabScoring)).toBeFocused();
    await page.getByRole('tab', { name: /^Part E,/ }).click();
    await judge(page, last, text.scoringEarned);
    await tab(page, text.resultsTabSummary).click();
    await expect(figure(page, 'frq-points')).toHaveText(t('summaryPoints', { points: 10, total: 14 }));
    await expect(figure(page, 'composite')).toHaveText('68.10%');
  });

  test('locked Section II notes accompany their own source and prompt', { tag: '@DEC-51' }, async ({ page, appUrl, shot }) => {
    const note = (scope: string, order: number, note: string): Command => ({
      type: 'setAnnotations', scope, payload: { v: 1, items: [{ order, note,
        anchor: { scope, start: 0, end: 3, startBlock: '0', endBlock: '0' }, style: { colour: 'blue', underline: false } }] },
    });
    const record = finishedRecord({ id: ID, section2: [
      note('II:source:S1', 1, 'Check this source.'), note('II:prompt:A', 2, 'Look for evidence.'),
    ] });
    await seedAndOpen(page, appUrl, record);
    await scoringTab(page);
    await expect(page.getByText('Look for evidence.')).toBeVisible();
    await expect(page.getByText('Check this source.')).toBeHidden();
    await page.getByRole('button', { name: text.scoringSourcesShow }).click();
    const source = page.locator('.ScoringSources__source').first();
    await checkRequirement('DEC-51', async () => {
      await expect(source.locator('.ReviewNote__text')).toHaveText('Check this source.');
      await expect(source.locator('.ReviewNote__quote')).toHaveText(await source.locator('mark').first().innerText());
      await expect(source.locator('button, textarea, [contenteditable], mark[tabindex]')).toHaveCount(0);
      await expect(page.locator('.ReviewNotes')).toHaveCount(2);
      expect(new Set(await page.locator('.ReviewNotes').evaluateAll(nodes => nodes.map(node => node.getAttribute('aria-labelledby')))).size).toBe(2);
    });
    await shot('source-notes', source);
    // Wide evidence tables must scroll inside the source without widening the notes into the rubric.
    const work = page.locator('.PartScoring__work');
    for (const viewport of [{ width: 1280, height: 800 }, { width: 960, height: 540 }]) {
      await page.setViewportSize(viewport);
      // The sticky work column scrolls vertically. Every source must be reachable
      // and must fit horizontally even when it is taller than the column.
      const column = await measure(work);
      for (const item of await page.locator('.ScoringSources__source').all()) {
        await item.scrollIntoViewIfNeeded();
        await expect(item).toBeInViewport();
        const box = await measure(item);
        expect(box.x).toBeGreaterThanOrEqual(column.x - 1);
        expect(box.x + box.width).toBeLessThanOrEqual(column.x + column.width + 1);
      }
      await source.locator('.ReviewNotes').scrollIntoViewIfNeeded();
      await expect(source.locator('.ReviewNotes')).toBeInViewport();
      await expectInside(source.locator('.ReviewNotes'), source);
      await expectNoHorizontalOverflow(page);
    }
    expect((await storedRecord(page, ID))?.attempt?.annotations).toEqual(record.attempt!.annotations);
  });

  test('each part shows its prompt and locked response beside the guidelines, with a model response to reveal', { tag: ['@DEC-04', '@DEC-05', '@DEC-06', '@DEC-10', '@UI-FOCUS-01'] }, async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    await scoringTab(page, 'A');
    const panel = page.locator('.PartScoring[data-part="A"]');
    const response = panel.getByRole('group', { name: t('scoringResponseName', { part: 'A' }) });
    await expect(response).toHaveText('The rows show repeated failures from one address.');
    await expect(response.locator('strong')).toHaveText('repeated failures');
    await expect(panel.locator('[contenteditable], textarea, input:not([type="radio"])')).toHaveCount(0);
    const [work, guide] = [await measure(panel.locator('.PartScoring__work')), await measure(panel.locator('.PartScoring__guidelines'))];
    expect(guide.x, 'the guidelines sit beside the response').toBeGreaterThan(work.x + work.width - 1);
    for (const heading of [text.scoringNoEarn, text.scoringEarnExamples, text.scoringNoEarnExamples, text.scoringEvidence])
      await expect(panel.getByRole('heading', { name: heading, exact: true })).toHaveCount(1);
    await expect(panel.getByText(t('scoringEvidenceRow', { source: 'S1', row: 2 }))).toBeVisible();
    const reveal = panel.getByRole('button', { name: text.scoringModelShow });
    await reveal.click();
    await expect(panel.getByRole('region', { name: text.scoringModel })).toContainText(ANSWERS.scoring.parts[0].model_response[0].text);
    await panel.getByRole('button', { name: text.scoringSourcesShow }).click();
    await expect(panel.locator('.ScoringSources__source')).toHaveCount(FULL.section2.sources.length);
    await checkRequirement('DEC-05', async () => {
      expect(await response.evaluate(element => getComputedStyle(element).fontFamily)).toMatch(/^"?Noto Serif/);
      expect(await panel.locator('.PartScoring__prompt .Blocks').first().evaluate(element => getComputedStyle(element).fontFamily)).toMatch(/^"?Noto Serif/);
    });
    await checkRequirement('DEC-04', async () => {
      expect(await page.getByRole('tab', { name: /^Part A,/ }).evaluate(element => getComputedStyle(element).fontFamily)).toMatch(/^"?Roboto/);
    });
    await checkRequirement('DEC-06', async () => {
      expect(await panel.locator('.Guide__list .Blocks__chip').first().evaluate(element => getComputedStyle(element).fontFamily)).toMatch(/^"?Roboto Mono/);
    });
    // Part B carries both subparts, each with its own criteria, beside the one shared response.
    await page.getByRole('tab', { name: /^Part B,/ }).click();
    await expect(page.locator('.PartScoring[data-part="B"] .Guide')).toHaveCount(2);
    await expect(page.locator('.PartScoring[data-part="B"]')).toContainText(text.scoringEmpty);
    await shot('self-scoring-part-B');
    // Keyboard: the judgment radios take the DEC-10 ring.
    // Tab reaches the first criterion's checked choice (Unscored) with the DEC-10 ring; an arrow key moves along the
    // choices and judges the criterion.
    await page.getByRole('tab', { name: /^Part B,/ }).focus();
    for (let i = 0; i < 20 && !(await page.evaluate(() => (document.activeElement as HTMLInputElement | null)?.name?.startsWith('criterion-'))); i++) await page.keyboard.press('Tab');
    await expect(choice(page, 'B.i.bi-r1', text.scoringUnscored)).toBeFocused();
    await expectStyle(page.locator('.Segmented__option:has(:focus-visible)'), 'outline-color', 'UI-FOCUS-01');
    await page.keyboard.press('ArrowUp');
    await expectSegmentFocus(choice(page, 'B.i.bi-r1', text.scoringNotEarned));
    await expect(page.getByRole('tab', { name: /^Part B, 1 of 4 criteria judged/ })).toContainText('1/4 judged');
    await expect(figure(page, 'scoring-progress')).toHaveText(t('scoringProgress', { scored: 1, total: 14 }));
    await page.keyboard.press('ArrowLeft');
    await expectSegmentFocus(choice(page, 'B.i.bi-r1', text.scoringEarned));
    await judge(page, 'B.i.bi-r1', text.scoringUnscored);
    await expect(choice(page, 'B.i.bi-r1', text.scoringUnscored).locator('..')).toHaveCSS('outline-style', 'none');
  });
});

test.describe('the question review', () => {
  test('filter arrows retain keyboard focus and one Tab stop covers all 60 matches', { tag: ['@DEC-10', '@UI-FOCUS-01'] }, async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    await tab(page, text.resultsTabSummary).press('ArrowRight');
    await page.keyboard.press('Tab');
    await expectSegmentFocus(page.getByRole('radio', { name: text.reviewAll, exact: true }));
    await page.keyboard.press('ArrowRight');
    await expectSegmentFocus(page.getByRole('radio', { name: text.reviewWrong, exact: true }));
    await expect(page.locator('.ReviewList__item')).toHaveCount(20);
    await shot('review-filter-arrow', 'viewport');
    const all = page.getByRole('radio', { name: text.reviewAll, exact: true });
    await all.click();
    await expect(all.locator('..')).toHaveCSS('outline-style', 'none');
    const list = page.locator('.ReviewList__item');
    await expect(list).toHaveCount(60);
    await page.getByRole('button', { name: text.reviewClear }).press('Tab');
    await expect(list.first()).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: text.reviewNext, exact: true })).toBeFocused();
    await page.keyboard.press('Shift+Tab');
    await page.keyboard.press('ArrowDown');
    await expect(list.nth(3)).toBeFocused();
    await page.keyboard.press('End');
    await expect(list.last()).toBeFocused();
    await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', '1');
    await page.keyboard.press('Enter');
    await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', '60');
    await expect(page.locator('.Review__detail')).toBeFocused();
    await page.keyboard.press('Shift+Tab');
    await expect(list.last()).toBeFocused();
  });

  test('filters combine and the count shown matches the list', async ({ page, appUrl, shot }) => {
    const record = scripted();
    const items = reviewItems({ ...record.attempt!, results: null }, FULL, ANSWERS);
    const expected = (filters: Partial<ReviewFilters>) => filterItems(items, { ...NO_FILTERS, ...filters }).map(item => String(item.number));
    await seedAndOpen(page, appUrl, record);
    await tab(page, text.resultsTabReview).click();
    const count = page.locator('.ReviewFilters__count');
    const list = page.locator('.ReviewList__number');
    const check = async (filters: Partial<ReviewFilters>) => {
      const numbers = expected(filters);
      await expect(count).toHaveText(numbers.length === 1 ? t('reviewCountOne', { total: 60 }) : t('reviewCount', { count: numbers.length, total: 60 }));
      if (numbers.length) await expect(list).toHaveText(numbers);
      else await expect(list).toHaveCount(0);
    };
    await check({});
    await page.getByRole('radio', { name: text.reviewWrong, exact: true }).check();
    await check({ result: 'wrong' });
    expect(expected({ result: 'wrong' })).toHaveLength(20);
    await page.getByLabel(text.reviewUnit, { exact: true }).selectOption('3');
    await check({ result: 'wrong', unit: '3' });
    await page.getByLabel(text.reviewUnit, { exact: true }).selectOption('2');
    await check({ result: 'wrong', unit: '2' });
    await shot('review-filter-wrong-unit-2');
    await page.getByLabel(text.reviewSkill, { exact: true }).selectOption('2.A');
    await check({ result: 'wrong', unit: '2', skill: '2.A' });
    await page.getByLabel(text.reviewSkill, { exact: true }).selectOption('1');
    await check({ result: 'wrong', unit: '2', skill: '1' });
    await page.getByLabel(text.reviewUnit, { exact: true }).selectOption('');
    await page.getByLabel(text.reviewSkill, { exact: true }).selectOption('');
    await page.getByRole('checkbox', { name: text.reviewMarked }).check();
    // A marked blank (3) and a marked wrong answer (5) pass Wrong + Marked; a marked correct answer (4) does not.
    await check({ result: 'wrong', marked: true });
    expect(expected({ result: 'wrong', marked: true })).toEqual(['3', '5']);
    await shot('review-marked-wrong');
    await page.getByRole('radio', { name: text.reviewUnanswered, exact: true }).check();
    await check({ result: 'unanswered', marked: true });
    await page.getByRole('radio', { name: text.reviewCorrect, exact: true }).check();
    await check({ result: 'correct', marked: true });
    await page.getByLabel(text.reviewUnit, { exact: true }).selectOption('5');
    await check({ result: 'correct', marked: true, unit: '5' });
    await expect(page.getByText(text.reviewNone)).toBeVisible();
    await shot('review-no-match');
    await page.locator('.Review__empty').getByRole('button', { name: text.reviewClear }).click();
    await check({});
    // Back and Next move within the matches.
    await page.getByRole('radio', { name: text.reviewUnanswered, exact: true }).check();
    await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', '3');
    await page.getByRole('button', { name: text.reviewNext, exact: true }).click();
    await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', '9');
    await expect(page.locator('.ReviewNav__position')).toHaveText(t('reviewPosition', { index: 2, count: 10 }));
    await page.getByRole('button', { name: text.reviewBack, exact: true }).click();
    await expect(page.locator('.ReviewQuestion')).toHaveAttribute('data-question', '3');
    // Filtering changed no score.
    await tab(page, text.resultsTabSummary).click();
    await expect(figure(page, 'mcq-correct')).toHaveText(t('summaryCorrect', { correct: 40, total: 60 }));
  });

  test('a wrong question shows the answer, the key, every option\'s reason, the explanation and the note', async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    await reviewQuestion(page, 5);
    const question = page.locator('.ReviewQuestion');
    const why = ANSWERS.explanations[4];
    await expect(question).toHaveAttribute('data-outcome', 'incorrect');
    await expect(question.locator('.Outcome')).toHaveText(text.outcomeIncorrect);
    await expect(question.locator('.ReviewQuestion__answer')).toHaveText(t('reviewYourAnswer', { answer: 'D' }) + t('reviewKey', { key: 'C' }));
    await expect(question.locator('[data-option="C"] .Tag--key')).toHaveText(text.reviewOptionKey);
    await expect(question.locator('[data-option="D"] .Tag--yoursWrong')).toHaveText(text.reviewOptionYours);
    await expect(question.locator('[data-option="A"] .Tag--struck')).toHaveText(text.reviewOptionStruck);
    for (const letter of ['A', 'B', 'C', 'D'] as const)
      await expect(question.locator(`[data-option="${letter}"] .ReviewOption__reason`)).toHaveText(`${text.reviewReason} ${why.option_evidence[letter]}`);
    await expect(question.locator('.ReviewExplanation')).toContainText(why.explanation[0].text);
    await expect(question.locator('.ReviewQuestion__marked')).toHaveText(text.reviewMarkedFlag);
    await expect(question.locator('.ReviewNote__text')).toHaveText('Check the row count first.');
    await expect(question.locator('mark[data-apcy-mark]')).toHaveCount(1);
    await expect(question.locator('.ReviewStimulus')).toBeVisible();
    await shot('review-wrong-question');
    await reviewQuestion(page, 3);
    await expect(page.locator('.ReviewQuestion__answer')).toHaveText(t('reviewYourAnswer', { answer: text.reviewNoAnswer }) + t('reviewKey', { key: 'A' }));
    await shot('review-unanswered-question');
    await reviewQuestion(page, 1);
    await expect(page.locator('.ReviewQuestion .Outcome')).toHaveText(text.outcomeCorrect);
    await expect(page.locator('[data-option="B"] .Tag--yoursRight')).toHaveText(text.reviewOptionYours);
  });

  test('every set question shows its shared stimulus beside it', async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    const sets = FULL.section1.questions.filter(question => (question.stimulus as { ref?: string } | null)?.ref);
    expect(sets.map(question => question.number)).toEqual([10, 11, 20, 21, 22, 30, 31, 32, 33]);
    for (const question of sets) {
      const ref = (question.stimulus as { ref: string }).ref;
      await reviewQuestion(page, question.number);
      const stimulus = page.locator(`.ReviewStimulus[data-stimulus="${ref}"]`);
      await expect(stimulus).toBeVisible();
      await expect(stimulus.locator('.ReviewStimulus__title')).toHaveText(FULL.section1.stimuli.find(item => item.id === ref)!.title);
      // A focus scroll can move the viewport between separate Playwright calls.
      const [left, right] = await stimulus.evaluate(element => {
        const main = document.querySelector('.ReviewQuestion__main')!;
        return [element, main].map(node => {
          const { x, y, width } = node.getBoundingClientRect();
          return { x, y, width };
        });
      });
      expect(left.x + left.width, `question ${question.number}: the stimulus is beside the question`).toBeLessThanOrEqual(right.x);
      expect(Math.abs(left.y - right.y)).toBeLessThan(2);
      if (question.number === 10) await shot('review-set-question');
    }
    await expect(page.locator('.ReviewStimulus__set')).toHaveText(t('reviewSet', { first: 30, last: 33 }));
  });

  test('each reviewed question shows its unit, topic and LO id, and its answers cannot be changed', async ({ page, appUrl }) => {
    const record = scripted();
    await seedAndOpen(page, appUrl, record);
    await tab(page, text.resultsTabReview).click();
    for (const [index, align] of ANSWERS.alignment.entries()) {
      const question = page.locator('.ReviewQuestion');
      await expect(question).toHaveAttribute('data-question', String(index + 1));
      await expect(question.locator('[data-align="unit"]')).toHaveText(align.unit);
      await expect(question.locator('[data-align="topic"]')).toHaveText(align.topic);
      await expect(question.locator('[data-align="lo"]')).toHaveText(`LO-${align.lo}`);
      await expect(question.locator('.ReviewAlign__hint')).toHaveText(t('reviewChecklist', { lo: align.lo }));
      await expect(question.locator('[data-align="skill"]')).toContainText(align.skill);
      if (index < 59) await page.getByRole('button', { name: text.reviewNext, exact: true }).click();
    }
    // Read-only: no control in a reviewed question can select, strike or edit; a click changes nothing stored.
    const question = page.locator('.ReviewQuestion');
    await expect(question.locator('input, textarea, select, [contenteditable], button')).toHaveCount(1);
    await expect(question.locator('button')).toHaveText([text.reviewBack]);
    await question.locator('[data-option="A"]').click();
    await expect(page.locator('.Results__locked')).toHaveText(text.resultsLocked);
    expect((await storedRecord(page, ID))?.attempt?.questions).toEqual(record.attempt!.questions);
  });
});

async function blockSave(page: Page) {
  await page.evaluate(key => {
    const write = Storage.prototype.setItem;
    window.addEventListener('allow-writes', () => { Storage.prototype.setItem = write; }, { once: true });
    Storage.prototype.setItem = function (name, value) {
      if (name === key) throw new DOMException('full', 'QuotaExceededError');
      write.call(this, name, value);
    };
  }, recordKey(ID));
}
const allowSave = (page: Page) => page.evaluate(() => window.dispatchEvent(new Event('allow-writes')));

test.describe('saving, windows and the way home', () => {
  test('a read-only notice leaves all three Results views operable at the viewport floor and on scroll',
    { tag: '@DEC-02' }, async ({ page, appUrl, shot }) => {
      await seedAndOpen(page, appUrl);
      const other = await page.context().newPage();
      await openResults(other, appUrl);
      await scoringTab(other);
      await judge(other, 'A.a-r1', text.scoringEarned);
      const notice = page.locator('.ReadOnlyNotice');
      await expect(notice.getByRole('button', { name: text.continueHere })).toBeFocused();
      for (const viewport of [{ width: 960, height: 540 }, { width: 1280, height: 800 }]) {
        await page.setViewportSize(viewport);
        for (const name of [text.resultsTabSummary, text.resultsTabReview, text.resultsTabScoring]) {
          await page.evaluate(() => window.scrollTo(0, 0));
          await tab(page, name).click();
          await expect(tab(page, name)).toHaveAttribute('aria-selected', 'true');
          await checkRequirement('DEC-02', async () => {
            const box = await measure(notice);
            expect(box.y + box.height).toBeLessThanOrEqual((await measure(page.locator('.Results__header'))).y);
            await expectNoHorizontalOverflow(page);
            await page.evaluate(() => window.scrollTo(0, 300));
            const scrolled = await measure(notice);
            expect(scrolled.y + scrolled.height).toBeLessThanOrEqual(0);
          });
        }
      }
      await page.setViewportSize({ width: 960, height: 540 });
      await page.evaluate(() => window.scrollTo(0, 0));
      await shot('read-only-960x540', 'viewport');
      await other.close();
    });

  test('a failed save keeps the judgment in memory with a warning, retry and export', { tag: '@DEC-30' }, async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    await expect(page.locator('.ResultsNotice')).toHaveText(text.resultsSaved);
    await blockSave(page);
    await scoringTab(page, 'A');
    await judge(page, 'A.a-r1', text.scoringEarned);
    const notice = page.locator('.ResultsNotice--warning');
    await checkRequirement('DEC-30', async () => {
      await expect(notice).toContainText(text.resultsSaveFailed);
      await expect(notice.getByRole('button', { name: text.saveRetry })).toBeVisible();
      await expect(notice.getByRole('button', { name: new RegExp(`^${text.exportAttempt}`) })).toBeVisible();
      expect((await storedRecord(page, ID))?.attempt?.decisions).toEqual({});
    });
    await expect(choice(page, 'A.a-r1', text.scoringEarned)).toBeChecked();
    await shot('save-failed', 'viewport');
    // Both actions in the same task: the export cannot rely on a new render or a debounced write.
    await choice(page, 'A.a-r2', text.scoringNotEarned).evaluate(radio => {
      (radio as HTMLInputElement).click();
      document.querySelector<HTMLButtonElement>('.ResultsNotice--warning .TextButton')!.click();
    });
    const dialog = page.getByRole('dialog', { name: text.exportTitle });
    await expect(dialog).toContainText('Robin');
    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
    const file = JSON.parse(readFileSync(await (await download).path(), 'utf8'));
    expect(file.results).toEqual({ decisions: { 'A.a-r1': 1, 'A.a-r2': 0 } });
    expect(file.snapshot.phase.kind).toBe('finished');
    expect(file.snapshot.attempt.results).toBeUndefined();
    await notice.getByRole('button', { name: text.saveRetry }).evaluate(button => {
      window.dispatchEvent(new Event('allow-writes'));
      (button as HTMLButtonElement).click();
    });
    await checkRequirement('DEC-30', async () => {
      await expect(page.locator('.ResultsNotice')).toHaveText(text.resultsSaved);
      expect((await storedRecord(page, ID))?.attempt?.decisions).toEqual(file.results.decisions);
    });
  });

  test('with storage blocked, an imported attempt is judged in memory with the warning and Export', async ({ page, appUrl, shot }) => {
    await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('Blocked for the test', 'SecurityError'); } });
    });
    await page.clock.setFixedTime(EPOCH);
    await page.goto(appUrl);
    const record = scripted();
    const file = serializeAttempt(record as Parameters<typeof serializeAttempt>[0], 1);
    await page.locator('.Home__file').setInputFiles({ name: 'attempt.json', mimeType: 'application/json', buffer: Buffer.from(file) });
    await expect(page.getByText(text.importDoneMemory)).toBeVisible();
    await attemptRow(page, ID).getByRole('button', { name: new RegExp(`^${text.results}, `) }).click();
    const notice = page.locator('.ResultsNotice--warning');
    await expect(notice).toContainText(text.resultsSaveUnavailable);
    await expect(notice.getByRole('button', { name: new RegExp(`^${text.exportAttempt}`) })).toBeVisible();
    await scoringTab(page, 'A');
    await judge(page, 'A.a-r1', text.scoringNotEarned);
    await expect(figure(page, 'scoring-progress')).toHaveText(t('scoringProgress', { scored: 1, total: 14 }));
    await shot('storage-unavailable', 'viewport');
  });

  for (const action of [text.resultsPrint, text.gradingPrint, text.resultsHome]) {
    test(`holding Enter on Continue here cannot activate the restored ${action} button`, async ({ page, appUrl }) => {
      await seedAndOpen(page, appUrl);
      await page.evaluate(() => {
        window.print = () => { document.body.dataset.printed = 'yes'; };
      });
      const button = page.getByRole('button', { name: action, exact: true });
      await button.focus();
      const other = await page.context().newPage();
      await openResults(other, appUrl);
      await page.bringToFront();
      await expect(page.getByRole('button', { name: text.continueHere })).toBeFocused();
      await page.keyboard.down('Enter');
      await expect(button).toBeFocused();
      await page.keyboard.down('Enter');
      await page.keyboard.up('Enter');
      await expect(button).toBeFocused();
      await expect(page.locator('body')).not.toHaveAttribute('data-printed', 'yes');
      await expect(page.locator('.GradingPrint')).toHaveCount(0);
      await page.keyboard.press('Enter');
      if (action === text.resultsHome) await expect(page.locator('.Results')).toHaveCount(0);
      else await expect(page.locator('body')).toHaveAttribute('data-printed', 'yes');
      await other.close();
    });
  }

  test('a superseded window shows the judgments read-only until Continue here takes the attempt back', async ({ page, appUrl, shot }) => {
    await seedAndOpen(page, appUrl);
    await scoringTab(page);
    await choice(page, 'A.a-r2', text.scoringUnscored).focus();
    const other = await page.context().newPage();
    await openResults(other, appUrl);
    await scoringTab(other, 'A');
    await judge(other, 'A.a-r1', text.scoringEarned);
    await expect.poll(async () => (await storedRecord(other, ID))?.attempt?.decisions).toEqual({ 'A.a-r1': 1 });
    const notice = page.locator('.ReadOnlyNotice');
    await expect(notice).toContainText(text.readOnlyNotice);
    await expect(page.getByText(text.resultsReadOnly)).toBeVisible();
    for (const label of [text.scoringEarned, text.scoringNotEarned, text.scoringUnscored]) await expect(choice(page, 'A.a-r2', label)).toBeDisabled();
    await shot('read-only', 'viewport');
    const claim = notice.getByRole('button', { name: text.continueHere });
    await expect(claim).toBeFocused();
    await blockSave(page);
    await claim.press('Enter');
    await expect(notice).toContainText(text.continueFailed);
    await expect(tab(page, text.resultsTabScoring)).toHaveAttribute('aria-selected', 'true');
    await expect(choice(page, 'A.a-r2', text.scoringUnscored)).toBeDisabled();
    expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA: object }).APCY_DATA))).toContain('fx-full/answers');
    await shot('takeover-failed', 'viewport');
    await allowSave(page);
    await claim.press('Enter');
    await expect(notice).toHaveCount(0);
    await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeVisible();
    await expect(page.locator('.Results :focus')).toHaveCount(1);
    await expect(choice(page, 'A.a-r1', text.scoringEarned), 'the newest judgments').toBeChecked();
    await judge(page, 'A.a-r2', text.scoringNotEarned);
    await expect.poll(async () => (await storedRecord(page, ID))?.attempt?.decisions).toEqual({ 'A.a-r1': 1, 'A.a-r2': 0 });
    await expect(other.locator('.ReadOnlyNotice')).toContainText(text.readOnlyNotice);
    await other.close();
  });

  test('Return to Home saves and lands on this attempt\'s Results button', { tag: '@DEC-31' }, async ({ page, appUrl }) => {
    await seedAndOpen(page, appUrl);
    await scoringTab(page, 'C');
    await judge(page, 'C.c-r3', text.scoringEarned);
    await page.getByRole('button', { name: text.resultsHome }).click();
    await checkRequirement('DEC-31', async () => {
      await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
      await expect(attemptRow(page, ID).getByRole('button', { name: new RegExp(`^${text.results}, `) })).toBeFocused();
      expect((await storedRecord(page, ID))?.attempt?.decisions).toEqual({ 'C.c-r3': 1 });
    });
    // Home shows no score (B3.1).
    await expect(page.locator('main')).not.toContainText(/%|criteria scored|points/);
  });

  test('the views are tabs operable by keyboard', { tag: '@UI-FOCUS-01' }, async ({ page, appUrl }) => {
    await seedAndOpen(page, appUrl);
    const summary = tab(page, text.resultsTabSummary);
    await summary.focus();
    await page.keyboard.press('ArrowRight');
    await expect(tab(page, text.resultsTabReview)).toBeFocused();
    await expect(tab(page, text.resultsTabReview)).toHaveAttribute('aria-selected', 'true');
    await expectStyle(tab(page, text.resultsTabReview), 'outline-color', 'UI-FOCUS-01');
    await page.keyboard.press('End');
    await expect(tab(page, text.resultsTabScoring)).toHaveAttribute('aria-selected', 'true');
    await page.keyboard.press('Home');
    await expect(summary).toHaveAttribute('aria-selected', 'true');
    const box = await measure(page.locator('.Results__actions'));
    expect(box.y).toBeLessThan(160);
  });
});
