import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import {
  BREAK_MS, CRITERIA, FULL, I_MS, II_MS, KEY, LETTERS, MINUTE, PARTS, TOTAL, afterEffects, annotateText, answer, answerRange, boxText,
  chord, clockText, deadlineOf, dragAcross, endEarly, observe, onlyAttemptId, openHome, openResultsFromHome, pageNow, partsReview,
  plain, reviewByMenu, runOutSection, saved, selfScore, setUp, startSectionI, typeAtEnd, ui, useStandardKeys, watchPage,
  type AnswerMethod, type SetupChoice, type Shot,
} from './support/flow.ts';
import { EPOCH, attemptRow, resumeFromHome } from './support/sitting.ts';
import { displayComposite, type OptionId, type Results, type Snapshot } from '../src/engine/index.ts';
import { formatDuration } from '../src/screens/results/model.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The whole-sitting scenarios of #97 (B4.2) on `fx-full`, driven through the built app's own screens from Home and
 * Setup to Results with mouse and keyboard, offline: the network guard of fixtures.ts fails a test on any request
 * outside the static server. ADR 0002 section 7 (R20): they run in chromium-http and webkit-http, never from file://.
 * Every scenario also asserts that no console error was logged and that the main frame never left the app entry.
 */
const VIEW = { width: 1366, height: 768 } as const;
test.use({ deviceScaleFactor: 1, viewport: VIEW, timezoneId: 'UTC', locale: 'en-US', acceptDownloads: true });

/** The scripted pattern of scenario 1: the key, except every fourth question takes the next letter (wrong). */
const planned = (n: number): OptionId => n % 4 === 0 ? LETTERS[(LETTERS.indexOf(KEY.get(n)!) + 1) % 4] : KEY.get(n)!;
const CORRECT = Array.from({ length: TOTAL }, (_, i) => i + 1).filter(n => planned(n) === KEY.get(n)).length;
const methodFor = (n: number): AnswerMethod => (['keys', 'mouse', 'chord'] as const)[n % 3];
const MARKED = [3, 17, 28, 41, 59];
const STRUCK = [5, 12, 24, 36, 50];
/** A letter that is neither the planned answer nor the key, so striking it never clears the answer (E02). */
const strikeFor = (n: number): OptionId => LETTERS.find(letter => letter !== planned(n) && letter !== KEY.get(n))!;
const EARNED = 10;

