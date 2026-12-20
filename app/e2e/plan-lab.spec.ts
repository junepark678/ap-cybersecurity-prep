import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import vm from 'node:vm';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { distDir } from './support/paths.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * Plan forms through the subject view (#341), on the plan lab (dist/gallery-plan.html, development builds): the shipped
 * exam frame, policy tools, directions, navigator, review grid and response placeholders over the committed v2
 * fixtures fx-paper4 (weighted-rubric) and fx-branch (raw-tallies), then each profile's score breakdown. The lab keeps
 * its work per form in local storage, which each test starts empty, so every run is the same.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const section = (label: string) => t('sectionTitle', { label });

async function openLab(page: Page, appUrl: string, query: string) {
  await page.goto(new URL(`gallery-plan.html?${query}`, appUrl).href);
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

const frame = (page: Page) => ({
  title: page.locator('.ExamFrame__title'),
  directions: page.getByRole('button', { name: text.directions, exact: true }),
  calculator: page.getByRole('button', { name: text.toolCalculator, exact: true }),
  reference: page.getByRole('button', { name: text.toolReference, exact: true }),
  annotate: page.getByRole('button', { name: text.annotate, exact: true }),
  more: page.getByRole('button', { name: text.more, exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
});

/** From a part's last question through its review page to the next part's first question. */
async function nextPart(page: Page, label: string) {
  await frame(page).next.click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  await frame(page).next.click();
  await expect(frame(page).title).toHaveText(section(label));
}

const labRecord = (page: Page, form: string) => page.evaluate(id => localStorage.getItem(`apcy-plan-lab:${id}`), form);

// eslint-disable-next-line @typescript-eslint/no-explicit-any -- test data: authored plans as JSON
type Json = Record<string, any>;
type LabData = Record<string, { plan: Json; keys: Json; profile?: Json }>;

/** The lab's forms as the development build wrote them to dist/gallery-plan-data.js. */
function builtLabData(): LabData {
  const sandbox: Record<string, unknown> = {};
  sandbox.self = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(readFileSync(join(distDir(), 'gallery-plan-data.js'), 'utf8'), sandbox);
  return JSON.parse(JSON.stringify(sandbox.APCY_PLAN_LAB)) as LabData;
}

/**
 * Serves the lab its built forms after `edit` has changed a copy: test data only, never written to the build. The
 * lab checks an edited plan like any other, against a profile the test passes where the committed ones will not do.
 */
async function serveLab(page: Page, edit: (data: LabData) => void) {
  const data = builtLabData();
  edit(data);
  const body = `self.APCY_PLAN_LAB = ${JSON.stringify(data)};\n`;
  await page.route('**/gallery-plan-data.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body }));
}

/** Puts fx-branch under a profile the committed set does not have: its own, with another option count or scoring. */
function underTestProfile(data: LabData, changes: Json) {
  data['fx-branch'].plan.profile = 'test-lab/1';
  data['fx-branch'].profile = {
    id: 'test-lab/1', option_count: 4, max_form_items: 200, subjects: ['synthetic'], scoring: 'raw-tallies',
    policies: { review: ['none', 'module', 'all'], calculator: ['off', 'scientific', 'graphing', 'switchable'], onEnter: ['keep', 'clear'], reference: [false] },
    ...changes,
  };
}

test('a paper item draws its stem placeholders and takes a done mark, with no calculator where the policy is off', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  const ui = frame(page);
  await expect(ui.title).toHaveText(section('1'));
  await expect(ui.calculator).toHaveCount(0);
  await expect(ui.reference).toHaveCount(0);
  await expect(ui.position).toHaveText(t('questionPosition', { number: 1, total: 1 }));
  const pane = page.getByRole('region', { name: t('questionLabel', { number: 1 }) });
  await expect(pane).toHaveAttribute('data-kind', 'paper');
  await expect(pane.getByRole('math', { name: 'a squared plus b squared equals c squared' })).toBeVisible();
  await expect(pane.getByRole('math', { name: 'Quadratic formula' })).toBeVisible();
  // The authored alt text names the table (R8), through the shared renderer's caption.
  await expect(pane.getByRole('table', { name: 'A two-column state table' })).toContainText('ready');
  await expect(pane.locator('.PlanDiagram')).toContainText(t('diagramEdge', { from: 'Client', to: 'Server' }));
  const done = pane.getByRole('checkbox', { name: text.paperDone });
  await expect(done).not.toBeChecked();
  await shot('frame-paper', 'viewport');
  await done.check();
  await expect(done).toBeChecked();
  // The navigator shows it answered, by the same grid as a legacy section.
  await ui.position.click();
  const grid = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(grid).toBeVisible();
  await expect(grid.locator('.QuestionCell').first()).toHaveClass(/QuestionCell--answered/);
  await shot('navigator-paper', 'viewport');
  await page.keyboard.press('Escape');
  await expect(grid).toHaveCount(0);
  await expect(ui.position).toBeFocused();
});

test('a typed item names its pending box, and the graphing calculator policy opens its panel from the header', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  const ui = frame(page);
  await expect(page.getByRole('region', { name: t('questionLabel', { number: 1 }) })).toHaveAttribute('data-kind', 'typed');
  await expect(page.locator('.Response--typed')).toHaveText(text.typedPending);
  await expect(ui.calculator).toBeVisible();
  await expect(ui.calculator).toHaveAttribute('aria-haspopup', 'dialog');
  await ui.calculator.click();
  const panel = page.getByRole('dialog', { name: t('toolPanel', { tool: text.toolCalculator, section: section('2') }) });
  await expect(panel).toBeVisible();
  await expect(panel).toContainText(t('calculatorAllowed', { section: section('2'), mode: text.calculatorGraphing }));
  await shot('frame-typed-calculator', 'viewport');
  await panel.getByRole('button', { name: text.close }).click();
  await expect(panel).toHaveCount(0);

  // Header order: Directions, then the policy tool, then Annotate and More.
  await ui.directions.focus();
  const order: string[] = [];
  for (let step = 0; step < 3; step += 1) {
    await page.keyboard.press('Tab');
    order.push(await page.evaluate(() => document.activeElement?.textContent?.trim() ?? ''));
  }
  expect(order).toEqual([text.toolCalculator, text.annotate, text.more]);
});

test('a numeric item keeps its answer exactly as typed under its own label', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  await nextPart(page, '3');
  const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
  await expect(field).toHaveAccessibleDescription(text.numericHint);
  await field.fill(' 0.125 ');
  await expect(field).toHaveValue(' 0.125 ');
  await shot('frame-numeric', 'viewport');
  // Tab leaves the field for the footer, in order.
  await page.keyboard.press('Tab');
  await expect(frame(page).position).toBeFocused();
});

test('a part that includes earlier parts shows them read-only, and its directions list its policy', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  for (const label of ['2', '3', '4']) await nextPart(page, label);
  for (const label of ['1', '2'])
    await expect(page.getByRole('region', { name: t('includedFrom', { section: section(label) }) })).toBeVisible();
  await expect(frame(page).calculator).toHaveCount(0);
  await frame(page).directions.click();
  const directions = page.locator('.DirectionsPanel');
  await expect(directions).toContainText('Read each prompt carefully.');
  await expect(directions).toContainText(text.toolsNoCalculator);
  await expect(directions).toContainText(t('toolsIncludes', { parts: t('listPair', { first: section('1'), second: section('2') }) }));
  // The lab sits untimed, so its directions give no timer guidance (R10).
  await expect(directions).not.toContainText(text.defaultTimer);
  await shot('frame-includes-directions', 'viewport');
});

