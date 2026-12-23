import { integratedRun } from './support/integrated-run.ts';
import { checkIntegratedZoom } from './support/integrated-zoom';
import { readFile } from 'node:fs/promises';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { integratedSatCandidates, pilotRoutes } from './support/sat-pilot-ledger.ts';
import { beginPlan, chooseProgram, openReview, promptPane, resumeButton, savedPlans, startSection } from './support/plan-flow';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

const forms = process.env.APCY_INTEGRATED === '1' ? ['sat-1', 'sat-2', 'sat-3', 'sat-4', 'sat-5'] : ['sat-1'];
const integratedCandidates = process.env.APCY_INTEGRATED === '1'
  ? integratedSatCandidates(process.env.APCY_CANDIDATE_MANIFEST) : undefined;
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
const snapshot = async (page: Page) => ((await savedPlans(page))[0] as { snapshot: PlanSnapshot }).snapshot;
for (const form of forms) for (const route of pilotRoutes(form)) {
  const title = `Reading, Writing and Math Practice, form ${form.slice(-1)}`;
  test(`${form.toUpperCase()} pilot ${route.name}: timed adaptive sitting and complete results`, async ({ page, appUrl, browser }, info) => {
    test.setTimeout(300_000);
    page.setDefaultTimeout(10_000);
    await page.clock.install({ time: new Date('2026-12-01T00:00:00Z') });
    const revision = process.env.APCY_SAT_REVISION;
    const candidateId = `sat/1/${form}`;
    const planHash = integratedCandidates?.[form] ?? process.env.APCY_SAT_PLAN_HASH;
    expect(revision, `${form} source revision`).toMatch(/^[0-9a-f]{40}$/);
    expect(planHash, `${form} plan hash`).toMatch(/^[0-9a-f]{64}$/);
    const now = () => page.evaluate(() => Date.now());
    const recovery = { deadline: 0, interruptedAt: 0, resumedAt: 0, liveAt: 0, expiredAt: 0 };
    const moduleIds = route.modules.map(module => module.id);
    const answers: Record<string, string | null> = {};
    const presented: string[] = [];
    const requests: string[] = [];
    page.on('request', request => {
      const asset = new URL(request.url()).pathname.split(`/exams/${form}/`)[1];
      if (asset) requests.push(asset);
    });

    await page.goto(appUrl);
    await chooseProgram(page, 'Reading, Writing and Math');
    await beginPlan(page, integratedCandidates ? `Practice Exam ${form.slice(-1)}` : title, 'Standard', title);

    for (const [sectionIndex, module] of route.modules.entries()) {
      if (sectionIndex === 2) {
        await expect(button(page, 'Skip Break')).toBeVisible();
        await button(page, 'Skip Break').press('Enter');
      }
      await expect(page.getByRole('heading', { name: `Section ${sectionIndex + 1}`, exact: true })).toBeFocused();
      await startSection(page);
      await expect(page.getByRole('timer', { name: 'Time remaining' })).toHaveText(`${module.minutes}:00`);
      if (sectionIndex === 2) {
        await expect(button(page, 'Calculator')).toBeVisible();
        await expect(button(page, 'Reference')).toBeVisible();
        await button(page, 'Reference').press('Enter');
        await expect(page.getByRole('heading', { name: 'Reference Sheet' })).toBeVisible();
        await button(page, 'Close reference sheet').press('Enter');
        await button(page, 'Calculator').press('Enter');
        await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
        await page.keyboard.press('Escape');
      }

      for (const [itemIndex, item] of module.items.entries()) {
        await expect(promptPane(page)).toHaveAttribute('data-item', item.id);
        presented.push(item.id);
        if (itemIndex === 0) await checkIntegratedZoom(page);
        if (item.entry !== null) {
          if (item.numeric) await page.getByRole('textbox').fill(item.entry);
          else await page.locator(`[role="radio"][data-option="${item.entry}"]`).press('Space');
          answers[item.id] = item.entry;
        } else answers[item.id] = null;

        // Each route persists a real response mid-module and resumes at that response after reload.
        if (itemIndex === 1 && sectionIndex === 0) {
          await expect.poll(async () => (await snapshot(page)).state.items[item.id]?.response).toBe(item.entry);
          const before = await snapshot(page);
          if (integratedCandidates) expect(before.examId).toBe(candidateId);
          expect(before.examHash).toBe(planHash);
          expect(before.options.clockOnExit).toBe('runs');
          expect(before.state.deadline).not.toBeNull();
          recovery.deadline = before.state.deadline!;
          recovery.interruptedAt = await now();
          await page.reload();
          await page.clock.fastForward(75_000);
          await chooseProgram(page, 'Reading, Writing and Math');
          await resumeButton(page, title, 1).press('Enter');
          await expect(promptPane(page)).toHaveAttribute('data-item', item.id);
          const resumed = await snapshot(page);
          recovery.resumedAt = await now();
          expect(recovery.resumedAt - recovery.interruptedAt).toBeGreaterThanOrEqual(75_000);
          expect(resumed.id).toBe(before.id);
          if (integratedCandidates) expect(resumed.examId).toBe(candidateId);
          expect(resumed.examHash).toBe(planHash);
          expect(resumed.state.deadline).toBe(recovery.deadline);
          expect(resumed.state.items).toMatchObject(before.state.items);
          await expect(page.locator(`[role="radio"][data-option="${item.entry}"]`)).toBeChecked();
        }
        if (itemIndex + 1 < module.items.length) await button(page, 'Next').press('Enter');
      }

      await openReview(page);
      const reviewItems = page.locator('.ReviewCard').getByRole('button', { name: /^Question \d+,/ });
      await expect(reviewItems).toHaveCount(module.items.length);
      if (sectionIndex === 0) {
        // Bracket the original deadline. A timer restarted at resume would still have over a minute.
        await page.clock.fastForward(recovery.deadline - await now() - 2_000);
        const live = await snapshot(page);
        expect(live.state.deadline).toBe(recovery.deadline);
        expect(live.state.times?.r1).toBeUndefined();
        await expect(reviewItems).toHaveCount(module.items.length);
        recovery.liveAt = await now();
        expect(recovery.liveAt).toBeLessThan(recovery.deadline);
        await page.clock.fastForward(recovery.deadline + 300 - await now());
        await expect.poll(async () => (await snapshot(page)).state.times?.r1?.endedBy).toBe('timeUp');
        recovery.expiredAt = await now();
        expect(recovery.expiredAt).toBeLessThan(recovery.deadline + 5_000);
      } else {
        await page.clock.fastForward(module.minutes * 60_000);
      }
    }

    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    const saved = await snapshot(page);
    if (integratedCandidates) expect(saved.examId).toBe(candidateId);
    expect(saved.examHash).toBe(planHash);
    expect(saved.state.visited).toEqual(moduleIds);
    expect(saved.state.locked).toEqual(moduleIds);
    expect(Object.fromEntries(Object.entries(saved.state.items).map(([id, state]) => [id, state.response])))
      .toEqual(Object.fromEntries(presented.map(id => [id, answers[id] ?? null])));

    const download = page.waitForEvent('download');
    await button(page, 'Export').press('Enter');
    const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8')) as { snapshot: PlanSnapshot };
    expect(exported.snapshot).toEqual({ ...saved, state: { ...saved.state, now: exported.snapshot.state.now } });
    expect(saved.state.times).toEqual(Object.fromEntries(route.modules.map(module =>
      [module.id, { used: module.minutes * 60_000, endedBy: 'timeUp' }])));
    const [rw, math] = route.name.split('-');
    expect(saved.state.routes).toEqual({
      r1: { branch: rw, rule: { kind: 'min-correct', v: 1, threshold: 15 }, counts: { correct: route.modules[0].correct, scorable: 25 } },
      m1: { branch: math, rule: { kind: 'min-correct', v: 1, threshold: 12 }, counts: { correct: route.modules[2].correct, scorable: 20 } },
    });
    for (const [index, module] of route.modules.entries()) {
      const id = `section-${index + 1}`;
      const scored = index < 2 ? 25 : 20;
      expect(module.correct + module.wrong + module.blank).toBe(scored);
      await expect(figure(page, `${id}-correct`)).toHaveText(`${module.correct}/${scored} correct`);
      await expect(figure(page, `${id}-incorrect`)).toHaveText(`${module.wrong} incorrect selections`);
      await expect(figure(page, `${id}-blank`)).toHaveText(`${module.blank} unanswered`);
      await expect(figure(page, `${id}-unscored`)).toHaveText('2 unscored pretest questions');
    }
    await expect(figure(page, 'section-1-route')).toContainText(`Section 2 was the ${rw} module`);
    await expect(figure(page, 'section-3-route')).toContainText(`Section 4 was the ${math} module`);
    const seeded = process.env.APCY_SAT_NEGATIVE_SEED === route.name;
    const total = `${seeded ? route.correct - 1 : route.correct}/90`;
    await expect(figure(page, 'sections-total'), 'independent SAT route score').toHaveText(total);
    await expect(figure(page, 'domains-total')).toHaveText(total);
    for (const [domain, tally] of Object.entries(route.domains)) {
      await expect(figure(page, `domain-${domain}`)).toHaveText(`${tally.correct}/${tally.scored}`);
    }

    await page.getByRole('tab', { name: 'Question review' }).press('Enter');
    const review = page.locator('.PlanReview');
    await expect(review.getByRole('tab')).toHaveCount(route.modules.length);
    const reviewed: string[] = [];
    for (const [sectionIndex, module] of route.modules.entries()) {
      await review.getByRole('tab', { name: `Section ${sectionIndex + 1}` }).press('Enter');
      const cards = review.locator('[data-review]');
      await expect(cards).toHaveCount(module.items.length);
      const found = await cards.evaluateAll(elements => elements.map(element => element.getAttribute('data-review')!));
      expect(found).toEqual(module.items.map(item => item.id));
      reviewed.push(...found);
      const outcomes = module.items.map(({ outcome }) => {
        if (outcome === 'Unscored') return 'Unscored pretest question';
        if (outcome === 'Unanswered') return 'Omitted';
        return outcome;
      });
      await expect(cards.locator('[data-figure="review-outcome"]')).toHaveText(outcomes);
    }
    expect(reviewed).toEqual(presented);
    expect(presented).toEqual(route.modules.flatMap(module => module.items.map(item => item.id)));
    expect(new Set(presented).size, `distinct presented ${form} items`).toBe(98);

    const expectedQuestionAssets = moduleIds.map(id => `questions/${id}.js`);
    expect(new Set(requests.filter(asset => asset.startsWith('questions/')))).toEqual(new Set(expectedQuestionAssets));
    const unseen = ['r2-lower', 'r2-upper', 'm2-lower', 'm2-upper'].filter(id => !moduleIds.includes(id));
    for (const id of unseen) expect(JSON.stringify(exported)).not.toContain(id);

    if (integratedCandidates && form === 'sat-1' && route.name === 'lower-lower') {
      await button(page, 'Back to Home').press('Enter');
      const storedBefore = await snapshot(page);
      await page.locator('.Home__file').setInputFiles({
        name: 'malformed-attempt.json', mimeType: 'application/json', buffer: Buffer.from('{"snapshot":'),
      });
      await expect(page.locator('.Notice--warning')).toHaveText('This file does not contain a readable practice attempt.');
      const afterMalformed = await snapshot(page);
      expect(afterMalformed.id).toBe(storedBefore.id);
      expect(afterMalformed.examId).toBe(storedBefore.examId);
      expect(afterMalformed.examHash).toBe(storedBefore.examHash);
      expect(afterMalformed.state.items, 'malformed import must leave saved responses unchanged').toEqual(storedBefore.state.items);
      expect(afterMalformed.state.times).toEqual(storedBefore.state.times);
      expect(afterMalformed.state.locked).toEqual(storedBefore.state.locked);

      const recoveryContext = await browser.newContext();
      try {
        const recoveryPage = await recoveryContext.newPage();
        await recoveryPage.clock.install({ time: new Date('2026-12-01T00:00:00Z') });
        await recoveryPage.goto(appUrl);
        await chooseProgram(recoveryPage, 'Reading, Writing and Math');
        await recoveryPage.locator('.Home__file').setInputFiles({
          name: 'sat-1-lower-lower.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(exported)),
        });
        await expect(recoveryPage.locator('.Notice--action')).toHaveText('The attempt file was imported.');
        const recovered = await snapshot(recoveryPage);
        expect(recovered.id).toBe(saved.id);
        expect(recovered.examId).toBe(candidateId);
        expect(recovered.examHash).toBe(planHash);
        expect(recovered.state.items).toEqual(saved.state.items);
        expect(recovered.state.times).toEqual(saved.state.times);
        expect(recovered.state.times).toEqual(Object.fromEntries(route.modules.map(module =>
          [module.id, { used: module.minutes * 60_000, endedBy: 'timeUp' }])));
      } finally {
        await recoveryContext.close();
      }
    }

    await info.attach(`${form}-${route.name}-pilot-evidence`, {
      body: JSON.stringify({ form, title, route: route.name, modules: route.modules, correct: route.correct, domains: route.domains,
        ...integratedRun()?.metadata, project: info.project.name, revision, candidateId, planHash, recovery, presented, reviewed, exported, requests }, null, 2),
      contentType: 'application/json',
    });
  });
}
