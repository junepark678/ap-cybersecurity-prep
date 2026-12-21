import { readFile } from 'node:fs/promises';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { beginPlan, chooseProgram, confirmEnd, openReview, promptPane, questionButton, resumeButton, savedPlans, startSection } from './support/plan-flow';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

const form = 'fx-sat-routing';
const title = 'Synthetic Adaptive Routing';
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const figure = (page: Page, name: string) => page.locator(`[data-figure="${name}"]`);
const item = (module: string, number: number) => `${form}-${module}-q${String(number).padStart(2, '0')}`;
const snapshot = async (page: Page) => ((await savedPlans(page))[0] as { snapshot: PlanSnapshot }).snapshot;

const cases = [
  { name: 'lower-lower', rw: 14, math: 11, entry: ' 1/2 ', timing: 'Standard', minutes: [32, 32, 35, 35], interrupt: 'r1' },
  { name: 'lower-upper', rw: 14, math: 12, entry: '2/4', timing: 'Time and a half', minutes: [48, 48, 53, 53], interrupt: 'm1' },
  { name: 'upper-lower', rw: 15, math: 11, entry: '0.5', timing: 'Untimed', minutes: [], interrupt: null },
  { name: 'upper-upper', rw: 16, math: 13, entry: '.5', timing: 'Untimed', minutes: [], interrupt: null },
] as const;