test('a permitted calculator is described as permitted and not yet built, and an untimed part has no timer guidance (R10)', async ({ page, appUrl }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  await frame(page).directions.click();
  const directions = page.locator('.DirectionsPanel');
  await expect(directions).toContainText(t('toolsCalculator', { mode: text.calculatorGraphing }));
  await expect(directions).toContainText('not part of this build');
  await expect(directions).not.toContainText('is available');
  await expect(directions).not.toContainText(text.defaultTimer);
});

test('choice items draw the profile\'s four letters as one radio group, and marks reach the review grid', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-branch');
  const group = page.getByRole('radiogroup', { name: text.answerChoices });
  await expect(group.getByRole('radio')).toHaveCount(4);
  await expect(group.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D']);
  // One Tab stop: focus lands on A, the arrows move, Space chooses.
  await page.getByRole('button', { name: text.markForReview }).focus();
  await page.keyboard.press('Tab');
  await expect(group.getByRole('radio').first()).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await expect(group.getByRole('radio').nth(1)).toHaveAttribute('aria-checked', 'true');
  await page.getByRole('button', { name: text.markForReview }).click();
  await shot('frame-choice', 'viewport');
  for (let step = 0; step < 4; step += 1) await frame(page).next.click();
  const card = page.getByRole('region', { name: t('sectionQuestions', { section: section('1') }) });
  const cells = card.locator('.QuestionCell');
  await expect(cells).toHaveCount(4);
  await expect(cells.first()).toHaveClass(/QuestionCell--answered/);
  await expect(cells.first()).toHaveClass(/QuestionCell--marked/);
  await expect(cells.nth(1)).toHaveClass(/QuestionCell--blank/);
  await shot('review-choice', 'viewport');
});

