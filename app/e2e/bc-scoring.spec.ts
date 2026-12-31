import { readFileSync } from 'node:fs';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import type { Command, OptionId } from '../src/engine/index';
import { text } from '../src/text/catalogue';
import { attemptRow, finishedRecord, seedRecords, storedRecord } from './support/sitting';
import { finishedAttempt, FORM, judgedAll, keysOf, routePlan, savedAttempts, TITLE, WRITTEN } from './support/bc-score';
import { backHome, beginPlan, endSection, resumeButton, startSection } from './support/plan-flow';

// #361: six independently scored written questions and the 50/50 practice composite of a Calculus BC sitting.
// Every figure below is worked out by hand from the fixture: 42 keyed questions, and 16 criteria worth 19 points.
// The first 21 questions of the first part are the partial sitting's right answers (key letters cycle A to D).

const IMPORTED = 'The attempt file was imported.';
const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
const keyOf = (item: string) => {
  const module = item.slice(FORM.length + 1).replace(/-q\d+$/, '');
  return keysOf(module)[item].key as string;
};
const firstTwentyOne = (item: string) => item.includes('mcq-a') && Number(item.slice(-2)) <= 21 ? keyOf(item) : null;

async function open(page: Page, appUrl: string) {
  await routePlan(page);
  await page.goto(appUrl);
}

async function importAttempt(page: Page, json: string) {
  await page.locator('.Home__file').setInputFiles({ name: 'attempt.json', mimeType: 'application/json', buffer: Buffer.from(json) });
  await expect(page.getByRole('status').filter({ hasText: IMPORTED })).toBeVisible();
}

async function resume(page: Page, number = 1) {
  await resumeButton(page, TITLE, number).click();
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
}

/** Sit all four parts through the screens. `answer` gives the letter to pick for a keyed question, or null to skip it. */
async function sitThroughScreens(page: Page, answer: (item: string) => string | null) {
  await beginPlan(page, TITLE);
  const parts = [
    { module: 'mcq-a', count: 29 }, { module: 'mcq-b', count: 13 }, { module: 'frq-a', count: 2 }, { module: 'frq-b', count: 4 },
  ];
  for (const [index, { module, count }] of parts.entries()) {
    await startSection(page);
    for (let number = 1; number <= count; number++) {
      const item = `${FORM}-${module}-q${String(number).padStart(2, '0')}`;
      if (module.startsWith('mcq')) {
        const letter = answer(item);
        if (letter) await page.getByRole('radio', { name: `${letter} Placeholder ${letter}`, exact: true }).check();
      } else await page.getByRole('checkbox', { name: 'I have finished this question on paper' }).check();
      if (number < count) {
        await page.getByRole('button', { name: 'Next', exact: true }).click();
        await expect(page.locator(`.QuestionPane[data-item="${FORM}-${module}-q${String(number + 1).padStart(2, '0')}"]`)).toBeVisible();
      }
    }
    await endSection(page);
    if (index === 1) await page.getByRole('button', { name: 'Skip Break' }).click();
  }
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
}

const markTab = (page: Page) => page.getByRole('tab', { name: 'Mark written questions' });
const questionTab = (page: Page, part: number, question: number) =>
  page.getByRole('tab', { name: new RegExp(`^Section ${part}, question ${question}, `) });
const criterion = (page: Page, id: string) => page.locator(`[data-criterion="${id}"]`);
const decision = (page: Page, id: string, choice: 'Earned' | 'Not earned' | 'Unjudged') => criterion(page, id).getByRole('radio', { name: choice, exact: true });

const JUDGMENT = { 'Earned': 'earned', 'Not earned': 'not', 'Unjudged': 'unjudged' } as const;

/** Judge one criterion of the question whose tab is open, then wait for the sitting's own state (saved first) to show it. */
async function judge(page: Page, id: string, choice: 'Earned' | 'Not earned' | 'Unjudged') {
  await decision(page, id, choice).check();
  await expect(criterion(page, id)).toHaveAttribute('data-judgment', JUDGMENT[choice]);
}