test.describe('scenario 1: a full standard sitting', () => {
  test('setup, 60 answers, marks, strikes and notes, time-up, skipped break, five formatted parts, time-up, results, self-scoring and review', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(300_000);
    const watch = watchPage(page, appUrl, fixtureShot);
    const shot = watch.shot;
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await shot('01-home', 'viewport');
    await setUp(page, { name: 'Robin Full' }, 'fx-full', name => shot(`01-${name}`, 'viewport'));
    await shot('01-section-i-intro', 'viewport');
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    const startI = (await saved(page, id)).attempt!.sections.I.timer;
    expect(startI.mode).toBe('deadline');
    const deadlineI = (startI as { deadline: number }).deadline;
    await expect(u.name).toHaveText('Robin Full');
    await expect(u.title).toHaveText(text.sectionI);
    await shot('01-question-1', 'viewport');

    await test.step('answer all 60 by mouse and keyboard, mark five, strike five, annotate two, visit the tools', async () => {
      for (let n = 1; n <= TOTAL; n += 1) {
        await expect(u.pane).toHaveAttribute('data-question', String(n));
        if (STRUCK.includes(n)) {
          const letter = strikeFor(n);
          if (n % 2) {
            await u.eliminator.click();
            await expect(u.eliminator).toHaveAttribute('aria-pressed', 'true');
            await u.strike(letter).click();
          } else {
            // The per-choice chord turns the mode on and strikes in one press (DEC-36).
            await chord(page, `eliminate${letter}` as 'eliminateA');
          }
          await expect(u.choice(letter)).toHaveClass(/Choice--eliminated/);
          if (n === 5) await shot('01-eliminated', 'viewport');
          await u.eliminator.click();
          await expect(u.eliminator).toHaveAttribute('aria-pressed', 'false');
        }
        if (n === 1) {
          await annotateText(page, page.locator('[data-apcy-scope="q1-stem"]'), 'Stem note one', 'button');
          await expect(page.locator('[data-apcy-mark~="1"]').first()).toBeVisible();
          await shot('01-annotated-stem', 'viewport');
        }
        if (n === 10) {
          await annotateText(page, page.locator('.StimulusColumn [data-apcy-scope]').first(), 'Set note two', 'chord');
          await shot('01-split-annotated', 'viewport');
        }
        await answer(page, planned(n), methodFor(n));
        if (MARKED.includes(n)) {
          if (n === 3 || n === 59) await u.mark.click();
          else if (n === 17) await chord(page, 'mark');
          else if (n === 28) await chord(page, 'mark', 1);
          else {
            // Ten navigations remount the question screen ten times; one press of the chord must still act once.
            for (let step = 0; step < 5; step += 1) await chord(page, 'back');
            await expect(u.pane).toHaveAttribute('data-question', String(n - 5));
            for (let step = 0; step < 5; step += 1) await chord(page, 'next');
            await expect(u.pane).toHaveAttribute('data-question', String(n));
            await chord(page, 'mark');
          }
          await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
          if (n === 3) await shot('01-marked', 'viewport');
        }
        if (n === 30) {
          await u.directionsButton.click();
          await expect(u.directions).toBeVisible();
          await shot('01-directions', 'viewport');
          await chord(page, 'directions');
          await expect(u.directions).toHaveCount(0);
        }
        if (n === 35) {
          await u.more.click();
          await expect(u.menu).toBeVisible();
          await shot('01-more-menu', 'viewport');
          await u.row(text.moreHelp).click();
          await expect(page.getByRole('dialog', { name: text.helpTitle })).toBeVisible();
          await shot('01-help', 'viewport');
          await page.getByRole('dialog', { name: text.helpTitle }).getByRole('button', { name: text.close }).first().click();
          await expect(u.dialog).toHaveCount(0);
          // DEC-17: closing a view opened from the menu returns focus to More.
          await expect(u.more).toBeFocused();
          await u.more.click();
          await expect(u.menu).toBeVisible();
          await expect(u.row(text.moreHelp)).toBeFocused();
          await page.keyboard.press('Escape');
          await expect(u.menu).toHaveCount(0);
        }
        if (n === 45) {
          // An unscheduled break covers the screen with the clock running, then returns to the same question.
          await u.more.click();
          await u.row(text.moreUnscheduledBreak).click();
          const confirm = page.getByRole('dialog', { name: text.ubkTitle });
          await confirm.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
          await shot('01-unscheduled-break-dialog', 'viewport');
          await confirm.getByRole('button', { name: text.ubkConfirm }).click();
          await expect(page.locator('.UnscheduledBreak')).toBeVisible();
          await shot('01-unscheduled-break', 'viewport');
          await page.getByRole('button', { name: text.breakResume, exact: true }).click();
          await expect(page.locator('.UnscheduledBreak')).toHaveCount(0);
          await expect(u.pane).toHaveAttribute('data-question', String(n));
          await expect(u.choice(planned(n))).toHaveAttribute('aria-checked', 'true');
        }
        if (n === 20 || n === 44) {
          // The question menu by its pill (20) or its chord (44); the next question by its cell.
          if (n === 20) await u.pill.click();
          else await chord(page, 'questionMenu');
          await expect(u.navigator).toBeVisible();
          if (n === 20) await shot('01-navigator', 'viewport');
          await u.cell(n).click();
        } else if (n === TOTAL) {
          await u.next.click();
        } else if (n % 2) {
          await u.next.click();
        } else {
          await chord(page, 'next');
        }
      }
    });

    await test.step('the review page shows 60 answered and five marked', async () => {
      await expect(u.review).toBeVisible();
      await expect(u.reviewCells).toHaveCount(TOTAL);
      await expect(page.locator('.ReviewCard .QuestionCell--answered')).toHaveCount(TOTAL);
      await expect(page.locator('.ReviewCard .QuestionCell--marked')).toHaveCount(MARKED.length);
      await shot('01-review-page', 'viewport');
      const record = await saved(page, id);
      expect(record.phase).toEqual({ kind: 'review', section: 'I' });
      for (let n = 1; n <= TOTAL; n += 1) {
        expect(record.attempt!.questions[n], `question ${n}`).toEqual({
          selected: planned(n), marked: MARKED.includes(n), eliminated: STRUCK.includes(n) ? [strikeFor(n)] : [],
        });
      }
      expect(Object.keys(record.attempt!.annotations)).toHaveLength(2);
    });

    let pressed = 0;
    await test.step('Section I runs out on the review page; the break starts at 10:00 and Skip Break opens Section II with its full time', async () => {
      await runOutSection(page, deadlineI, 'I', () => shot('01-section-i-0-03', 'viewport'), () => shot('01-time-up-section-i', 'viewport'));
      await expect(u.breakScreen).toBeVisible();
      await expect(u.breakDigits).toHaveText(clockText(BREAK_MS / 1000));
      await expect(u.skip).toBeVisible();
      await shot('01-break', 'viewport');
      const onBreak = await saved(page, id);
      expect(onBreak.phase).toEqual({ kind: 'break', ended: false });
      expect(onBreak.attempt!.sections.I.endedBy).toBe('timeUp');
      expect(onBreak.attempt!.break.deadline).toBe(deadlineI + BREAK_MS);
      await page.clock.runFor(4_000);
      await expect(u.breakDigits).toHaveText(clockText(BREAK_MS / 1000 - 4));
      pressed = await pageNow(page);
      await u.skip.click();
      await expect(u.workspace).toBeVisible();
      await expect(u.title).toHaveText(text.sectionII);
      await expect(u.timer).toHaveText(clockText(II_MS / 1000));
      await page.clock.runFor(100);
      const started = await saved(page, id);
      expect(started.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
      expect(started.attempt!.sections.II.timer).toEqual({ mode: 'deadline', deadline: pressed + II_MS });
      expect(started.attempt!.break.skipped).toBe(true);
      await shot('01-section-ii-start', 'viewport');
      await page.clock.resume();
    });

    const expected: Record<string, string> = {};
    await test.step('part A takes bold text, and no tool or shortcut takes the typing away', async () => {
      await typeAtEnd(page, 'A', 'The log shows ');
      await u.tool('A', 'bold').click();
      await page.keyboard.type('five failed logins');
      await u.tool('A', 'bold').click();
      await page.keyboard.type(' from one host.');
      expected.A = 'The log shows five failed logins from one host.';
      await expect.poll(() => boxText(page, 'A')).toBe(expected.A);
      await shot('01-part-a-bold', 'viewport');
      const tools: [string, () => Promise<void>][] = [
        ['the parts menu', async () => { await u.pill.click(); await expect(u.navigator).toBeVisible(); await shot('01-parts-menu', 'viewport'); await u.pill.click(); await expect(u.navigator).toHaveCount(0); }],
        ['directions', async () => { await u.directionsButton.click(); await expect(u.directions).toBeVisible(); await u.directionsButton.click(); await expect(u.directions).toHaveCount(0); }],
        ['the More menu', async () => {
          await u.more.click(); await expect(u.row(text.moreHelp)).toBeFocused();
          await page.keyboard.press('Escape'); await expect(u.menu).toHaveCount(0);
        }],
        ['help', async () => {
          await u.more.click(); await u.row(text.moreHelp).click();
          const help = page.getByRole('dialog', { name: text.helpTitle });
          await expect(help).toBeVisible(); await help.getByRole('button', { name: text.close }).first().click(); await expect(help).toHaveCount(0);
        }],
        ['the shortcut list', async () => {
          await u.more.click(); await u.row(text.moreShortcuts).click();
          const list = page.getByRole('dialog', { name: text.shortcutsTitle });
          await expect(list).toBeVisible(); await page.keyboard.press('Escape'); await expect(list).toHaveCount(0);
        }],
        ['the unscheduled break dialog', async () => {
          await u.more.click(); await u.row(text.moreUnscheduledBreak).click();
          await expect(u.dialog).toBeVisible(); await page.keyboard.press('Escape'); await expect(u.dialog).toHaveCount(0);
        }],
        ['annotate with nothing selected', async () => { await u.annotate.click(); await expect(u.sheet).toHaveCount(0); }],
      ];
      for (const [index, [name, visit]] of tools.entries()) {
        await visit();
        const word = ` w${index + 1}`;
        await typeAtEnd(page, 'A', word);
        expected.A += word;
        await expect.poll(() => boxText(page, 'A'), `typing after ${name}`).toBe(expected.A);
      }
      // The timer chord acts while typing and leaves the caret in the box: the next keys still land there.
      await chord(page, 'timer');
      await expect(page.locator('.Timer__hidden')).toBeVisible();
      await page.keyboard.type(' w8');
      await chord(page, 'timer');
      await expect(u.timer).toBeVisible();
      await page.keyboard.type(' w9');
      expected.A += ' w8 w9';
      await expect.poll(() => boxText(page, 'A'), 'typing around the timer chord').toBe(expected.A);
      // Chords that do not act from a typing field (sitting-keys FIELD_ACTIONS) open nothing and take no text.
      for (const id of ['shortcuts', 'help', 'directions', 'annotate', 'lineReader'] as const) {
        await chord(page, id);
        await expect(u.dialog, `${id} from the box`).toHaveCount(0);
        await expect(u.directions).toHaveCount(0);
        await expect(u.box('A'), `${id} keeps the caret in the box`).toBeFocused();
        await page.keyboard.type(` ${id}`);
        expected.A += ` ${id}`;
        await expect.poll(() => boxText(page, 'A'), `typing after the ${id} chord`).toBe(expected.A);
      }
    });

    await test.step('parts B to E with italic, underline, superscript and indent', async () => {
      await u.next.click();
      await expect(u.box('B')).toBeFocused();
      await page.keyboard.type('(i) ');
      await chord(page, 'italic');
      await page.keyboard.type('Rate limiting');
      await chord(page, 'italic');
      await page.keyboard.type(' slows guessing.');
      await page.keyboard.press('Enter');
      await page.keyboard.type('(ii) ');
      await chord(page, 'underline');
      await page.keyboard.type('Lockout');
      await chord(page, 'underline');
      await page.keyboard.type(' stops it.');
      expected.B = '(i) Rate limiting slows guessing.\n(ii) Lockout stops it.';
      await u.next.click();
      await expect(u.box('C')).toBeFocused();
      await page.keyboard.type('Use 2');
      await u.tool('C', 'superscript').click();
      await page.keyboard.type('10');
      await u.tool('C', 'superscript').click();
      await page.keyboard.type(' keys.');
      expected.C = 'Use 210 keys.';
      await u.next.click();
      await expect(u.box('D')).toBeFocused();
      await u.tool('D', 'indent').click();
      await page.keyboard.type('Block port 23 at the firewall.');
      expected.D = 'Block port 23 at the firewall.';
      await u.next.click();
      await expect(u.box('E')).toBeFocused();
      await page.keyboard.type('Deny all inbound by default.');
      expected.E = 'Deny all inbound by default.';
      for (const part of PARTS) await expect.poll(() => boxText(page, part), `part ${part}`).toBe(expected[part]);
      await shot('01-part-e', 'viewport');
      await u.next.click();
      await expect(u.review).toHaveClass(/ReviewPage--parts/);
      await expect(page.locator('.ReviewCard .QuestionCell--answered')).toHaveCount(PARTS.length);
      await shot('01-section-ii-review', 'viewport');
      await u.back.click();
      await expect(u.box('E')).toBeFocused();
    });

    await test.step('Section II runs out while typing in part E; the last words are kept and the closing view appears', async () => {
      const deadlineII = pressed + II_MS;
      await runOutSection(page, deadlineII, 'II', async () => {
        await typeAtEnd(page, 'E', ' Last words.');
        expected.E += ' Last words.';
        await shot('01-section-ii-0-03', 'viewport');
      }, () => shot('01-time-up-section-ii', 'viewport'));
      await expect(u.completion).toBeVisible();
      await expect(u.completionStatus).toHaveText(text.completionSaved);
      await shot('01-completion', 'viewport');
      const finished = await saved(page, id);
      expect(finished.phase).toEqual({ kind: 'finished' });
      expect(finished.attempt!.sections.II.endedBy).toBe('timeUp');
      for (const part of PARTS) expect(plain(finished.attempt!.responses[part]), `stored part ${part}`).toBe(expected[part]);
      const marks = (part: string) => finished.attempt!.responses[part].paragraphs.flatMap(p => p.runs.flatMap(run => run.marks));
      expect(marks('A')).toContain('bold');
      expect(marks('B')).toEqual(expect.arrayContaining(['italic', 'underline']));
      expect(marks('C')).toContain('superscript');
      expect(finished.attempt!.responses.D.paragraphs[0].indent).toBeGreaterThan(0);
      await page.clock.resume();
    });

    await test.step('Return to Homepage, then Results: the MCQ score of the pattern, then self-scoring gives its total and composite', async () => {
      await u.returnHome.click();
      await expect(u.home).toBeVisible();
      await expect(attemptRow(page, id)).toBeVisible();
      await shot('01-home-finished', 'viewport');
      await openResultsFromHome(page, id);
      expect(CORRECT).toBe(45);
      await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: CORRECT, total: TOTAL }));
      await expect(u.figure('mcq-blank')).toHaveText(t('summaryBlank', { count: 0 }));
      await expect(u.figure('time-I')).toContainText(text.summaryTimeUp);
      await shot('01-results-summary', 'viewport');
      await selfScore(page, EARNED, name => shot(`01-${name}`, 'viewport'));
      await shot('01-scoring-complete', 'viewport');
      await u.tab(text.resultsTabSummary).click();
      expect(CRITERIA).toHaveLength(14);
      const composite = displayComposite({ fraction: { numerator: 70 * CORRECT * 14 + 30 * EARNED * TOTAL, denominator: TOTAL * 14 } } as Results);
      expect(composite).toBe('73.93');
      await expect(u.figure('frq-points')).toHaveText(t('summaryPoints', { points: EARNED, total: CRITERIA.length }));
      await expect(u.figure('composite')).toHaveText(t('summaryCompositeValue', { value: composite! }));
      await shot('01-results-complete', 'viewport');
      await expect.poll(async () => Object.values((await saved(page, id)).attempt!.decisions).filter(value => value === 1).length).toBe(EARNED);
    });

    await test.step('question review: a wrong answer, its key, and the saved note', async () => {
      await u.tab(text.resultsTabReview).click();
      await page.locator('.ReviewList__item', { hasText: /^4$/ }).click();
      const question = page.locator('.ReviewQuestion');
      await expect(question).toHaveAttribute('data-question', '4');
      await expect(question).toContainText(t('reviewYourAnswer', { answer: planned(4) }));
      await expect(question).toContainText(t('reviewKey', { key: KEY.get(4)! }));
      await shot('01-question-review-4', 'viewport');
      await page.locator('.ReviewList__item', { hasText: /^1$/ }).click();
      await expect(question).toHaveAttribute('data-question', '1');
      await expect(question).toContainText('Stem note one');
      await page.getByRole('button', { name: text.resultsHome }).click();
      await expect(u.home).toBeVisible();
    });
    watch.expectClean();
  });
});

