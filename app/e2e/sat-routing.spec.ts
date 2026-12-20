import { mkdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { appRoot } from './support/paths';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

const form = 'fx-sat-routing';
const title = 'Synthetic SAT Routing';
const directory = `exams/${form}`;
const fixture = join(appRoot, 'e2e', 'fixtures', 'plans', form);
const id = `sat/1/${form}`;

async function open(page: Page, appUrl: string) {
  const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string } }> = {};
  runInNewContext(await readFile(join(fixture, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
  const { exam_hash: hash, payload } = registry[id + '/plan'];
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript',
    body: `self.APCY_DATA={planCatalogue:${JSON.stringify([{ id, directory, hash, title, manifestHash: payload.manifest_hash }])}};`
  }));
  const requests: string[] = [];
  await page.route(/\/exams\/fx-sat-routing\/.+\.js$/, route => {
    const path = new URL(route.request().url()).pathname.split(`/${directory}/`)[1];
    requests.push(path);
    return route.fulfill({ contentType: 'application/javascript', path: join(fixture, path) });
  });
  await page.goto(appUrl);
  await page.getByLabel('Timing').selectOption('untimed');
  return requests;
}

const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const heading = (page: Page, name: string) => page.getByRole('heading', { name, exact: true });
const launch = (page: Page) => button(page, `Start ${title}`).press('Enter');
const resume = (page: Page, n = 1) => button(page, `Resume ${title} (${n})`).press('Enter');

async function finish(page: Page) {
  await button(page, 'Review').press('Enter');
  await expect(heading(page, 'Review')).toBeFocused();
  await button(page, 'End Part').press('Enter');
  await button(page, 'Confirm End Part').press('Enter');
}

async function respond(page: Page, mid: string, count: number, spr?: string) {
  await button(page, 'Start').press('Enter');
  for (let at = 0; at < count; at++) {
    await expect(heading(page, `Question ${at + 1}`)).toBeFocused();
    await answer(page, mid, at + 1, at === 0 ? spr : undefined);
    await button(page, 'Next').press('Enter');
    await expect(heading(page, `Question ${at + 2}`)).toBeFocused();
  }
}

async function answer(page: Page, mid: string, number: number, spr?: string) {
  if (spr !== undefined) await page.getByRole('textbox').fill(spr);
  else await page.getByRole('radio', { name: 'A', exact: true }).check();
  const key = `${form}-${mid}-q${String(number).padStart(2, '0')}`;
  await expect.poll(async () => (await saved(page)).some(row => !row.snapshot.state.left && row.snapshot.state.items[key]?.response === (spr ?? 'A'))).toBe(true);
}

async function saved(page: Page) {
  return page.evaluate(() => Object.entries(localStorage).filter(([key]) => key.startsWith('apcy:v2:attempt:'))
    .map(([, raw]) => JSON.parse(raw) as { snapshot: PlanSnapshot }));
}

for (const rw of [14, 15]) {
  for (const math of [11, 12]) {
    test(`SAT routes independently with ${rw} Reading and Writing and ${math} Math correct`, async ({ page, appUrl }) => {
      const requests = await open(page, appUrl);
      await launch(page);
      await respond(page, 'r1', rw);
      await button(page, 'Review').press('Enter');
      await page.getByRole('button', { name: /^Part 1, Question 26,/ }).press('Enter');
      await expect(heading(page, 'Question 26')).toBeFocused();
      await answer(page, 'r1', 26);
      await finish(page);
      await expect(heading(page, 'Part 2')).toBeFocused();
      await expect(page.getByText(/^A local practice rule/)).toBeVisible();

      const reading = rw === 15 ? 'upper' : 'lower';
      await button(page, 'Start').press('Enter');
      await finish(page);
      await button(page, 'Skip Break').press('Enter');
      // The shared grader (#372) counts the unlisted equivalent 2/4, and rejects the spaces routing v1 trimmed away.
      await respond(page, 'm1', 12, math === 12 ? '2/4' : ' 1/2 ');
      await finish(page);
      await expect(heading(page, 'Part 4')).toBeFocused();

      const maths = math === 12 ? 'upper' : 'lower';
      expect(requests).toEqual(['plan.js', 'questions/r1.js', 'route-keys/r1.js', `questions/r2-${reading}.js`,
        'questions/m1.js', 'route-keys/m1.js', `questions/m2-${maths}.js`]);
      expect((await saved(page))[0].snapshot.state.routes).toEqual({
        r1: { branch: reading, rule: { kind: 'min-correct', v: 1, threshold: 15 }, counts: { correct: rw, scorable: 25 } },
        m1: { branch: maths, rule: { kind: 'min-correct', v: 1, threshold: 12 }, counts: { correct: math, scorable: 20 } }
      });
    });
  }
}