test('a five-option profile draws five choices in one column, the fifth under the fourth at full width (R1)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => {
    underTestProfile(data, { option_count: 5 });
    for (const module of data['fx-branch'].plan.modules) for (const item of module.items) item.options = [...item.options, 'Synthetic option E.'];
  });
  await openLab(page, appUrl, 'form=fx-branch');
  const group = page.getByRole('radiogroup', { name: text.answerChoices });
  await expect(group.getByRole('radio')).toHaveCount(5);
  await expect(group.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D', 'E']);
  const boxes = await group.getByRole('radio').evaluateAll(radios => radios.map(radio => {
    const { x, y, width, height } = radio.getBoundingClientRect();
    return { x, y, width, height };
  }));
  for (const box of boxes) {
    expect(Math.abs(box.x - boxes[0].x), 'every choice starts at A\'s left edge').toBeLessThanOrEqual(1);
    expect(Math.abs(box.width - boxes[0].width), 'every choice is as wide as A').toBeLessThanOrEqual(1);
    expect(box.height, 'no choice is squeezed into a narrow column').toBeLessThan(120);
  }
  boxes.slice(1).forEach((box, index) => expect(box.y, `${'BCDE'[index]} sits below the choice before it`).toBeGreaterThan(boxes[index].y + boxes[index].height));
  // E is reached and chosen like the others: arrows move, Space chooses.
  await page.getByRole('button', { name: text.markForReview }).focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('End');
  await expect(group.getByRole('radio').nth(4)).toBeFocused();
  await page.keyboard.press('Space');
  await expect(group.getByRole('radio').nth(4)).toHaveAttribute('aria-checked', 'true');
  await expectNoHorizontalOverflow(page);
  await shot('frame-choice-five', 'viewport');
});

test('an authored question number is shown as written, and the item is still told apart by its id (R7)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => { data['fx-branch'].plan.modules[0].items[0].number = 17; });
  await openLab(page, appUrl, 'form=fx-branch');
  const pane = page.getByRole('region', { name: t('questionLabel', { number: 17 }) });
  await expect(pane).toHaveAttribute('data-item', 'fx-branch-r1-q01');
  await expect(pane.locator('.QuestionBar__number')).toHaveText('17');
  await expect(frame(page).position).toHaveText(t('questionPosition', { number: 17, total: 4 }));
  await frame(page).position.click();
  const grid = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(grid.locator('.QuestionCell__number')).toHaveText(['17', '2', '3', '4']);
  await shot('navigator-authored-number', 'viewport');
  await grid.getByRole('button', { name: new RegExp(`^${t('cellQuestion', { number: 2 })},`) }).click();
  await expect(page.getByRole('region', { name: t('questionLabel', { number: 2 }) })).toHaveAttribute('data-item', 'fx-branch-r1-q02');
});