/** Clock, standard keys, Home, Setup and Start: Section I is open on question 1. */
async function begin(page: Page, appUrl: string, fixtureShot: Shot, choice: SetupChoice) {
  const watch = watchPage(page, appUrl, fixtureShot);
  await useStandardKeys(page);
  await page.clock.install({ time: EPOCH });
  await openHome(page, appUrl);
  await setUp(page, choice);
  await startSectionI(page);
  return { watch, shot: watch.shot, u: ui(page) };
}

/** From Completion: Return to Homepage, then Results for the attempt. */
async function homeThenResults(page: Page, id: string) {
  const u = ui(page);
  await u.returnHome.click();
  await expect(u.home).toBeVisible();
  await openResultsFromHome(page, id);
}

/** The instant just before `deadline` that leaves `seconds` and a half on the clock, so 100 ms either way shows the same digits. */
const halfBefore = (deadline: number, seconds: number) => deadline - seconds * 1000 - 500;

test.describe('scenario 2: a break waited out', () => {
  test('the countdown reaches 0:00, Skip Break gives way to Resume Testing Now, and Section II starts only when it is pressed', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: 'Robin Wait' });
    const id = await onlyAttemptId(page);
    await answerRange(page, 1, 3);
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await expect(u.breakScreen).toBeVisible();
    const breakEnd = (await saved(page, id)).attempt!.break.deadline!;
    await page.clock.pauseAt(halfBefore(breakEnd, 2));
    await observe(page, halfBefore(breakEnd, 2));
    await expect(u.breakDigits).toHaveText('0:03');
    await expect(u.skip).toBeVisible();
    await shot('02-break-0-03', 'viewport');
    await page.clock.runFor(3_000);
    await expect(u.breakDigits).toHaveText('0:00');
    await expect(u.resumeTesting).toBeVisible();
    await expect(u.skip).toHaveCount(0);
    await shot('02-break-ended', 'viewport');
    // Waiting at 0:00 uses none of Section II: a minute later it has still not started.
    await page.clock.runFor(MINUTE);
    const waiting = await saved(page, id);
    expect(waiting.phase).toEqual({ kind: 'break', ended: true });
    expect(waiting.attempt!.sections.II.status).toBe('notStarted');
    const pressed = await pageNow(page);
    await u.resumeTesting.focus();
    await page.keyboard.press('Enter');
    await expect(u.workspace).toBeVisible();
    await expect(u.timer).toHaveText(clockText(II_MS / 1000));
    await page.clock.runFor(100);
    const started = await saved(page, id);
    expect(started.attempt!.sections.II.timer).toEqual({ mode: 'deadline', deadline: pressed + II_MS });
    expect(started.attempt!.break.skipped).toBe(false);
    await shot('02-section-ii-after-resume', 'viewport');
    await page.clock.resume();
    await typeAtEnd(page, 'A', 'Waited for the break.');
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await homeThenResults(page, id);
    await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: 3, total: TOTAL }));
    await expect(u.figure('frq-scored')).toHaveText(t('summaryScored', { scored: 0, total: CRITERIA.length }));
    await shot('02-results', 'viewport');
    watch.expectClean();
  });
});