test.describe('SAT module transition at 200% effective zoom', () => {
  test.use({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 2 });

  test('restores before and after the decision save, preserves keyboard access and isolates attempts', async ({ page, appUrl }, info) => {
    const requests = await open(page, appUrl);
    await launch(page);
    await respond(page, 'r1', 15);
    await expect(heading(page, 'Question 16')).toBeFocused();
    const during = (await saved(page))[0].snapshot;
    await button(page, 'Leave Attempt').press('Enter');
    await page.reload();
    await resume(page);
    await expect(heading(page, 'Question 16')).toBeFocused();
    expect((await saved(page))[0].snapshot.state.items).toEqual(during.state.items);

    await page.route('**/route-keys/r1.js', route => route.abort(), { times: 1 });
    await finish(page);
    await expect(page.getByRole('alert')).toContainText('Could not prepare this part');
    const pending = (await saved(page))[0].snapshot;
    expect(pending.state).toMatchObject({ phase: { kind: 'routePending', source: 'r1' }, locked: ['r1'], routes: {} });
    expect(pending.state.items).toEqual(during.state.items);
    await expect(button(page, 'Start')).toHaveCount(0);

    await page.reload();
    await page.route('**/questions/r2-upper.js', route => route.abort(), { times: 1 });
    await resume(page);
    await expect(page.getByRole('alert')).toContainText('Could not prepare this part');
    const committed = (await saved(page))[0].snapshot;
    expect(committed.state).toMatchObject({ phase: pending.state.phase, locked: ['r1'], routes: { r1: { branch: 'upper' } } });
    expect(committed.state.items).toEqual(pending.state.items);
    await expect(button(page, 'Start')).toHaveCount(0);

    await page.reload();
    requests.length = 0;
    await resume(page);
    await expect(heading(page, 'Part 2')).toBeFocused();
    expect(requests).toEqual(['plan.js', 'questions/r2-upper.js']);
    await page.keyboard.press('Tab');
    await expect(button(page, 'Start')).toBeFocused();
    await expect(button(page, 'Start')).toBeInViewport();
    expect(await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth, devicePixelRatio])).toEqual([320, 320, 2]);
    const shots = process.env.APCY_SAT_SHOTS;
    if (shots) {
      await mkdir(shots, { recursive: true });
      await page.screenshot({ path: join(shots, `${info.project.name}-module-transition.png`) });
    }
    await page.keyboard.press('Tab');
    await expect(button(page, 'Export')).toBeFocused();
    const download = page.waitForEvent('download');
    await page.keyboard.press('Enter');
    const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8'));

    await button(page, 'Leave Attempt').press('Enter');
    await expect(button(page, `Start ${title}`)).toBeVisible();
    const original = (await saved(page))[0];
    await launch(page);
    await respond(page, 'r1', 1);
    await button(page, 'Leave Attempt').press('Enter');
    await expect(button(page, `Start ${title}`)).toBeVisible();
    const other = (await saved(page)).find(row => row.snapshot.id !== original.snapshot.id);
    expect(other).toBeDefined();

    await resume(page);
    await expect(heading(page, 'Part 2')).toBeFocused();
    expect((await saved(page)).find(row => row.snapshot.id === other!.snapshot.id)).toEqual(other);
    const reopened = (await saved(page)).find(row => row.snapshot.id === original.snapshot.id)!.snapshot.state;
    expect(reopened).toEqual({ ...original.snapshot.state, left: false, now: reopened.now });
    await button(page, 'Leave Attempt').press('Enter');

    await page.getByLabel('Import an attempt file').setInputFiles({
      name: 'sat-attempt.json', mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify({ ...exported, snapshot: { ...exported.snapshot, id: 'sat-imported' } }))
    });
    await expect(page.getByText('The attempt file was imported.')).toBeVisible();
    requests.length = 0;
    await resume(page, 3);
    await expect(heading(page, 'Part 2')).toBeFocused();
    expect(requests).not.toContain('route-keys/r1.js');
    expect((await saved(page)).find(row => row.snapshot.id === 'sat-imported')!.snapshot.state.routes).toEqual(committed.state.routes);
    expect((await saved(page)).find(row => row.snapshot.id === other!.snapshot.id)).toEqual(other);
  });
});