test('review follows the part\'s policy: none has no review page, all lists the included prompts, which open read only (R2)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => {
    data['fx-paper4'].plan.modules[0].review = 'none';
    data['fx-paper4'].plan.modules[3].review = 'all';
  });
  await openLab(page, appUrl, 'form=fx-paper4');
  const ui = frame(page);
  // Section 1 has review "none": no Go to Review Page, and Next from its last prompt goes straight on.
  await ui.position.click();
  const navigator = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(navigator).toBeVisible();
  await expect(navigator.getByRole('button', { name: text.goToReview })).toHaveCount(0);
  await page.keyboard.press('Escape');
  await ui.next.click();
  await expect(ui.title).toHaveText(section('2'));
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toHaveCount(0);
  await nextPart(page, '3');
  await nextPart(page, '4');
  // Section 4 has review "all": Next walks its own prompt, then the included ones, read only, then review.
  await ui.next.click();
  const included = page.getByRole('region', { name: t('planInclude', { number: 1 }) });
  await expect(included).toHaveAttribute('data-item', 'fx-paper4-m1-q01');
  await expect(included).toHaveAttribute('data-readonly', '');
  await expect(included.getByRole('checkbox', { name: text.paperDone })).toBeDisabled();
  await expect(included.getByRole('button', { name: text.markForReview })).toHaveCount(0);
  await expect(included).toContainText(text.planReadOnly);
  await shot('included-read-only', 'viewport');
  await ui.next.click();
  await expect(page.getByRole('region', { name: t('planInclude', { number: 1 }) })).toHaveAttribute('data-item', 'fx-paper4-m2-q01');
  await ui.next.click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  await expect(page.getByRole('grid', { name: t('sectionQuestions', { section: section('4') }) }).locator('.QuestionCell')).toHaveCount(1);
  for (const label of ['1', '2']) {
    const grid = page.getByRole('grid', { name: t('includedFrom', { section: section(label) }) });
    await expect(grid.getByRole('button', { name: `${t('cellQuestion', { number: 1 })}, ${text.cellUnanswered}, ${text.cellReadOnly}` })).toBeVisible();
  }
  await shot('review-all-included', 'viewport');
  await page.getByRole('grid', { name: t('includedFrom', { section: section('1') }) }).getByRole('button').click();
  await expect(page.getByRole('region', { name: t('planInclude', { number: 1 }) })).toHaveAttribute('data-item', 'fx-paper4-m1-q01');
  await expect(page.getByRole('checkbox', { name: text.paperDone })).toBeDisabled();
});

test('the tool panel returns focus to its tool button on Escape and Close, and closes when focus leaves it (R4)', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  const ui = frame(page);
  const panel = page.getByRole('dialog', { name: t('toolPanel', { tool: text.toolCalculator, section: section('2') }) });
  const close = panel.getByRole('button', { name: text.close });

  await ui.calculator.click();
  await expect(close).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(panel).toHaveCount(0);
  await expect(ui.calculator).toBeFocused();
  await shot('tool-panel-focus-return', 'viewport');

  await page.keyboard.press('Enter');
  await expect(close).toBeFocused();
  await close.click();
  await expect(panel).toHaveCount(0);
  await expect(ui.calculator).toBeFocused();

  // Tab past Close leaves the panel: it closes, focus stays where Tab put it, and Escape has nothing left to close.
  await page.keyboard.press('Enter');
  await expect(close).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(panel).toHaveCount(0);
  await expect(ui.annotate).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(ui.annotate).toBeFocused();
  await expect(panel).toHaveCount(0);

  // A press elsewhere on the page closes it too.
  await ui.calculator.click();
  await expect(panel).toBeVisible();
  await page.locator('.QuestionPane__stem').click();
  await expect(panel).toHaveCount(0);
  expect(await page.evaluate(() => document.activeElement === document.body || !!document.activeElement?.closest('.ExamFrame'))).toBe(true);
});

