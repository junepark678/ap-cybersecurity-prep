import { checkIntegratedZoom } from '../support/integrated-zoom';
import { appendFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import type { ExamPackage } from '../../src/content/types.ts';
import { criterionId } from '../../src/engine/criterion.ts';
import { t, text } from '../../src/text/catalogue.ts';
import { expect, test } from '../fixtures.ts';
import { checkRequirement, expectNoHorizontalOverflow } from '../harness.ts';
import { outDir, runId } from '../support/paths.ts';
import { EPOCH, storedRecord } from '../support/sitting.ts';
import { inspect, scopes } from './layout.ts';
import {
  LETTERS, SLOTS, VIEWS, answer, breakPath, correct, parts, screenshotErrors, screenshotSha256, shotName,
  sittingTitle, size, sweepTitle, targets, type Plan, type Row, type Target,
} from './plan.ts';

// Override the Safari device's 2x scale so the PNG dimensions equal the CSS viewport in both engines.
test.use({ deviceScaleFactor: 1 });

const directory = join(outDir(), 'sweep');
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const message = (error: unknown) => error instanceof Error ? error.message : String(error);

function reference(slot: number): ExamPackage {
  const plan: Plan = JSON.parse(readFileSync(join(directory, 'plan.json'), 'utf8'));
  const form = plan.forms.find(f => f.slot === slot)!;
  const pack = JSON.parse(readFileSync(join(process.env.APCY_SWEEP_PACKAGES!, form.exam + '.json'), 'utf8'));
  expect([plan.runId, pack.exam, pack.exam_hash]).toEqual([runId(), form.exam, form.hash]);
  return pack;
}

// Write each row immediately so even a later navigation failure or timeout leaves useful evidence.
function recorder(page: Page, slot: number, pack: ExamPackage, viewport: string) {
  const pending: string[] = [];
  const failures: string[] = [];
  page.on('pageerror', error => pending.push('page: ' + error.message));
  page.on('console', entry => { if (entry.type() === 'error') pending.push('console: ' + entry.text()); });
  page.on('response', response => { if (response.status() >= 400) pending.push(`${response.status()} ${response.url()}`); });
  page.on('requestfailed', request => pending.push('failed: ' + request.url()));
  return {
    async capture(item: string, check: (row: Row) => Promise<void>) {
      const row: Row = { runId: runId(), engine: test.info().project.name, slot, exam: pack.exam, hash: pack.exam_hash,
        viewport, item, screenshot: '', errors: [] };
      try { await check(row); } catch (error) { row.errors.push(message(error)); }
      row.errors.push(...pending.splice(0));
      row.screenshot = `screenshots/${row.engine}/${shotName(slot, row)}.png`;
      try {
        const bytes = await page.screenshot({ path: join(outDir(), row.screenshot), caret: 'initial' });
        row.screenshotSha256 = screenshotSha256(bytes);
      } catch (error) { row.errors.push(message(error)); }
      screenshotErrors(row, pending.splice(0));
      appendFileSync(join(directory, `rows-${process.pid}.jsonl`), JSON.stringify(row) + '\n');
      if (row.errors.length) failures.push(item + ': ' + row.errors.join(', '));
    },
    finish() { expect([...failures, ...pending]).toEqual([]); },
  };
}

async function start(page: Page, appUrl: string, pack: ExamPackage) {
  // Fixed Date only. The app's ordinary ticker, saves and hand-offs run throughout.
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  await page.locator(`[data-exam="${pack.exam}"]`).getByRole('button', { name: /^Choose\b/ }).click();
  await page.getByLabel(text.setupName).fill('Sweep');
  const practice = page.getByRole('switch', { name: text.setupPractice });
  await practice.uncheck();
  await expect(practice).not.toBeChecked();
  await button(page, text.setupBegin).click();
  await button(page, text.introStart).click();
  await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', '1');
  await expect(page.locator('.Timer__digits')).toHaveText(pack.section1.minutes + ':00');
}

async function sectionII(page: Page, pack: ExamPackage, path: string) {
  let now = EPOCH + pack.section1.minutes * 60_000;
  await page.clock.setFixedTime(now);
  const digits = page.locator('.BreakScreen__digits');
  await checkRequirement('UI-FLOW-05', () => expect(digits).toHaveText('10:00'));
  const skip = button(page, text.skipBreak);
  await expect(skip).toBeVisible();
  if (path === 'skip') {
    await checkRequirement('UI-BRK-07', () => skip.click());
  } else {
    now += pack.break_minutes * 60_000;
    await page.clock.setFixedTime(now);
    await checkRequirement('UI-BRK-05', async () => {
      await expect(digits).toHaveText('0:00');
      await expect(skip).toHaveCount(0);
      await button(page, text.resumeTestingNow).click();
    });
  }
  await checkRequirement('UI-BRK-08', async () => {
    await expect(page.locator('.Workspace')).toHaveAttribute('data-current', 'A');
    await expect(page.locator('.Timer__digits')).toHaveText(pack.section2.minutes + ':00');
  });
  return now;
}

async function visit(page: Page, pack: ExamPackage, target: Target) {
  if (target.kind === 'question') {
    if (target.question.number > 1) await button(page, text.next).click();
    expect(Object.keys(target.question.options)).toEqual(LETTERS);
    await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', String(target.question.number));
    await expect(page.locator('.QuestionBar__number')).toHaveText(String(target.question.number));
  } else if (target.kind === 'source') {
    const tab = page.locator(`[data-tab="${target.id}"]`);
    await tab.click();
    await expect(tab).toHaveAttribute('aria-selected', 'true');
    await expect(page.locator('.SourceBlock')).toHaveAttribute('data-source', target.id);
    await expect(page.locator('.SourceBlock__blocks')).toBeInViewport();
    await expect(page.locator('.SourceBlock__title')).toHaveText(t('sourceName', {
      number: pack.section2.sources.indexOf(target.source) + 1, title: target.source.title,
    }));
  } else {
    const prompt = page.locator(`[data-apcy-scope="prompt-${target.id}"]`);
    await prompt.evaluate(node => node.scrollIntoView({ block: 'center' }));
    await expect(prompt).toBeInViewport();
    await expect(page.locator(`#part-${target.prompt.part}-box`)).toBeVisible();
  }
  await expectNoHorizontalOverflow(page);
  const requirement = target.kind === 'question' ? 'UI-CHOICE-01' : target.kind === 'source' ? 'DEC-55' : 'DEC-56';
  await checkRequirement(requirement, async () => {
    const errors = await page.evaluate(inspect, { expected: scopes(pack, target), question: target.kind === 'question' });
    expect(errors, target.id).toEqual([]);
  });
}

for (const slot of SLOTS) {
  for (const view of VIEWS) {
    test(sweepTitle(slot, view), async ({ page, appUrl }) => {
      const pack = reference(slot);
      await page.setViewportSize(view);
      const rows = recorder(page, slot, pack, size(view));
      await start(page, appUrl, pack);
      for (const target of targets(pack)) {
        if (target.kind === 'source' && target.source === pack.section2.sources[0]) {
          await sectionII(page, pack, 'skip');
          expect(await page.locator('.SourceBlock').evaluateAll(nodes => nodes.map(n => n.getAttribute('data-source'))))
            .toEqual(pack.section2.sources.map(s => s.id));
        }
        await rows.capture(`${target.kind}-${target.id}`, () => visit(page, pack, target));
      }
      rows.finish();
    });
  }

  test(sittingTitle(slot), async ({ page, appUrl, browser }) => {
    const pack = reference(slot);
    await page.setViewportSize(VIEWS[1]);
    const rows = recorder(page, slot, pack, size(VIEWS[1]));
    await rows.capture('sitting', async row => {
      await start(page, appUrl, pack);
      for (const { number } of pack.section1.questions) {
        await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', String(number));
        const option = page.locator(`[data-option="${answer(slot, number)}"]`);
        if (number === 1) await checkIntegratedZoom(page);
        await option.click();
        await expect(option).toBeChecked();
        if (number < 60) await button(page, text.next).click();
      }
      const now = await sectionII(page, pack, breakPath(slot));
      const response = (part: string) => `Response ${slot} ${part}`;
      for (const part of parts(pack)) {
        await checkRequirement('UI-FRQ-03', async () => {
          const editor = page.locator(`#part-${part}-box`);
          await editor.click();
          await page.keyboard.type(response(part));
          await expect(editor).toHaveText(response(part));
        });
      }
      await page.clock.setFixedTime(now + pack.section2.minutes * 60_000);
      await checkRequirement('UI-FLOW-19', () => expect(page.locator('.Completion__status')).toHaveText(text.completionSaved));
      await button(page, text.returnHome).click();
      const attempt = page.locator('[data-attempt]');
      const id = await attempt.getAttribute('data-attempt');
      const record = await storedRecord(page, id!);
      expect(record).toMatchObject({ phase: { kind: 'finished' }, attempt: {
        examId: pack.exam, examHash: pack.exam_hash, options: { timing: 'standard', allowEarlyEnd: false },
        sections: { I: { endedBy: 'timeUp' }, II: { endedBy: 'timeUp' } },
      } });
      const saved = record!.attempt!;
      row.path = saved.break.skipped ? 'skip' : 'resume';
      expect(row.path).toBe(breakPath(slot));
      for (const { number } of pack.section1.questions) expect(saved.questions[number].selected).toBe(answer(slot, number));
      for (const part of parts(pack))
        expect(saved.responses[part].paragraphs.flatMap(p => p.runs).map(run => run.text).join('')).toBe(response(part));
      await attempt.getByRole('button', { name: /^Results,/ }).click();
      await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeVisible();
      const summary = page.locator('[data-figure="mcq-correct"]');
      row.score = Number.parseInt(await summary.innerText(), 10);
      await expect(summary).toHaveText(t('summaryCorrect', { correct: correct(slot, pack), total: 60 }));
      await expect(page.locator('[data-figure="mcq-blank"]')).toHaveText(t('summaryBlank', { count: 0 }));
      if (process.env.APCY_SWEEP_QUALIFICATION || process.env.APCY_INTEGRATED === '1') {
        const ids = pack.answers.scoring.parts.flatMap(part => part.earn_rules
          .filter(rule => rule.points === 1).map(rule => criterionId(part, rule.id)));
        expect(new Set(ids).size).toBe(14);
        const scoring = page.getByRole('tab', { name: text.resultsTabScoring });
        const composite = page.locator('[data-figure="composite"]');
        await expect(composite).toHaveCount(0);
        await scoring.click();
        for (const [index, criterion] of ids.entries()) {
          await page.getByRole('tab', { name: new RegExp(`^Part ${criterion.split('.')[0]},`) }).click();
          await page.locator(`[data-criterion="${criterion}"]`).getByRole('radio', {
            name: index < 9 ? text.scoringEarned : text.scoringNotEarned, exact: true,
          }).check();
        }
        await page.getByRole('tab', { name: text.resultsTabSummary }).click();
        const expected = (Math.round(100 * (70 * correct(slot, pack) / 60 + 30 * 9 / 14)) / 100).toFixed(2);
        await expect(composite).toHaveText(expected + '%');
        await expect(page.locator('[data-figure="frq-points"]')).toHaveText('9/14 points');
        const judgments = Object.fromEntries(ids.map((criterion, index) => [criterion, index < 9 ? 1 : 0]));
        await expect.poll(async () => (await storedRecord(page, id!))?.attempt?.decisions).toEqual(judgments);
        const judged = await storedRecord(page, id!);
        await page.reload();
        await attempt.getByRole('button', { name: /^Results,/ }).click();
        await expect(composite).toHaveText(expected + '%');
        await page.reload();
        await attempt.getByRole('button', { name: /^Export,/ }).click();
        const downloaded = page.waitForEvent('download');
        await page.getByRole('dialog', { name: text.exportTitle })
          .getByRole('button', { name: text.exportAttempt, exact: true }).click();
        const exported = JSON.parse(readFileSync(await (await downloaded).path(), 'utf8'));
        expect(exported).toMatchObject({ format: 'apcy-attempt', version: 1, examId: pack.exam, examHash: pack.exam_hash });
        expect(exported.snapshot).toEqual(judged);

        // Home rejects a malformed file without changing the saved, scored attempt.
        const savedBeforeReject = await storedRecord(page, id!);
        await page.locator('.Home__file').setInputFiles({ name: 'malformed.json', mimeType: 'application/json', buffer: Buffer.from('{not json') });
        await expect(page.locator('.Notice--action')).toHaveText(text.attemptInvalid);
        expect(await storedRecord(page, id!)).toEqual(savedBeforeReject);

        // Import the real export into a clean context, then check the recovered record and rendered score.
        const cleanContext = await browser.newContext();
        try {
          const cleanPage = await cleanContext.newPage();
          await cleanPage.goto(appUrl);
          await cleanPage.locator('.Home__file').setInputFiles({ name: 'recovery.json', mimeType: 'application/json',
            buffer: readFileSync(await (await downloaded).path()) });
          await expect(cleanPage.locator('.Notice--action')).toHaveText(text.importDone);
          const recovered = await storedRecord(cleanPage, id!);
          expect(recovered?.attempt).toMatchObject({ id, examId: pack.exam, examHash: pack.exam_hash,
            questions: saved.questions, responses: saved.responses, decisions: judgments });
          expect(recovered?.attempt).toEqual(judged?.attempt);
          await cleanPage.locator('[data-attempt]').getByRole('button', { name: /^Results,/ }).click();
          await expect(cleanPage.locator('[data-figure="mcq-correct"]')).toHaveText(t('summaryCorrect', {
            correct: correct(slot, pack), total: 60,
          }));
          await expect(cleanPage.locator('[data-figure="composite"]')).toHaveText(expected + '%');
        } finally {
          await cleanContext.close();
        }
      }

    });
    rows.finish();
  });
}