/** Open each written question in turn and judge its criteria; `earned` names the criteria earned, all others are not. */
async function judgeAll(page: Page, earned: (question: string, criterion: string) => boolean, skip: (question: string, criterion: string) => boolean = () => false) {
  await markTab(page).click();
  for (const [index, question] of WRITTEN.entries()) {
    await questionTab(page, index < 2 ? 3 : 4, index < 2 ? index + 1 : index - 1).click();
    for (const [id] of question.criteria) if (!skip(question.id, id)) await judge(page, id, earned(question.id, id) ? 'Earned' : 'Not earned');
  }
}

const rows = (page: Page) => WRITTEN.map(question => figure(page, `frq-${question.id}`));
const rowTexts = (page: Page) => Promise.all(rows(page).map(row => row.innerText()));

test.describe('six rubrics and the practice composite', () => {
  test('all zero: nothing answered, nothing earned, 0.0% of the practice composite', async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('zero', () => null, judgedAll(0)));
    await resume(page);
    await expect(figure(page, 'keyed-correct')).toHaveText('0/42 correct');
    await expect(figure(page, 'rubric-points')).toHaveText('0/19 points');
    await expect(figure(page, 'composite')).toHaveText('0.0%');
    expect(await rowTexts(page)).toEqual(['0/4', '0/2', '0/3', '0/3', '0/4', '0/3']);
    await expect(page.getByRole('heading', { name: 'Practice composite (local estimate)' })).toBeVisible();
    await expect(page.locator('[data-results="plan"]')).toContainText('A local practice estimate, not an official score.');
    await shot('all-zero-complete');
  });

  test('all correct: every key and every criterion earned, 100.0%', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('all', (_, key) => key, judgedAll(1)));
    await resume(page);
    await expect(figure(page, 'keyed-correct')).toHaveText('42/42 correct');
    await expect(figure(page, 'rubric-points')).toHaveText('19/19 points');
    await expect(figure(page, 'composite')).toHaveText('100.0%');
    expect(await rowTexts(page)).toEqual(['4/4', '2/2', '3/3', '3/3', '4/4', '3/3']);
    await expect(figure(page, 'frq-total')).toHaveText('19/19');
    // Written points by subject: five questions name the subject and the last names none.
    await expect(figure(page, 'frq-subject-synthetic')).toHaveText('16/16');
    await expect(figure(page, 'frq-subjects-unclassified')).toHaveText('3/3');
  });

  test('partial: a whole sitting, judged one criterion at a time, withholds every total until the last (56.6%)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    await sitThroughScreens(page, firstTwentyOne);
    await expect(figure(page, 'keyed-correct')).toHaveText('21/42 correct');
    await expect(figure(page, 'composite-withheld')).toHaveText('Withheld until every criterion is judged');
    await expect(figure(page, 'rubric-scored')).toHaveText('0/16 criteria scored');
    await expect(figure(page, 'composite')).toHaveCount(0);
    await expect(figure(page, 'rubric-points')).toHaveCount(0);
    expect(await rowTexts(page)).toEqual(['0/3 judged', '0/2 judged', '0/3 judged', '0/2 judged', '0/4 judged', '0/2 judged']);
    await shot('partial-nothing-judged');

    // Earned: 2 of 4, 1 of 2, 3 of 3, 2 of 3, 2 of 4 and 2 of 3, which is 12 of 19.
    const earned: Record<string, string[]> = {
      [WRITTEN[0].id]: ['point-a', 'point-b'], [WRITTEN[1].id]: ['point-a'], [WRITTEN[2].id]: ['point-a', 'point-b', 'point-c'],
      [WRITTEN[3].id]: ['point-a'], [WRITTEN[4].id]: ['point-a', 'point-b'], [WRITTEN[5].id]: ['point-b'],
    };
    const last = WRITTEN[5];
    await judgeAll(page, (question, id) => earned[question].includes(id), (question, id) => question === last.id && id === 'point-b');
    await expect(markTab(page)).toHaveAttribute('aria-selected', 'true');
    await expect(figure(page, 'mark-progress')).toHaveText('15/16 criteria judged overall');
    await expect(figure(page, 'question-points')).toContainText('1/2 criteria judged for this question');
    await page.getByRole('tab', { name: 'Summary' }).click();
    // Each question that is fully judged shows its points; the one still open shows its progress, and no total shows.
    expect((await rowTexts(page)).slice(0, 5)).toEqual(['2/4', '1/2', '3/3', '2/3', '2/4']);
    expect(await rows(page)[5].innerText()).toBe('1/2 judged');
    await expect(figure(page, 'frq-total')).toHaveText('15/16 judged');
    await expect(figure(page, 'composite-withheld')).toBeVisible();
    await expect(figure(page, 'composite')).toHaveCount(0);
    await shot('partial-one-criterion-left');

    await markTab(page).click();
    await judge(page, 'point-b', 'Earned');
    await expect(figure(page, 'question-points')).toHaveText('Question points: 2/3');
    await expect(figure(page, 'mark-progress')).toContainText('16/16 criteria judged overall');
    await page.getByRole('link', { name: 'Back to the summary' }).click();
    await expect(page.getByRole('tab', { name: 'Summary' })).toBeFocused();
    await expect(figure(page, 'rubric-points')).toHaveText('12/19 points');
    // 50 × 21/42 + 50 × 12/19 = 25 + 31.578… = 56.578…
    await expect(figure(page, 'composite')).toHaveText('56.6%');
    await expect(figure(page, 'formula')).toHaveText('50% × 21/42 correct + 50% × 12/19 rubric points, as a share of the practice composite.');
    await expect(figure(page, 'composite-withheld')).toHaveCount(0);
    await shot('partial-complete');

    // A changed decision recomputes from exact points: 11/19 gives 25 + 28.947… = 53.947…
    await markTab(page).click();
    await questionTab(page, 4, 4).click();
    await judge(page, 'point-b', 'Not earned');
    await judge(page, 'point-a', 'Earned');
    await page.getByRole('link', { name: 'Back to the summary' }).click();
    await expect(figure(page, 'rubric-points')).toHaveText('11/19 points');
    await expect(figure(page, 'composite')).toHaveText('53.9%');
    // Clearing a decision makes it unjudged, not zero: the totals go back to withheld.
    await markTab(page).click();
    await questionTab(page, 4, 4).click();
    await judge(page, 'point-a', 'Unjudged');
    await page.getByRole('tab', { name: 'Summary' }).click();
    await expect(figure(page, 'composite-withheld')).toBeVisible();
    await expect(figure(page, 'composite')).toHaveCount(0);
  });

  test('a worked answer stays hidden until asked for, and each point shows what it rewards', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('worked', () => null));
    await resume(page);
    await markTab(page).click();
    await questionTab(page, 3, 1).click();
    await expect(criterion(page, 'point-c')).toContainText('2 points');
    await expect(criterion(page, 'point-c')).toContainText('Synthetic point C of frq-a-q01');
    await expect(criterion(page, 'point-a')).toContainText('1 point');
    await expect(page.getByText('You marked this question as completed on paper.')).toBeVisible();
    await expect(page.getByText('Synthetic worked answer for frq-a-q01')).toBeHidden();
    await page.getByRole('button', { name: 'Show worked answer' }).click();
    await expect(page.getByText('Synthetic worked answer for frq-a-q01')).toBeVisible();
    await page.getByRole('button', { name: 'Hide worked answer' }).click();
    await expect(page.getByText('Synthetic worked answer for frq-a-q01')).toBeHidden();
    // Subject feedback: the question names one, and the last written question names none.
    await expect(page.getByText('Subject: synthetic')).toBeVisible();
    await questionTab(page, 4, 4).click();
    await expect(page.locator('.PlanMark__subject')).toHaveText('No subject given');
  });
});