test.describe('score breakdowns from the profile', () => {
  test('raw-tallies counts keyed items per part on the path and leaves pretest items out', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-branch');
    const group = page.getByRole('radiogroup', { name: text.answerChoices });
    await group.getByRole('radio').first().click();
    await frame(page).next.click();
    await group.getByRole('radio').nth(2).click();
    await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q02":"C"');
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'raw-tallies');
    await expect(page.locator('.Results__noScale')).toHaveText(text.resultsNoScale);
    await expect(page.locator('.Summary__note')).toHaveText(text.summaryPretest);
    await expect(page.locator('[data-figure="section-1-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 3 }));
    await expect(page.locator('[data-figure="section-1-incorrect"]')).toHaveText(text.summaryIncorrectOne);
    await expect(page.locator('[data-figure="section-1-blank"]')).toHaveText(t('summaryBlank', { count: 1 }));
    await expect(page.locator('[data-card]')).toHaveCount(4);
    // Scored items on the default path: three, two, three and one (route alternatives are not counted twice).
    await expect(page.locator('[data-figure="sections-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="subjects-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="composite"]')).toHaveCount(0);
    await expectNoHorizontalOverflow(page);
    await shot('results-raw-tallies');
  });

  test('weighted-rubric withholds points until every criterion is judged and names work with no rubric', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-paper4&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'weighted-rubric');
    await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 0, total: 1 }));
    const scored = page.locator('[data-figure="rubric-scored"]');
    await expect(scored).toHaveText(t('summaryScored', { scored: 0, total: 2 }));
    await expect(scored).toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-card="rubric"]')).toContainText(text.summaryFinishRubric);
    await expect(page.locator('[data-figure="rubric-missing"]')).toHaveText(text.summaryRubricMissingOne);
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveCount(0);
    // Sections of written work alone have no keyed questions: said in words, never 0/0 (judgment call e).
    await expect(page.locator('#summary-sections')).toHaveText(text.summaryBySection);
    await expect(page.locator('[data-figure="section-1"]')).toHaveText(text.summaryNoKeyed);
    await expect(page.locator('[data-figure="section-3"]')).toHaveText(t('summaryTally', { correct: 0, total: 1 }));
    await expect(page.locator('.Tally__value').filter({ hasText: /^0\/0$/ })).toHaveCount(0);
    await shot('results-weighted-rubric-incomplete');
    // Every criterion judged, but m4's paper response has no rubric: a named subtotal, and the total withheld (R6).
    await openLab(page, appUrl, 'form=fx-paper4&view=results&judged=1');
    const subtotal = page.locator('[data-figure="rubric-subtotal"]');
    await expect(subtotal).toHaveText(t('summaryRubricSubtotal', { points: 3, total: 3 }));
    await expect(subtotal).toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-card="rubric"]')).toContainText(text.summaryRubricWithheld);
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveCount(0);
    await expect(page.locator('[data-figure="rubric-scored"]')).toHaveText(t('summaryScored', { scored: 2, total: 2 }));
    await shot('results-weighted-rubric-judged');
  });

  test('weighted-rubric shows its total only once every response has a rubric and every criterion is judged (R6)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => {
      data['fx-paper4'].keys['fx-paper4-m4-q01'] = { scoring: { points: 1, criteria: [{ id: 'own', text: 'Shows the work.', points: 1 }] } };
    });
    await openLab(page, appUrl, 'form=fx-paper4&view=results&judged=1');
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveText(t('summaryPoints', { points: 4, total: 4 }));
    await expect(page.locator('[data-figure="rubric-points"]')).not.toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-figure="rubric-subtotal"]')).toHaveCount(0);
    await expect(page.locator('[data-figure="rubric-missing"]')).toHaveCount(0);
    await shot('results-weighted-rubric-complete');
  });

  test('keyed items that name no subject keep their own row, so the subject rows add up to the total (R5)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => { delete data['fx-branch'].plan.modules[0].items[0].subject; });
    await openLab(page, appUrl, 'form=fx-branch');
    await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
    await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('#summary-subjects')).toHaveText(text.summaryBySubject);
    await expect(page.locator('[data-figure="subject-synthetic"]')).toHaveText(t('summaryTally', { correct: 0, total: 8 }));
    await expect(page.locator('[data-figure="subjects-unclassified"]')).toHaveText(t('summaryTally', { correct: 1, total: 1 }));
    await expect(page.locator('[data-table="subjects"] [data-row=""] th')).toHaveText(text.summaryUnclassified);
    await expect(page.locator('[data-figure="subjects-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await shot('results-subject-unclassified');
  });

  test('a plan profile naming the 70/30 composite is reported as unsupported, with no counts under its name (R9)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => underTestProfile(data, { scoring: 'cyber-70-30' }));
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'cyber-70-30');
    await expect(page.locator('[data-figure="scoring-unsupported"]')).toHaveText(text.summaryUnsupported);
    await expect(page.locator('[data-card="unsupported"]')).toContainText(text.summaryUnsupportedComposite);
    await expect(page.locator('[data-card]')).toHaveCount(1);
    await expect(page.locator('.Tally')).toHaveCount(0);
    await expect(page.locator('.Summary')).not.toContainText(/correct/);
    await shot('results-unsupported-scoring');
  });
});