/** What a reload must keep: everything but the clock readings that move on their own (remaining seconds, the last observation). */
function work(snapshot: Snapshot) {
  const attempt = snapshot.attempt!;
  const section = (id: 'I' | 'II') => { const { remainingSeconds: _moving, ...kept } = attempt.sections[id]; return kept; };
  const { remainingSeconds: _break, ...rest } = attempt.break;
  return {
    phase: snapshot.phase, questions: attempt.questions, annotations: attempt.annotations, responses: attempt.responses,
    decisions: attempt.decisions, prefs: attempt.prefs, options: attempt.options, I: section('I'), II: section('II'), break: rest,
  };
}

test.describe('scenario 3: reload at six points', () => {
  test('mid Section I, review, break, mid Section II, the closing view and Results each come back exactly, time to the second', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(180_000);
    const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: 'Robin Reload' });
    const id = await onlyAttemptId(page);
    const DELAY = 10_000;

    /**
     * Pauses at an instant half a second off a whole second of `deadline` (the timer on screen then reads the same
     * 100 ms either way), saves what storage holds, reloads with the clock running, reopens through `reopen`, then
     * pauses exactly DELAY later and returns the record from before the reload.
     */
    async function reload(name: string, reopen: () => Promise<void>, deadline?: () => Promise<number>) {
      const due = deadline ? await deadline() : null;
      const now = await pageNow(page);
      const at = due === null ? now + 1_000 : halfBefore(due, Math.floor((due - now) / 1000) - 2);
      await page.clock.pauseAt(at);
      await observe(page, at);
      const before = await saved(page, id);
      const seconds = due === null ? null : Math.ceil((due - at) / 1000);
      await shot(`03-${name}-before-reload`, 'viewport');
      await page.clock.resume();
      await page.reload();
      await expect(u.home).toBeVisible();
      await reopen();
      await afterEffects(page);
      await page.clock.pauseAt(at + DELAY);
      await observe(page, at + DELAY);
      expect(work(await saved(page, id)), `${name}: the stored work is unchanged by the reload`).toEqual(work(before));
      await shot(`03-${name}-after-reload`, 'viewport');
      return { before, seconds };
    }
    const resume = () => resumeFromHome(page, id);

    // Mid Section I: three answers, a highlight with a note, a mark and a strike, then question 4.
    await annotateText(page, page.locator('[data-apcy-scope="q1-stem"]'), 'Reload note', 'button');
    await answerRange(page, 1, 3);
    await u.back.click();
    await u.mark.click();
    await u.next.click();
    await chord(page, 'eliminateD');
    await u.eliminator.click();
    await u.next.click();
    await expect(u.pane).toHaveAttribute('data-question', '4');
    await test.step('1 mid Section I', async () => {
      const { seconds } = await reload('mid-section-i', resume, () => deadlineOf(page, id, 'I'));
      await expect(u.pane).toHaveAttribute('data-question', '4');
      await expect(u.timer).toHaveText(clockText(seconds! - DELAY / 1000));
      await page.clock.resume();
      await u.back.click();
      await expect(u.choice('D')).toHaveClass(/Choice--eliminated/);
      await expect(u.choice(KEY.get(3)!)).toHaveAttribute('aria-checked', 'true');
      await u.back.click();
      await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
      await expect(u.choice(KEY.get(2)!)).toHaveAttribute('aria-checked', 'true');
      await u.back.click();
      await expect(page.locator('[data-apcy-mark~="1"]').first()).toBeVisible();
      await expect(u.choice(KEY.get(1)!)).toHaveAttribute('aria-checked', 'true');
    });
    await reviewByMenu(page);
    await test.step('2 the review page', async () => {
      const { seconds } = await reload('review', resume, () => deadlineOf(page, id, 'I'));
      await expect(u.review).toBeVisible();
      await expect(u.timer).toHaveText(clockText(seconds! - DELAY / 1000));
      await expect(page.locator('.ReviewCard .QuestionCell--answered')).toHaveCount(3);
      await expect(page.locator('.ReviewCard .QuestionCell--marked')).toHaveCount(1);
      await page.clock.resume();
    });
    await endEarly(page, 'I');
    await expect(u.breakScreen).toBeVisible();
    await test.step('3 the break', async () => {
      const { seconds } = await reload('break', resume, async () => (await saved(page, id)).attempt!.break.deadline!);
      await expect(u.breakScreen).toBeVisible();
      await expect(u.breakDigits).toHaveText(clockText(seconds! - DELAY / 1000));
      await expect(u.skip).toBeVisible();
      await page.clock.resume();
    });
    await u.skip.click();
    await expect(u.workspace).toBeVisible();
    await typeAtEnd(page, 'A', 'Part A ');
    await chord(page, 'bold');
    await page.keyboard.type('kept');
    await u.next.click();
    await expect(u.box('B')).toBeFocused();
    await page.keyboard.type('Part B kept too.');
    await expect.poll(async () => plain((await saved(page, id)).attempt!.responses.B)).toBe('Part B kept too.');
    await test.step('4 mid Section II', async () => {
      const { seconds } = await reload('mid-section-ii', resume, () => deadlineOf(page, id, 'II'));
      await expect(u.pill).toHaveText(t('partPosition', { part: 'B', last: 'E' }));
      await expect(u.timer).toHaveText(clockText(seconds! - DELAY / 1000));
      expect(await boxText(page, 'A')).toBe('Part A kept');
      expect(await boxText(page, 'B')).toBe('Part B kept too.');
      await expect(u.box('A').locator('strong')).toHaveText('kept');
      await page.clock.resume();
    });
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await test.step('5 the closing view', async () => {
      // Nothing reopens on load (DEC-29): Home lists the finished attempt with Results and no Resume.
      await reload('closing-view', async () => {
        await expect(attemptRow(page, id).getByRole('button', { name: new RegExp(`^${text.results},`) })).toBeVisible();
        await expect(attemptRow(page, id).getByRole('button', { name: new RegExp(`^${text.resume},`) })).toHaveCount(0);
        await expect(u.completion).toHaveCount(0);
      });
      await page.clock.resume();
    });
    await openResultsFromHome(page, id);
    await u.tab(text.resultsTabScoring).click();
    const judged = (index: number) => index === 1 ? text.scoringNotEarned : text.scoringEarned;
    const partTab = (criterion: string) => page.getByRole('tab', { name: new RegExp(`^Part ${criterion.split('.')[0]},`) });
    for (const [index, criterion] of CRITERIA.slice(0, 3).entries()) {
      await partTab(criterion).click();
      await u.criterion(criterion).getByRole('radio', { name: judged(index), exact: true }).click();
    }
    await expect.poll(async () => (await saved(page, id)).attempt!.decisions).toEqual({ [CRITERIA[0]]: 1, [CRITERIA[1]]: 0, [CRITERIA[2]]: 1 });
    await test.step('6 Results', async () => {
      await reload('results', () => openResultsFromHome(page, id));
      await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: 3, total: TOTAL }));
      await expect(u.figure('frq-scored')).toHaveText(t('summaryScored', { scored: 3, total: CRITERIA.length }));
      await page.clock.resume();
      await u.tab(text.resultsTabScoring).click();
      for (const [index, criterion] of CRITERIA.slice(0, 3).entries()) {
        await partTab(criterion).click();
        await expect(u.criterion(criterion).getByRole('radio', { name: judged(index), exact: true })).toBeChecked();
      }
      await expect(u.criterion(CRITERIA[3]).getByRole('radio', { name: text.scoringUnscored, exact: true })).toBeChecked();
    });
    watch.expectClean();
  });
});