test('one print holds all six written questions with their rubrics and worked answers, for grading by hand', async ({ page, appUrl, shot }) => {
  await page.addInitScript(() => { window.print = () => { document.body.dataset.printed = document.title; }; });
  await open(page, appUrl);
  await importAttempt(page, finishedAttempt('graded', () => null, judgedAll(1)));
  await resume(page);
  await page.getByRole('button', { name: text.gradingPrintQuestions, exact: true }).click();
  await expect(page.locator('body')).toHaveAttribute('data-printed', 'practice-grading');
  const copy = page.locator('.GradingPrint');
  await expect(copy).toBeHidden();
  await page.emulateMedia({ media: 'print' });
  for (const element of await page.locator('body > :not(.GradingPrint):not(script)').all()) await expect(element).toBeHidden();
  const sheet = copy.locator('.GradingSheet');
  await expect(sheet).toContainText(TITLE);
  await expect(sheet).toContainText(text.gradingPaperPages);
  await expect(sheet.locator('tbody td:nth-of-type(1)')).toHaveText(WRITTEN.map(({ criteria }) => String(criteria.reduce((sum, [, points]) => sum + points, 0))));
  await expect(sheet.locator('tfoot td').first()).toHaveText('19');
  for (const { id, module, number, criteria } of WRITTEN) {
    const question = copy.locator(`[data-page="${id}"]`);
    await expect(question).toContainText(text.gradingPaperDone);
    await expect(question).toContainText(`Synthetic worked answer for ${id.slice(FORM.length + 1)}`);
    expect(await question.locator('[data-criterion]').evaluateAll(all => all.map(one => (one as HTMLElement).dataset.criterion))).toEqual(criteria.map(([name]) => name));
    const rubric = keysOf(module)[id].scoring.criteria as { id: string; text: string }[];
    await expect(question).toContainText(`Synthetic written question ${module.replace(`${FORM}-`, '')} number ${number}`);
    for (const rule of rubric) await expect(question.locator(`[data-criterion="${rule.id}"]`)).toContainText(rule.text);
  }
  // The judgments made on screen are not carried over: every box is blank, and nothing in the copy can be operated.
  await expect(copy.locator('.GradingCriterion__boxes li')).toHaveCount(32);
  await expect(copy.locator('input, button')).toHaveCount(0);
  await expect(copy).not.toContainText(/judged/i);
  await shot('grading-copy');
});

