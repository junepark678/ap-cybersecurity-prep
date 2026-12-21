import { readFile } from 'node:fs/promises';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { pilotRoutes } from './support/sat-pilot-ledger.ts';
import { beginPlan, chooseProgram, confirmEnd, openReview, promptPane, resumeButton, savedPlans, startSection } from './support/plan-flow';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

const form = 'sat-1';
const title = 'Reading, Writing and Math Practice, form 1';
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
const snapshot = async (page: Page) => ((await savedPlans(page))[0] as { snapshot: PlanSnapshot }).snapshot;
const routes = pilotRoutes();

for (const route of routes) {
  test(`SAT-1 pilot ${route.name}: timed adaptive sitting and complete results`, async ({ page, appUrl }, info) => {
    test.setTimeout(300_000);
    page.setDefaultTimeout(10_000);
    await page.clock.install({ time: new Date('2026-12-01T00:00:00Z') });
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
    await beginPlan(page, title, 'Standard');

    for (const [sectionIndex, module] of route.modules.entries()) {
      if (sectionIndex === 2) {
        await expect(page.getByRole('heading', { name: /^Section 2 is over/ })).toBeVisible();
        await expect(button(page, 'Skip Break')).toBeVisible();
        await button(page, 'Skip Break').press('Enter');
      }
      await expect(page.getByRole('heading', { name: `Section ${sectionIndex + 1}`, exact: true })).toBeFocused();
      await startSection(page);
      await expect(page.getByRole('timer', { name: 'Time remaining' })).toHaveText(`${module.minutes}:00`);

      for (const [itemIndex, item] of module.items.entries()) {
        await expect(promptPane(page)).toHaveAttribute('data-item', item.id);
        presented.push(item.id);
        if (item.entry !== null) {
          if (item.numeric) await page.getByRole('textbox').fill(item.entry);
          else await page.locator(`[role="radio"][data-option="${item.entry}"]`).check();
          answers[item.id] = item.entry;
        } else answers[item.id] = null;

        // Each route persists a real response mid-module and resumes at that response after reload.
        if (itemIndex === 0 && sectionIndex === 0) {
          const before = await snapshot(page);
          await page.reload();
          await chooseProgram(page, 'Reading, Writing and Math');
          await resumeButton(page, title, 1).press('Enter');
          expect((await snapshot(page)).state.items).toMatchObject(before.state.items);
          await expect(promptPane(page)).toHaveAttribute('data-item', item.id);
        }
        if (itemIndex + 1 < module.items.length) await button(page, 'Next').press('Enter');
      }

      await openReview(page);
      const reviewItems = page.locator('.ReviewCard').getByRole('button', { name: /^Question \d+,/ });
      await expect(reviewItems).toHaveCount(module.items.length);
      await page.clock.fastForward(module.minutes * 60_000);
      await expect(page.getByRole('heading', { name: 'Section complete' })).toBeFocused();
      if (sectionIndex === 1) await expect(button(page, 'Skip Break')).toBeVisible();
    }

    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    const saved = await snapshot(page);
    expect(saved.state.visited).toEqual(moduleIds);
    expect(saved.state.locked).toEqual(moduleIds);
    expect(Object.fromEntries(Object.entries(saved.state.items).map(([id, state]) => [id, state.response])))
      .toEqual(Object.fromEntries(presented.map(id => [id, answers[id] ?? null])));

    const download = page.waitForEvent('download');
    await button(page, 'Export').press('Enter');
    const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8')) as { snapshot: PlanSnapshot };
    expect(exported.snapshot).toEqual({ ...saved, state: { ...saved.state, now: exported.snapshot.state.now } });
    for (const module of route.modules) {
      const correct = module.items.filter(item => item.outcome === 'Correct').length;
      const wrong = module.items.filter(item => item.outcome === 'Incorrect').length;
      const blank = module.items.filter(item => item.outcome === 'Unanswered').length;
      await expect(figure(page, `section-${route.modules.indexOf(module) + 1}-correct`)).toContainText(`${correct}`);
      await expect(figure(page, `section-${route.modules.indexOf(module) + 1}-blank`)).toContainText(`${blank}`);
      expect(correct + wrong + blank).toBeLessThanOrEqual(module.items.length);
    }
    const totalCorrect = route.modules.reduce((sum, module) => sum + module.correct, 0);
    const forcedWrongSeed = process.env.APCY_SAT_NEGATIVE_SEED === 'lower-lower' && route.name === 'lower-lower';
    await expect(figure(page, 'sections-total')).toContainText(`${forcedWrongSeed ? totalCorrect - 1 : totalCorrect}`);
    for (const [domain, tally] of Object.entries(route.domains)) {
      await expect(figure(page, `domain-${domain}`)).toContainText(`${tally.correct}/${tally.scored}`);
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
      for (const item of module.items) {
        const card = review.locator(`[data-review="${item.id}"]`);
        const normalized = item.outcome === 'Unscored' ? 'Unscored' : item.outcome;
        await expect(card.locator('[data-figure="review-outcome"]')).toHaveText(normalized);
      }
    }
    expect(reviewed).toEqual(presented);
    expect(new Set(presented).size, 'distinct presented SAT-1 items').toBe(presented.length);

    const expectedQuestionAssets = moduleIds.map(id => `questions/${id}.js`);
    expect(new Set(requests.filter(asset => asset.startsWith('questions/')))).toEqual(new Set(expectedQuestionAssets));
    const unseen = ['r2-lower', 'r2-upper', 'm2-lower', 'm2-upper'].filter(id => !moduleIds.includes(id));
    for (const id of unseen) expect(JSON.stringify(exported)).not.toContain(id);

    await info.attach('sat-1-pilot-evidence', {
      body: JSON.stringify({ route: route.name, modules: route.modules, correct: route.correct, domains: route.domains,
        presented, reviewed, exported, requests }, null, 2),
      contentType: 'application/json',
    });
  });
}