test.describe('scenario 4: exit and resume from Home', () => {
  test('Exit the Exam in each section returns Home with the clock running; Resume brings back the place, the work and the time left', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: 'Robin Exit' });
    const id = await onlyAttemptId(page);
    const row = attemptRow(page, id);

    async function exitThenResume(section: 'I' | 'II', away: number, check: () => Promise<void>) {
      await u.more.click();
      await u.row(text.moreExit).click();
      const dialog = page.getByRole('dialog', { name: text.exitTitle });
      await dialog.getByRole('checkbox', { name: text.exitAcknowledge }).check();
      await dialog.getByRole('button', { name: text.moreExit }).click();
      await expect(u.home).toBeVisible();
      // Let Home install its countdown interval before freezing the browser clock.
      await afterEffects(page);
      const deadline = await deadlineOf(page, id, section);
      const at = halfBefore(deadline, Math.floor((deadline - await pageNow(page)) / 1000) - 2);
      await page.clock.pauseAt(at);
      await observe(page, at);
      const left = Math.ceil((deadline - at) / 1000);
      const sectionName = section === 'I' ? text.sectionI : text.sectionII;
      await expect(row.locator('.Attempt__status')).toHaveText(t('attemptSection', { section: sectionName, time: clockText(left) }));
      await expect(row.locator('.Attempt__note--clock')).toHaveText(text.attemptClockRunning);
      await shot(`04-home-after-exit-${section}`, 'viewport');
      // Time away comes off the section (DEC-28): Home counts it down too.
      await page.clock.runFor(away);
      await expect(row.locator('.Attempt__status')).toHaveText(t('attemptSection', { section: sectionName, time: clockText(left - away / 1000) }));
      await resumeFromHome(page, id);
      await expect(u.frame).toBeVisible();
      await expect(u.timer).toHaveText(clockText(left - away / 1000));
      await check();
      await shot(`04-resumed-${section}`, 'viewport');
      await page.clock.resume();
    }

    await answerRange(page, 1, 3);
    await u.mark.click();
    await exitThenResume('I', 3 * MINUTE, async () => {
      await expect(u.pane).toHaveAttribute('data-question', '3');
      await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
      await expect(u.choice(KEY.get(3)!)).toHaveAttribute('aria-checked', 'true');
    });
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await u.skip.click();
    await expect(u.workspace).toBeVisible();
    await u.next.click();
    await u.next.click();
    await expect(u.box('C')).toBeFocused();
    await page.keyboard.type('Typed before leaving.');
    await exitThenResume('II', 2 * MINUTE, async () => {
      await expect(u.pill).toHaveText(t('partPosition', { part: 'C', last: 'E' }));
      expect(await boxText(page, 'C')).toBe('Typed before leaving.');
    });
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await homeThenResults(page, id);
    await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: 3, total: TOTAL }));
    watch.expectClean();
  });
});