test.describe('judgments are part of the attempt', () => {
  test('leaving and reopening shows the same state, and another attempt of the form is never touched', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('one', (_, key) => key));
    await importAttempt(page, finishedAttempt('two', () => null));
    await resume(page, 1);
    await judgeAll(page, () => true, (question, id) => question === WRITTEN[5].id && id === 'point-b');
    await page.getByRole('tab', { name: 'Summary' }).click();
    await expect(figure(page, 'composite-withheld')).toBeVisible();
    const before = await savedAttempts(page);
    const decisionsOf = (attempts: Awaited<ReturnType<typeof savedAttempts>>, id: string) =>
      attempts.find(attempt => attempt.snapshot.id === id).snapshot.state.decisions;
    expect(Object.keys(decisionsOf(before, 'one'))).toHaveLength(6);
    expect(decisionsOf(before, 'two')).toEqual({});

    await backHome(page);
    await resume(page, 1);
    await expect(figure(page, 'composite-withheld')).toBeVisible();
    await expect(figure(page, 'rubric-scored')).toHaveText('15/16 criteria scored');
    await markTab(page).click();
    await expect(figure(page, 'mark-progress')).toHaveText('15/16 criteria judged overall');
    await questionTab(page, 4, 4).click();
    await expect(decision(page, 'point-a', 'Earned')).toBeChecked();
    await expect(decision(page, 'point-b', 'Unjudged')).toBeChecked();
    const after = await savedAttempts(page);
    expect(decisionsOf(after, 'one')).toEqual(decisionsOf(before, 'one'));
    expect(JSON.stringify(after.find(attempt => attempt.snapshot.id === 'two'))).toBe(JSON.stringify(before.find(attempt => attempt.snapshot.id === 'two')));

    // The other attempt starts with nothing judged, and judging there leaves the first as it was.
    await backHome(page);
    await resume(page, 2);
    await markTab(page).click();
    await expect(figure(page, 'mark-progress')).toHaveText('0/16 criteria judged overall');
    await judge(page, 'point-a', 'Not earned');
    const both = await savedAttempts(page);
    expect(decisionsOf(both, 'two')).toEqual({ [WRITTEN[0].id]: { 'point-a': 0 } });
    expect(decisionsOf(both, 'one')).toEqual(decisionsOf(before, 'one'));
  });

  test('exported with its judgments, imported elsewhere, and changed there without touching the original', async ({ page, appUrl, browser }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('carried', (_, key) => key, judgedAll(1)));
    await resume(page);
    await expect(figure(page, 'composite')).toHaveText('100.0%');
    const download = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Export', exact: true }).click();
    const exported = readFileSync(await (await download).path(), 'utf8');
    expect(JSON.parse(exported).snapshot.state.decisions).toEqual(judgedAll(1));

    const other = await browser.newContext({ baseURL: undefined });
    try {
      const copy = await other.newPage();
      await open(copy, appUrl);
      await importAttempt(copy, exported);
      await resume(copy);
      await expect(figure(copy, 'composite')).toHaveText('100.0%');
      await markTab(copy).click();
      await questionTab(copy, 4, 4).click();
      // The last written question is 3 points: point-b is worth 2, so 17/19 gives 50 + 50 × 17/19 = 94.7.
      await judge(copy, 'point-b', 'Not earned');
      await copy.getByRole('tab', { name: 'Summary' }).click();
      await expect(figure(copy, 'composite')).toHaveText('94.7%');
      expect((await savedAttempts(copy))[0].snapshot.state.decisions[WRITTEN[5].id]).toEqual({ 'point-a': 1, 'point-b': 0 });
    } finally { await other.close(); }
    expect((await savedAttempts(page))[0].snapshot.state.decisions[WRITTEN[5].id]).toEqual({ 'point-a': 1, 'point-b': 1 });
    await expect(figure(page, 'composite')).toHaveText('100.0%');
  });
});