test('leaving a form and reopening it keeps its work, and the other form\'s work is untouched', async ({ page, appUrl }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await page.getByRole('checkbox', { name: text.paperDone }).check();
  await nextPart(page, '2');
  await nextPart(page, '3');
  await page.getByRole('textbox', { name: t('numericName', { number: 1 }) }).fill('0.125');
  await expect.poll(() => labRecord(page, 'fx-paper4')).toContain('0.125');
  const paper = await labRecord(page, 'fx-paper4');

  await openLab(page, appUrl, 'form=fx-branch');
  await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
  await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
  const branch = await labRecord(page, 'fx-branch');
  expect(await labRecord(page, 'fx-paper4'), 'working on fx-branch leaves fx-paper4 alone').toBe(paper);

  await openLab(page, appUrl, 'form=fx-paper4');
  await expect(frame(page).title).toHaveText(section('3'));
  await expect(page.getByRole('textbox', { name: t('numericName', { number: 1 }) })).toHaveValue('0.125');
  expect(await labRecord(page, 'fx-paper4')).toBe(paper);
  expect(await labRecord(page, 'fx-branch'), 'reopening fx-paper4 leaves fx-branch alone').toBe(branch);
  await openLab(page, appUrl, 'form=fx-paper4&view=results');
  await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 1 }));
});

for (const [name, viewport, scale] of [
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['200-zoom', { width: 640, height: 384 }, 2],
  ['narrow', { width: 960, height: 540 }, 1],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });
    test('the policy tool, the response and the footer stay reachable by keyboard', async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, 'form=fx-paper4');
      await nextPart(page, '2');
      await nextPart(page, '3');
      const ui = frame(page);
      await ui.directions.focus();
      await page.keyboard.press('Tab');
      await expect(ui.calculator).toBeFocused();
      await expect(ui.calculator).toBeInViewport();
      await page.keyboard.press('Enter');
      const panel = page.getByRole('dialog', { name: t('toolPanel', { tool: text.toolCalculator, section: section('3') }) });
      await expect(panel).toBeVisible();
      await expect(panel.getByRole('button', { name: text.close })).toBeInViewport();
      await shot(`tool-panel-${name}`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(panel).toHaveCount(0);
      const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
      await field.focus();
      await expect(field).toBeInViewport();
      await field.fill('0.5');
      await page.keyboard.press('Tab');
      await expect(ui.position).toBeFocused();
      await expect(ui.position).toBeInViewport();
      // The part's only prompt has nothing before it in its policy, and the lab never reopens a part it has left.
      await expect(ui.back).toHaveCount(0);
      await page.keyboard.press('Tab');
      await expect(ui.next).toBeFocused();
      await expect(ui.next).toBeInViewport();
      await shot(`numeric-${name}`, 'viewport');
    });
  });
}