test.describe('scenario 5: ending a section early', () => {
  test('allowed with Practice mode on: each review page confirms, and the break counts from the confirmation', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: 'Robin Early', practice: true });
    const id = await onlyAttemptId(page);
    await answerRange(page, 1, 2);
    await reviewByMenu(page);
    // Return to section closes the confirmation and changes nothing.
    await u.next.click();
    await expect(u.earlyEnd(text.sectionI)).toBeVisible();
    await shot('05-early-end-dialog-i', 'viewport');
    await page.getByRole('button', { name: text.returnToSection, exact: true }).click();
    await expect(u.earlyEnd(text.sectionI)).toHaveCount(0);
    await expect(u.review).toBeVisible();
    const confirmed = await pageNow(page) + 1_000;
    await page.clock.pauseAt(confirmed);
    await u.next.click();
    await page.clock.runFor(100);
    await u.dialogCheckbox.check();
    await u.endSection.click();
    await expect(u.breakScreen).toBeVisible();
    const onBreak = await saved(page, id);
    expect(onBreak.attempt!.sections.I.endedBy).toBe('student');
    expect(onBreak.attempt!.break.deadline).toBe(confirmed + 100 + BREAK_MS);
    await expect(u.breakDigits).toHaveText(clockText(BREAK_MS / 1000));
    await page.clock.resume();
    await u.skip.click();
    await typeAtEnd(page, 'A', 'Ended early.');
    await partsReview(page);
    await u.next.click();
    await expect(u.earlyEnd(text.sectionII)).toBeVisible();
    await shot('05-early-end-dialog-ii', 'viewport');
    await u.dialogCheckbox.check();
    await u.endSection.click();
    await expect(u.completion).toBeVisible();
    expect((await saved(page, id)).attempt!.sections.II.endedBy).toBe('student');
    await homeThenResults(page, id);
    await expect(u.figure('time-I')).toContainText(text.summaryEndedEarly);
    await expect(u.figure('time-II')).toContainText(text.summaryEndedEarly);
    watch.expectClean();
  });

  test('disallowed with Practice mode off: neither review page nor its chord offers an end, so each clock runs out', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: 'Robin Strict', practice: false });
    const id = await onlyAttemptId(page);
    await answerRange(page, 1, 2);
    await reviewByMenu(page);
    await expect(u.next).toHaveCount(0);
    await chord(page, 'next');
    await expect(u.dialog).toHaveCount(0);
    await expect(u.review).toBeVisible();
    await shot('05-strict-review-i', 'viewport');
    await runOutSection(page, await deadlineOf(page, id, 'I'), 'I');
    await expect(u.breakScreen).toBeVisible();
    expect((await saved(page, id)).attempt!.sections.I.endedBy).toBe('timeUp');
    await page.clock.resume();
    await u.skip.click();
    await typeAtEnd(page, 'A', 'No early end here.');
    await partsReview(page);
    await expect(u.next).toHaveCount(0);
    await chord(page, 'next');
    await expect(u.dialog).toHaveCount(0);
    await shot('05-strict-review-ii', 'viewport');
    await runOutSection(page, await deadlineOf(page, id, 'II'), 'II');
    await expect(u.completion).toBeVisible();
    await page.clock.resume();
    await homeThenResults(page, id);
    await expect(u.figure('time-I')).toContainText(text.summaryTimeUp);
    await expect(u.figure('time-II')).toContainText(text.summaryTimeUp);
    watch.expectClean();
  });
});

test.describe('scenario 6: untimed', () => {
  test('no countdown in either section, nothing ends by itself after hours, and each section ends from its review page', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    const watch = watchPage(page, appUrl, fixtureShot);
    const shot = watch.shot;
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await setUp(page, { name: 'Robin Untimed', timing: 'untimed' });
    await expect(u.intro).toContainText(text.introUntimed);
    await shot('06-intro-untimed', 'viewport');
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    await expect(page.locator('.ExamFrame .Timer')).toHaveCount(0);
    await answerRange(page, 1, 2);
    const later = await pageNow(page) + 3 * 60 * MINUTE;
    await page.clock.pauseAt(later);
    await observe(page, later);
    await expect(u.pane).toHaveAttribute('data-question', '2');
    expect((await saved(page, id)).attempt!.sections.I.timer).toEqual({ mode: 'untimed' });
    await shot('06-section-i-untimed', 'viewport');
    await page.clock.resume();
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await expect(page.locator('.Dialog__body')).toHaveCount(0);
    await expect(u.breakScreen).toBeVisible();
    await u.skip.click();
    await expect(u.workspace).toBeVisible();
    await expect(page.locator('.ExamFrame .Timer')).toHaveCount(0);
    await typeAtEnd(page, 'A', 'All the time in the world.');
    const muchLater = await pageNow(page) + 3 * 60 * MINUTE;
    await page.clock.pauseAt(muchLater);
    await observe(page, muchLater);
    await expect(u.workspace).toBeVisible();
    await page.clock.resume();
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await homeThenResults(page, id);
    await expect(u.figure('time-I')).toContainText(text.summaryTimeUntimed);
    await shot('06-results-untimed', 'viewport');
    watch.expectClean();
  });
});