test.describe('totals while a judgment is still being saved', () => {
  // The attempt store writes under the Web Lock `apcy:v2:attempts`, so a held lock leaves a judgment unsaved and
  // the sitting's own state unchanged. The summary must not go on showing totals the student has already changed.
  const hold = (page: Page) => page.evaluate(() => new Promise<void>(held => {
    void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(release => {
      window.addEventListener('release-plan-lock', () => release(), { once: true });
      held();
    }));
  }));
  const release = (page: Page) => page.evaluate(() => window.dispatchEvent(new Event('release-plan-lock')));

  test('a focused summary link hands focus to the marking heading when a delayed clear removes it', async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('held-focus', (_, key) => key, judgedAll(1)));
    await resume(page);
    await markTab(page).click();
    const selected = page.getByRole('tab', { name: /^Section 3, question 1/ });
    await selected.focus();
    await page.keyboard.press('Shift+Tab');
    const summary = page.getByRole('link', { name: text.planMarkSummary });
    await expect(summary).toBeFocused();
    const heading = page.getByRole('heading', { name: text.planMarkQuestions, exact: true });
    await hold(page);
    try {
      // Keep the link focused as the clear starts. This base hides the link on the first saving render.
      await decision(page, 'point-a', 'Unjudged').evaluate(radio => (radio as HTMLInputElement).click());
      await expect(figure(page, 'saving')).toHaveText(text.planResultsPending);
      await expect(summary).toHaveCount(0);
      await expect(heading).toBeFocused();
      expect((await savedAttempts(page))[0].snapshot.state.decisions[WRITTEN[0].id]['point-a']).toBe(1);
      await shot('held-clear-focus', 'viewport');
    } finally {
      await release(page);
    }
    await expect(figure(page, 'saving')).toHaveText('15/16 criteria judged overall.');
    await expect(heading).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(selected).toBeFocused();
  });

  for (const [name, choice, after] of [
    ['clearing an earned decision', 'Unjudged', 'withheld'],
    ['changing an earned decision to not earned', 'Not earned', '97.4%'],
  ] as const) {
    test(`${name} hides the totals at once, and shows only what the session accepted once the save lands`, async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await importAttempt(page, finishedAttempt('held', (_, key) => key, judgedAll(1)));
      await resume(page);
      await expect(figure(page, 'composite')).toHaveText('100.0%');
      await markTab(page).click();
      await hold(page);
      try {
        // A click, not `check()`: the radio does not change until the save is accepted, which `check()` would wait for.
        await decision(page, 'point-a', choice).click();
        // Staying on Mark: the radio shows the choice, and nothing the session has not accepted is claimed beside it.
        const results = page.locator('[data-results="plan"]');
        const saving = page.getByRole('status').filter({ hasText: text.planResultsPending });
        const noClaims = async () => {
          await expect(figure(page, 'question-points')).toHaveText(text.planMarkSavingFigure);
          await expect(figure(page, 'mark-progress')).toHaveText(text.planMarkSavingFigure);
          await expect(results).not.toContainText(text.planMarkDone);
          await expect(results).not.toContainText(text.planMarkSummary);
          await expect(results).not.toContainText(/\d+\/\d+ criteria judged/);
          await expect(results).not.toContainText(/Question points: \d/);
          await expect(page.getByRole('tab', { name: /^Section \d, question \d$/ })).toHaveCount(6);
          await expect(saving).toBeVisible();
          expect(await results.ariaSnapshot()).toContain(text.planResultsPending);
        };
        await expect(decision(page, 'point-a', choice)).toBeChecked();
        await noClaims();
        await shot(`pending-mark-${choice === 'Unjudged' ? 'clear' : 'change'}`);
        await page.getByRole('tab', { name: 'Summary' }).click();
        await expect(saving).toBeVisible();
        await expect(figure(page, 'summary-pending')).toHaveText(text.planResultsPending);
        for (const name of ['composite', 'composite-withheld', 'rubric-points', 'keyed-correct']) await expect(figure(page, name)).toHaveCount(0);
        await expect(page.locator('[data-results="plan"]')).not.toContainText('100.0%');
        await shot(`pending-summary-${choice === 'Unjudged' ? 'clear' : 'change'}`);
        // Nothing has been saved while the lock is held.
        expect((await savedAttempts(page))[0].snapshot.state.decisions[WRITTEN[0].id]['point-a']).toBe(1);
        // Back on Mark the contradiction has not come back either.
        await markTab(page).click();
        await noClaims();
      } finally {
        await release(page);
      }
      await expect(figure(page, 'summary-pending')).toHaveCount(0);
      // Accepted: the one live region says where the marking stands, where it said it was saving.
      await expect(figure(page, 'saving')).toHaveText(choice === 'Unjudged' ? '15/16 criteria judged overall.' : '16/16 criteria judged overall. Every criterion is judged.');
      await page.getByRole('tab', { name: 'Summary' }).click();
      if (after === 'withheld') await expect(figure(page, 'composite-withheld')).toBeVisible();
      else await expect(figure(page, 'composite')).toHaveText(after);
      const saved = (await savedAttempts(page))[0].snapshot.state.decisions['fx-bc-score-frq-a-q01'];
      expect(saved['point-a']).toBe(choice === 'Unjudged' ? undefined : 0);
    });
  }
});