for (const row of cases) {
  test(`ST0.4 ${row.name} (${row.timing})`, async ({ page, appUrl, browser }, info) => {
    test.setTimeout(150_000);
    page.setDefaultTimeout(10_000);
    const [rw, math] = row.name.split('-');
    const path = ['r1', `r2-${rw}`, 'm1', `m2-${math}`];
    const correct = [row.rw, 1, row.math, 1];
    const presented: string[] = [];
    const requests: string[] = [];
    const responses: Record<string, string> = {};
    const checkpoints: { source: string; persistedItems: number }[] = [];
    const gridIds = (cells: ReturnType<Page['getByRole']>) =>
      cells.evaluateAll(buttons => buttons.map(button => button.getAttribute('data-item')));
    const timer = page.getByRole('timer', { name: 'Time remaining' });
    page.on('request', request => {
      const asset = new URL(request.url()).pathname.split(`/exams/${form}/`)[1];
      if (asset) requests.push(asset);
    });
    await page.clock.install({ time: new Date('2026-01-01T00:00:00Z') });
    await page.goto(appUrl);
    await chooseProgram(page, 'Reading, Writing and Math');
    await beginPlan(page, title, row.timing);

    for (const [index, mid] of path.entries()) {
      const section = index + 1;
      const count = index < 2 ? 27 : 22;
      const minutes = row.minutes[index];
      const entries = new Map<number, string>();
      // All scripted choice keys are A. Answer one pretest item to verify it cannot affect routing or totals.
      if (mid === 'r1') {
        for (let n = 1; n <= row.rw; n++) entries.set(n, 'A');
        entries.set(26, 'A');
      } else if (mid === 'm1') {
        entries.set(1, row.entry);
        const lastChoice = row.math + (row.entry.includes(' ') ? 1 : 0);
        for (let n = 2; n <= lastChoice; n++) entries.set(n, 'A');
      } else {
        entries.set(1, index === 1 ? 'A' : '1/2');
      }
      await expect(page.getByRole('heading', { name: `Section ${section}`, exact: true })).toBeFocused();
      await startSection(page);
      if (minutes) await expect(timer).toHaveText(`${minutes}:00`);
      else await expect(timer).toHaveCount(0);

      await expect(questionButton(page)).toHaveAccessibleName(`Question 1 of ${count}`);
      await questionButton(page).press('Enter');
      const navigator = page.getByRole('dialog', { name: `Section ${section} Questions` });
      const navItems = navigator.getByRole('button', { name: /^Question \d+,/ });
      const ids = Array.from({ length: count }, (_, index) => item(mid, index + 1));
      await expect.poll(() => gridIds(navItems)).toEqual(ids);
      await navItems.nth(1).press('Enter');
      await expect(promptPane(page)).toHaveAttribute('data-item', ids[1]);
      await button(page, 'Back').press('Enter');

      for (let n = 1; n <= count; n++) {
        const id = item(mid, n);
        await expect(promptPane(page)).toHaveAccessibleName(`Question ${n}`);
        await expect(promptPane(page)).toHaveAttribute('data-item', id);
        presented.push(id);
        const entry = entries.get(n);
        if (entry !== undefined) {
          if (entry === 'A') await page.locator('[role="radio"][data-option="A"]').check();
          else await page.getByRole('textbox').fill(entry);
          responses[id] = entry;
        }
        if (n < count) await button(page, 'Next').press('Enter');
      }

      await openReview(page);
      const reviewItems = page.locator('.ReviewCard').getByRole('button', { name: /^Question \d+,/ });
      await expect.poll(() => gridIds(reviewItems)).toEqual(ids);
      await reviewItems.nth(1).press('Enter');
      await expect(promptPane(page)).toHaveAttribute('data-item', ids[1]);
      await openReview(page);
      if (mid === row.interrupt) {
        await page.route(`**/route-keys/${mid}.js`, route => route.abort(), { times: 1 });
      }
      if (minutes) {
        await page.clock.fastForward(minutes * 60_000);
      } else {
        // Advancing simulated time past the timed allowance must leave the review open.
        await page.clock.fastForward(60 * 60_000);
        await expect(page.getByRole('heading', { name: 'Check Your Work' })).toBeVisible();
        await confirmEnd(page);
      }
      if (mid === row.interrupt) {
        await expect(page.getByRole('alert')).toContainText('Could not prepare this section');
        const pending = (await snapshot(page)).state;
        expect(pending.phase).toMatchObject({ kind: 'routePending', source: mid });
        expect(pending.routes[mid]).toBeUndefined();
        expect(pending.locked).toEqual(path.slice(0, section));
        await expect(button(page, 'Start')).toHaveCount(0);
        await page.reload();
        await chooseProgram(page, 'Reading, Writing and Math');
        await resumeButton(page, title, 1).press('Enter');
        await expect(button(page, 'Start')).toBeVisible();
        expect((await snapshot(page)).state.items).toMatchObject(pending.items);
        checkpoints.push({ source: mid, persistedItems: Object.keys(pending.items).length });
      }
      if (index === 1) await button(page, 'Skip Break').press('Enter');
    }

    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    const saved = await snapshot(page);
    expect(saved.state.visited).toEqual(path);
    expect(saved.state.locked).toEqual(path);
    expect(saved.state.routes).toEqual({
      r1: { branch: rw, rule: { kind: 'min-correct', v: 1, threshold: 15 }, counts: { correct: row.rw, scorable: 25 } },
      m1: { branch: math, rule: { kind: 'min-correct', v: 1, threshold: 12 }, counts: { correct: row.math, scorable: 20 } },
    });
    expect(saved.state.times).toEqual(Object.fromEntries(row.minutes.map((minutes, index) =>
      [path[index], { used: minutes * 60_000, endedBy: 'timeUp' }])));
    expect(Object.fromEntries(Object.entries(saved.state.items).map(([id, state]) => [id, state.response])))
      .toEqual(Object.fromEntries(presented.map(id => [id, responses[id] ?? null])));

    for (const [index, score] of correct.entries()) {
      const section = index + 1;
      const scored = index < 2 ? 25 : 20;
      const incorrect = index === 2 && row.entry.includes(' ') ? 1 : 0;
      await expect(figure(page, `section-${section}-correct`)).toHaveText(`${score}/${scored} correct`);
      await expect(figure(page, `section-${section}-blank`)).toHaveText(`${scored - score - incorrect} unanswered`);
      await expect(figure(page, `section-${section}-unscored`)).toHaveText('2 unscored pretest questions');
    }
    const total = `${correct.reduce((sum, score) => sum + score, 0)}/90`;
    await expect(figure(page, 'sections-total')).toHaveText(total);
    await expect(figure(page, 'domains-total')).toHaveText(total);
    await expect(figure(page, 'section-1-route')).toContainText(`Section 2 was the ${rw} module`);
    await expect(figure(page, 'section-3-route')).toContainText(`Section 4 was the ${math} module`);
    await expect(page.locator('[data-figure^="section-"][data-figure$="-correct"]')).toHaveCount(4);

    const download = page.waitForEvent('download');
    await button(page, 'Export').press('Enter');
    const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8')) as { snapshot: PlanSnapshot };
    expect(exported.snapshot).toEqual({ ...saved, state: { ...saved.state, now: exported.snapshot.state.now } });
    for (const unseen of [rw === 'upper' ? 'r2-lower' : 'r2-upper', math === 'upper' ? 'm2-lower' : 'm2-upper']) {
      expect(JSON.stringify(exported)).not.toContain(unseen);
    }

    await page.getByRole('tab', { name: 'Question review' }).press('Enter');
    const review = page.locator('.PlanReview');
    await expect(review.getByRole('tab')).toHaveText(['Section 1', 'Section 2', 'Section 3', 'Section 4']);
    const reviewed: string[] = [];
    for (const section of [1, 2, 3, 4]) {
      await review.getByRole('tab', { name: `Section ${section}` }).press('Enter');
      const cards = review.locator('[data-review]');
      await expect(cards).toHaveCount(section <= 2 ? 27 : 22);
      reviewed.push(...await cards.evaluateAll(elements => elements.map(element => element.getAttribute('data-review')!)));
      if (section === 3) {
        const numeric = review.locator(`[data-review="${item('m1', 1)}"] [data-figure="review-outcome"]`);
        await expect(numeric).toHaveText(row.entry.includes(' ') ? 'Incorrect' : 'Correct');
      }
    }
    expect(reviewed).toEqual(presented);
    expect(new Set(requests.filter(asset => asset.startsWith('questions/')))).toEqual(new Set(path.map(mid => `questions/${mid}.js`)));
    const expectedCount = process.env.APCY_ST04_SEED_FAILURE === row.name ? 99 : 98;
    expect(new Set(presented).size, 'distinct presented items').toBe(expectedCount);
    await info.attach('transition-matrix', {
      body: JSON.stringify({ ...row, path, engine: browser.version(), presented, correct, total, checkpoints,
        routes: saved.state.routes, times: saved.state.times, requests }, null, 2),
      contentType: 'application/json',
    });
    await info.attach('finished-export', { body: JSON.stringify(exported, null, 2), contentType: 'application/json' });
  });
}