test.describe('scenario 7: storage blocked', () => {
  test('a shortened scenario 1 runs in memory to Results, with the storage notice on Home and Setup', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(120_000);
    await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('Blocked for the test', 'SecurityError'); } });
    });
    const watch = watchPage(page, appUrl, fixtureShot);
    const shot = watch.shot;
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await expect(u.storageNotice).toHaveText(text.storageUnavailable);
    await shot('07-home-storage-notice', 'viewport');
    await u.card('fx-full').getByRole('button', { name: /^Choose\b/ }).click();
    await expect(u.storageNotice).toHaveText(text.storageUnavailable);
    await shot('07-setup-storage-notice', 'viewport');
    await page.keyboard.type('Robin Memory');
    await u.begin.click();
    await startSectionI(page);
    await annotateText(page, page.locator('[data-apcy-scope="q1-stem"]'), 'Memory note', 'chord');
    await answerRange(page, 1, 4);
    await u.mark.click();
    await chord(page, 'eliminateA');
    await reviewByMenu(page);
    await expect(page.locator('.ReviewCard .QuestionCell--answered')).toHaveCount(4);
    await expect(page.locator('.ReviewCard .QuestionCell--marked')).toHaveCount(1);
    await endEarly(page, 'I');
    await u.skip.click();
    await typeAtEnd(page, 'A', 'Only in memory.');
    await u.next.click();
    await page.keyboard.type('Part B in memory.');
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await expect(page.locator('.Completion')).toContainText(text.completionUnavailable);
    await shot('07-completion-memory', 'viewport');
    await u.returnHome.click();
    await expect(u.home).toBeVisible();
    await expect(u.storageNotice).toHaveText(text.storageUnavailable);
    const id = await page.locator('[data-attempt]').first().getAttribute('data-attempt');
    await openResultsFromHome(page, id!);
    const correct = [1, 2, 3, 4].filter(n => n !== 4 || KEY.get(4) !== 'A').length;
    await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct, total: TOTAL }));
    await expect(page.getByText(text.resultsSaveUnavailable)).toBeVisible();
    await selfScore(page, 7);
    await u.tab(text.resultsTabSummary).click();
    await expect(u.figure('frq-points')).toHaveText(t('summaryPoints', { points: 7, total: CRITERIA.length }));
    await shot('07-results-memory', 'viewport');
    watch.expectClean();
  });
});

type Overlay = 'navigator' | 'annotate' | 'dialog';
const OVERLAYS: Overlay[] = ['navigator', 'annotate', 'dialog'];

test.describe('scenario 8: time runs out under an open overlay', () => {
  for (const overlay of OVERLAYS) {
    test(`with the ${overlay} open in each section, the overlay closes, the latest input is kept and the sitting moves on`, async ({ page, appUrl, shot: fixtureShot }) => {
      test.setTimeout(120_000);
      const { watch, shot, u } = await begin(page, appUrl, fixtureShot, { name: `Robin ${overlay}` });
      const id = await onlyAttemptId(page);
      const overlayLocator = () => overlay === 'navigator' ? u.navigator : overlay === 'annotate' ? u.sheet : u.dialog;

      async function open(section: 'I' | 'II') {
        if (overlay === 'navigator') await u.pill.click();
        else if (overlay === 'annotate') {
          const scope = section === 'I' ? page.locator('[data-apcy-scope="q2-stem"]') : page.locator('.SourcesColumn [data-apcy-scope]').first();
          await dragAcross(page, scope, 0, 11);
          await u.annotate.click();
          await expect(u.note).toBeFocused();
          await page.keyboard.type('Unsaved draft');
        } else {
          await u.more.click();
          await u.row(text.moreExit).click();
          await page.getByRole('dialog', { name: text.exitTitle }).getByRole('checkbox', { name: text.exitAcknowledge }).check();
        }
        await expect(overlayLocator()).toBeVisible();
      }

      // Section I: the latest input is the answer chosen just before the overlay opened.
      await answerRange(page, 1, 2);
      const deadlineI = await deadlineOf(page, id, 'I');
      await runOutSection(page, deadlineI, 'I', async () => {
        await page.clock.runFor(100);
        await answer(page, LETTERS.find(letter => letter !== KEY.get(2))!, 'chord');
        await open('I');
        await shot(`08-${overlay}-open-section-i`, 'viewport');
      });
      await expect(u.breakScreen).toBeVisible();
      await expect(overlayLocator()).toHaveCount(0);
      const afterI = await saved(page, id);
      expect(afterI.phase).toEqual({ kind: 'break', ended: false });
      expect(afterI.attempt!.questions[2].selected).toBe(LETTERS.find(letter => letter !== KEY.get(2))!);
      expect(afterI.attempt!.annotations, 'a draft that was never saved leaves no highlight').toEqual({});
      await shot(`08-${overlay}-break`, 'viewport');
      await page.clock.resume();
      await u.skip.click();
      await expect(u.workspace).toBeVisible();

      // Section II: the latest input is the text typed into part A just before the overlay opened.
      await typeAtEnd(page, 'A', 'Typed early.');
      const deadlineII = await deadlineOf(page, id, 'II');
      await runOutSection(page, deadlineII, 'II', async () => {
        await page.clock.runFor(100);
        await typeAtEnd(page, 'A', ' Typed last.');
        await open('II');
        await shot(`08-${overlay}-open-section-ii`, 'viewport');
      });
      await expect(u.completion).toBeVisible();
      await expect(overlayLocator()).toHaveCount(0);
      const finished = await saved(page, id);
      expect(finished.phase).toEqual({ kind: 'finished' });
      expect(plain(finished.attempt!.responses.A)).toBe('Typed early. Typed last.');
      await page.clock.resume();
      await homeThenResults(page, id);
      await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: 1, total: TOTAL }));
      watch.expectClean();
    });
  }
});