test.describe('the live region says where the marking stands once a judgment is saved', () => {
  const COMPLETE = '16/16 criteria judged overall. Every criterion is judged.';
  const oneLeft = () => {
    const decisions = judgedAll(1);
    delete decisions[WRITTEN[5].id]['point-b'];
    return decisions;
  };
  const status = (page: Page) => figure(page, 'saving');

  test('the final judgment announces completion in the one status region, which was empty before', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('last', (_, key) => key, oneLeft()));
    await resume(page);
    await markTab(page).click();
    await questionTab(page, 4, 4).click();
    await expect(status(page)).toHaveText('');
    await expect(status(page)).toHaveAttribute('role', 'status');
    await judge(page, 'point-b', 'Earned');
    await expect(status(page)).toHaveText(COMPLETE);
    // It is the region's text, not a second live region: the figures beside it do not announce.
    await expect(page.getByRole('status').filter({ hasText: COMPLETE })).toHaveCount(1);
    await expect(figure(page, 'mark-progress')).toHaveText(`16/16 criteria judged overall Every criterion is judged.`);
  });

  test('a judgment that leaves criteria unjudged announces the count and not completion', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('some', (_, key) => key, judgedAll(1)));
    await resume(page);
    await markTab(page).click();
    await judge(page, 'point-a', 'Unjudged');
    await expect(status(page)).toHaveText('15/16 criteria judged overall.');
  });
});

test.describe('keyboard and layout', () => {
  test('focus order: heading, the two views, the question tabs, then each criterion group in order, and nothing is trapped', async ({ page, appUrl }) => {
    await open(page, appUrl);
    await importAttempt(page, finishedAttempt('keys', () => null));
    await resume(page);
    const focused = () => page.evaluate(() => {
      const element = document.activeElement as HTMLElement;
      return element.getAttribute('role') === 'radio' || element instanceof HTMLInputElement
        ? `${(element as HTMLInputElement).value}@${element.closest('[data-criterion]')?.getAttribute('data-criterion')}`
        : element.getAttribute('aria-label') ?? element.textContent!.trim().slice(0, 40);
    });
    // The results load after the heading takes focus; wait for them, as a person reading the heading would.
    await expect(page.getByRole('tab', { name: 'Summary' })).toBeVisible();
    // The page's actions come first, in its header, as on the legacy results page.
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Export', exact: true })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Back to Home', exact: true })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: text.gradingPrintQuestions, exact: true })).toBeFocused();
    await page.keyboard.press('Tab');
    expect(await focused()).toBe('Summary');
    await page.keyboard.press('ArrowRight');
    await expect(markTab(page)).toBeFocused();
    await expect(markTab(page)).toHaveAttribute('aria-selected', 'true');
    // The tabs of the questions are one Tab stop, and arrow keys move among them.
    await page.keyboard.press('Tab');
    expect(await focused()).toMatch(/^Section 3, question 1, 0 of 3 criteria judged$/);
    await page.keyboard.press('ArrowRight');
    expect(await focused()).toMatch(/^Section 3, question 2/);
    await page.keyboard.press('ArrowLeft');
    // Next: the prompt's disclosure of nothing, then each criterion group is one stop and arrows choose within it.
    await page.keyboard.press('Tab');
    expect(await focused()).toBe('unjudged@point-a');
    await page.keyboard.press('ArrowLeft');
    expect(await focused()).toBe('not@point-a');
    await expect(decision(page, 'point-a', 'Not earned')).toBeChecked();
    await page.keyboard.press('ArrowLeft');
    expect(await focused()).toBe('earned@point-a');
    await expect(decision(page, 'point-a', 'Earned')).toBeChecked();
    await page.keyboard.press('Tab');
    expect(await focused()).toBe('unjudged@point-b');
    await page.keyboard.press('Tab');
    expect(await focused()).toBe('unjudged@point-c');
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Show worked answer' })).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(page.getByText('Synthetic worked answer for frq-a-q01')).toBeVisible();
    // Nothing traps focus: Tab moves on from the worked answer's control.
    const worked = page.getByRole('button', { name: /worked answer$/ });
    await expect(worked).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(worked).not.toBeFocused();
    // The judgment made by keyboard was saved.
    expect((await savedAttempts(page))[0].snapshot.state.decisions).toEqual({ [WRITTEN[0].id]: { 'point-a': 1 } });
  });

  for (const view of [
    { name: '1280', viewport: { width: 1280, height: 800 }, scale: 1 },
    { name: '320', viewport: { width: 320, height: 640 }, scale: 1 },
    // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport and doubling its density.
    { name: '200-zoom', viewport: { width: 640, height: 384 }, scale: 2 },
  ]) {
    test.describe(`at ${view.name}`, () => {
      test.use({ viewport: view.viewport, deviceScaleFactor: view.scale });

      test('results and marking fit the window without losing an active control', async ({ page, appUrl, shot }) => {
        await open(page, appUrl);
        await importAttempt(page, finishedAttempt('layout', firstTwentyOne, {
          [WRITTEN[0].id]: { 'point-a': 1, 'point-b': 1, 'point-c': 0 }, [WRITTEN[1].id]: { 'point-a': 1 },
        }));
        await resume(page);
        const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
        expect(await overflow()).toBeLessThanOrEqual(0);
        await expect(figure(page, 'composite-withheld')).toBeVisible();
        await shot(`summary-partial-${view.name}`);
        await markTab(page).click();
        await questionTab(page, 3, 2).click();
        const active = decision(page, 'point-b', 'Earned');
        await active.scrollIntoViewIfNeeded();
        await expect(active).toBeInViewport();
        await active.check();
        await expect(figure(page, 'question-points')).toHaveText('Question points: 2/2');
        expect(await overflow()).toBeLessThanOrEqual(0);
        await shot(`marking-${view.name}`);
        // Every criterion's three choices stay inside the window's width.
        for (const choice of ['Earned', 'Not earned', 'Unjudged'] as const) {
          const box = await criterion(page, 'point-a').getByText(choice, { exact: true }).boundingBox();
          expect(box!.x).toBeGreaterThanOrEqual(0);
          expect(box!.x + box!.width).toBeLessThanOrEqual(view.viewport.width);
        }
        // Finish the judging so the complete summary can be seen in the same window.
        for (const [index, question] of WRITTEN.entries()) {
          await questionTab(page, index < 2 ? 3 : 4, index < 2 ? index + 1 : index - 1).click();
          for (const [id] of question.criteria) {
            if (!await decision(page, id, 'Earned').isChecked() && !await decision(page, id, 'Not earned').isChecked()) await decision(page, id, 'Earned').check();
          }
        }
        await page.getByRole('tab', { name: 'Summary' }).click();
        await expect(figure(page, 'composite')).toBeVisible();
        expect(await overflow()).toBeLessThanOrEqual(0);
        await shot(`summary-complete-${view.name}`);
      });
    });
  }
});