test.describe('scenario 9: time and a half with Practice mode off', () => {
  test('both sections stay open for work past standard time, expire at their extended deadlines and keep that work in Results', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(180_000);
    const watch = watchPage(page, appUrl, fixtureShot);
    const shot = (name: string) => watch.shot(`09-extended-${name}`, 'viewport');
    const minutes = { I: Math.ceil(FULL.section1.minutes * 1.5), II: Math.ceil(FULL.section2.minutes * 1.5) };
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await setUp(page, { name: 'Robin Extended', timing: 'extended', practice: false }, 'fx-full', shot);
    await expect(u.intro).toContainText(t('introTime', { time: clockText(minutes.I * 60) }));

    // Time spent reading the intro cannot reduce the first allowance. Pin both start actions to known instants.
    const startI = await pageNow(page) + MINUTE;
    await page.clock.pauseAt(startI);
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    expect((await saved(page, id)).attempt!.options).toMatchObject({
      timing: 'extended', extendedMinutes: minutes, allowEarlyEnd: false, breakMinutes: FULL.break_minutes,
    });

    async function checkStart(section: 'I' | 'II', start: number) {
      const deadline = start + minutes[section] * MINUTE;
      expect(await deadlineOf(page, id, section)).toBe(deadline);
      await expect(u.timer).toHaveText(clockText(minutes[section] * 60));
      await shot(`section-${section}-start`);
      await page.clock.resume();
      return deadline;
    }

    async function checkStrictReview() {
      await expect(u.review).toBeVisible();
      await expect(u.next).toHaveCount(0);
      await expect(u.frame.getByRole('button', { name: text.endSection, exact: true })).toHaveCount(0);
      await chord(page, 'next');
      await expect(u.dialog).toHaveCount(0);
      await expect(u.review).toBeVisible();
    }

    async function passStandardTime(section: 'I' | 'II', start: number) {
      await checkStrictReview();
      const standard = section === 'I' ? I_MS : II_MS;
      const left = (minutes[section] * MINUTE - standard) / 1000;
      await page.clock.pauseAt(start + standard);
      await observe(page, start + standard);
      await expect(u.timer).toHaveText(clockText(left));
      await page.clock.runFor(1_000);
      await expect(u.timer).toHaveText(clockText(left - 1));
      await checkStrictReview();
      expect((await saved(page, id)).attempt!.sections[section].status).toBe('running');
      await shot(`section-${section}-past-standard`);
      await page.clock.resume();
    }

    const deadlineI = await checkStart('I', startI);
    await test.step('answer the final question during extra time', async () => {
      await answerRange(page, 1, TOTAL - 1, planned);
      await reviewByMenu(page);
      await passStandardTime('I', startI);
      await u.reviewCells.last().click();
      await expect(u.pane).toHaveAttribute('data-question', String(TOTAL));
      await answer(page, planned(TOTAL), 'mouse');
      await runOutSection(page, deadlineI, 'I', () => shot('question-60-0-03'), () => shot('time-up-i'));
    });

    await test.step('wait out the ordinary break and leave Section II unstarted at zero', async () => {
      await expect(u.breakDigits).toHaveText(clockText(BREAK_MS / 1000));
      await expect(u.skip).toBeVisible();
      const onBreak = (await saved(page, id)).attempt!;
      expect(onBreak.sections.I.endedBy).toBe('timeUp');
      expect(onBreak.break.deadline).toBe(deadlineI + BREAK_MS);
      await shot('break');
      await observe(page, deadlineI + BREAK_MS);
      await page.clock.runFor(5_000);
      await expect(u.breakDigits).toHaveText('0:00');
      await expect(u.skip).toHaveCount(0);
      await expect(u.resumeTesting).toBeVisible();
      expect((await saved(page, id)).attempt!.sections.II.status).toBe('notStarted');
      await shot('break-ended');
    });

    const startII = await pageNow(page);
    await u.resumeTesting.click();
    await expect(u.workspace).toHaveAttribute('data-current', 'A');
    const deadlineII = await checkStart('II', startII);
    const responses = {
      A: 'The backup folder is shared with every account.',
      B: '(i) Restrict write access. (ii) This protects the copies from accidental edits.',
      C: 'An offline copy survives a failure of the shared drive.',
      D: 'Restore the latest verified copy.',
      E: 'Test the restore in a separate folder.',
    };
    await test.step('type in all five parts and revise part E during extra time', async () => {
      for (const part of PARTS) {
        await expect(u.workspace).toHaveAttribute('data-current', part);
        await typeAtEnd(page, part, responses[part]);
        await u.next.click();
      }
      await passStandardTime('II', startII);
      await u.reviewCells.last().click();
      await expect(u.workspace).toHaveAttribute('data-current', 'E');
      await expect(u.box('E')).toHaveText(responses.E);
      const revision = ' Compare the restored files with the originals.';
      await typeAtEnd(page, 'E', revision);
      responses.E += revision;
      await expect(u.box('E')).toHaveText(responses.E);
      await runOutSection(page, deadlineII, 'II', () => shot('part-e-0-03'), () => shot('time-up-ii'));
    });

    await test.step('the finished attempt keeps every selection and response', async () => {
      await expect(u.completionStatus).toHaveText(text.completionSaved);
      const finished = await saved(page, id);
      expect(finished.phase).toEqual({ kind: 'finished' });
      const attempt = finished.attempt!;
      expect(attempt.break.skipped).toBe(false);
      for (const section of ['I', 'II'] as const) expect(attempt.sections[section].endedBy).toBe('timeUp');
      for (let n = 1; n <= TOTAL; n += 1) expect(attempt.questions[n].selected, `question ${n}`).toBe(planned(n));
      for (const part of PARTS) expect(plain(attempt.responses[part]), `part ${part}`).toBe(responses[part]);
      await shot('completion');
      await page.clock.resume();
    });

    await test.step('Results reports the full allowances and shows the work entered in extra time', async () => {
      await homeThenResults(page, id);
      await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: CORRECT, total: TOTAL }));
      await expect(u.figure('mcq-blank')).toHaveText(t('summaryBlank', { count: 0 }));
      for (const section of ['I', 'II'] as const) {
        const duration = formatDuration(minutes[section] * 60);
        await expect(u.figure(`time-${section}`)).toContainText(t('summaryTimeUsed', { used: duration, allowed: duration }));
        await expect(u.figure(`time-${section}`)).toContainText(text.summaryTimeUp);
      }
      await shot('results-summary');
      await u.tab(text.resultsTabReview).click();
      await page.locator('.ReviewList__item').last().click();
      const question = page.locator('.ReviewQuestion');
      await expect(question).toHaveAttribute('data-question', String(TOTAL));
      await expect(question).toContainText(t('reviewYourAnswer', { answer: planned(TOTAL) }));
      await shot('results-question-60');
      await u.tab(text.resultsTabScoring).click();
      for (const part of PARTS) {
        await page.getByRole('tab', { name: new RegExp(`^Part ${part},`) }).click();
        await expect(page.getByRole('group', { name: t('scoringResponseName', { part }) })).toHaveText(responses[part]);
      }
      await shot('results-part-e');
    });
    watch.expectClean();
  });
});