test('an unfinished written question has no marking view: results open only when the sitting is over', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await expect(page.getByRole('tab', { name: 'Mark written questions' })).toHaveCount(0);
  expect((await savedAttempts(page))[0].snapshot.state.decisions).toEqual({});
});

test.describe('the legacy 70/30 sitting is unchanged by the shared results work', () => {
  // The Cybersecurity form fx-full, scripted by the real engine as in results.spec.ts: B, C, blank, B, D, A over 60 questions
  // is 40 right, and nine of its 14 criteria are earned: 70 × 40/60 + 30 × 9/14 = 65.95 (1385/21 percent, rounded half up).
  const ID = 'e2e-legacy-70-30';
  const answers: Command[] = [...'BC-BDA'.repeat(10)].flatMap((option, index) =>
    option === '-' ? [] : [{ type: 'selectOption', question: index + 1, option: option as OptionId } as Command]);

  test('its composite, its three views and its self-scoring work as before, with no BC results view beside them', async ({ page, appUrl }) => {
    const record = finishedRecord({ id: ID, decisions: [...Array(9).fill(1), ...Array(5).fill(0)] as (0 | 1)[], section1: answers, minutes: [34, 21] });
    const criteria = Object.keys(record.attempt!.decisions);
    expect(criteria).toHaveLength(14);
    await seedRecords(page, { [ID]: record });
    await page.goto(appUrl);
    await attemptRow(page, ID).getByRole('button', { name: new RegExp(`^${text.results}, .*attempt ID ${ID}$`) }).click();
    await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeFocused();
    await expect(page.getByRole('tab').evaluateAll(tabs => tabs.map(tab => tab.textContent))).resolves.toEqual(
      [text.resultsTabSummary, text.resultsTabReview, text.resultsTabScoring]);
    await expect(figure(page, 'mcq-correct')).toHaveText('40/60 correct');
    await expect(figure(page, 'frq-points')).toHaveText('9/14 points');
    await expect(figure(page, 'composite')).toHaveText('65.95%');
    await expect(figure(page, 'formula')).toHaveText('70 × 40/60 + 30 × 9/14: Section I weighs 70% and Section II 30%.');
    // The BC practice composite, its written-question tables and its marking view are not part of this form.
    await expect(page.locator('[data-results="plan"]')).toHaveCount(0);
    await expect(page.getByText(text.summaryPracticeComposite)).toHaveCount(0);
    await expect(page.getByRole('tab', { name: text.planResultsTabMark })).toHaveCount(0);
    await expect(page.locator('[data-card="composite"]')).toHaveCount(1);
    await expect(page.locator('[data-table="frq"]')).toHaveCount(0);
    // Clearing the last judgment withholds points and composite, and judging it again moves 9/14 to 10/14 and 68.10%.
    await page.getByRole('tab', { name: text.resultsTabScoring }).click();
    await page.getByRole('tab', { name: /^Part E,/ }).click();
    const last = criteria[13];
    const choice = (label: string) => page.locator(`[data-criterion="${last}"]`).getByRole('radio', { name: label, exact: true });
    await choice(text.scoringUnscored).click();
    await expect.poll(async () => Object.keys((await storedRecord(page, ID))?.attempt?.decisions ?? {})).toHaveLength(13);
    await choice(text.scoringEarned).click();
    await expect.poll(async () => (await storedRecord(page, ID))?.attempt?.decisions[last]).toBe(1);
    await page.getByRole('tab', { name: text.resultsTabSummary }).click();
    await expect(figure(page, 'frq-points')).toHaveText('10/14 points');
    await expect(figure(page, 'composite')).toHaveText('68.10%');
  });
});
