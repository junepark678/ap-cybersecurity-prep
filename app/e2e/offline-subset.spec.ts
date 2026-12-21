import { REQUIRED_VIEWPORTS } from './viewports.ts';
import type { Page } from '@playwright/test';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { FIXTURES, readDistCatalogue, readFixture } from './support/dist.ts';
import { appRoot, distDir, repoRoot } from './support/paths.ts';
import { exerciseStorage } from './support/storage.ts';

/**
 * The eight checks of ADR 0002 section 7 run from file:// via the @file tag. The mixed qualification adds
 * sitting checks from file://. These eight also run over HTTP, where CSP and font assertions must hold too.
 *
 * Where a screen is absent, test-side drivers exercise the available code and built payloads.
 */
const TITLE = 'Practice Exam';
const HEADING = 'Available practice exams';

/** The window opens on home (#90): its title, then the list of exams. */
async function boot(page: Page, appUrl: string) {
  await page.goto(appUrl);
  await expect(page.getByRole('heading', { level: 1, name: TITLE })).toBeVisible();
  await expect(page.getByRole('heading', { level: 2, name: HEADING })).toBeVisible();
}
/** Choose on an exam's home card loads its questions through the app's own loader and opens setup. */
async function choose(page: Page, entry: { id: string }) {
  await page.locator(`[data-exam="${entry.id}"]`).getByRole('button', { name: /^Choose\b/ }).click();
  await expect(page.getByRole('button', { name: 'Begin', exact: true })).toBeVisible();
}
const requestsOf = (page: Page) => {
  const urls: string[] = [];
  page.on('request', request => urls.push(request.url()));
  return urls;
};
/** Legacy cards, including the five pinned forms in the mixed qualification build. */
const LEGACY_CARDS = '.ExamCard:not(.ExamCard--plan)';
const qualified = process.env.APCY_SWEEP_QUALIFICATION
  ? Object.keys(JSON.parse(readFileSync(join(repoRoot, 'tests/fixtures/legacy-package-hashes.json'), 'utf8')))
  : [];
const expectedIds = [...qualified, ...FIXTURES.map(fixture => fixture.id)];
const miniEntry = () => readDistCatalogue().find(entry => entry.id === 'fx-mini')!;

/** What catalog.js registers at boot: the legacy catalogue and, beside it, the build-generated plan catalogue (#435). */
const BOOT_KEYS = ['catalog', 'planCatalogue'];
const dataKeys = (page: Page) => page.evaluate(() => Object.keys((window as unknown as { APCY_DATA?: object }).APCY_DATA ?? {}));
const scriptsFor = (urls: string[], kind: 'questions' | 'answers') => urls.filter(url => new RegExp(`\\.${kind}\\.js(\\?|$)`).test(url));

test.describe('offline subset', () => {
  test('1 boots from a path with a space and a non-ASCII character', { tag: '@file' }, async ({ page, appUrl, serving, shot }) => {
    for (const viewport of REQUIRED_VIEWPORTS) {
      await page.setViewportSize(viewport);
      await boot(page, appUrl);
      await expect(page).toHaveTitle(TITLE);
      await expect(page.locator(LEGACY_CARDS)).toHaveCount(expectedIds.length);
      await shot(`boot-${viewport.width}x${viewport.height}`);
    }
    await expect(page.getByRole('alert')).toHaveCount(0);
    const menus = await page.evaluate(() => {
      const dispatch = (element: Element) =>
        element.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }));
      const editor = document.createElement('div');
      editor.dataset.nativeContextMenu = 'true';
      const child = editor.appendChild(document.createElement('span'));
      document.body.appendChild(editor);
      const shell = dispatch(document.querySelector('h1')!);
      const allowed = dispatch(child);
      editor.dataset.nativeContextMenu = 'false';
      const result = { shell, editor: allowed, disabled: dispatch(child) };
      editor.remove();
      return result;
    });
    expect(menus).toEqual({ shell: false, editor: true, disabled: false });
    const place = await page.evaluate(() => ({ protocol: window.location.protocol, pathname: decodeURIComponent(window.location.pathname) }));
    if (serving === 'file') {
      expect(place.protocol).toBe('file:');
      expect(place.pathname).toContain('fixture build ü');
      expect(place.pathname).toContain(' ');
    } else {
      expect(place.protocol).toBe('http:');
    }
    // The stylesheet was applied (the build's own `color-scheme: only light` token), so app.css loaded as well as app.js.
    expect(await page.evaluate(() => getComputedStyle(document.documentElement).colorScheme)).toMatch(/^(only light|light only)$/);

  });

  test('2 the catalogue lists the fixtures', { tag: '@file' }, async ({ page, appUrl }) => {
    const fixtures = FIXTURES.map(({ id }) => readFixture(id));
    // The fixture packages say 8 and 60 questions, and the built catalogue agrees with them (a stale dist fails here).
    expect(fixtures.map(fixture => fixture.questionCount)).toEqual(FIXTURES.map(fixture => fixture.questionCount));
    const dist = readDistCatalogue();
    expect(dist.map(entry => entry.id)).toEqual(expectedIds);
    expect(dist.slice(qualified.length).map(entry => ({ id: entry.id, title: entry.title, hash: entry.hash, count: entry.question_count })))
      .toEqual(fixtures.map(fixture => ({ id: fixture.id, title: fixture.title, hash: fixture.hash, count: fixture.questionCount })));
    await boot(page, appUrl);
    const items = page.locator(LEGACY_CARDS);
    await expect.poll(() => items.evaluateAll(cards => cards.map(card => card.getAttribute('data-exam'))))
      .toEqual(expectedIds);
    for (const fixture of fixtures) {
      const item = page.locator(`[data-exam="${fixture.id}"]`);
      await expect(item.getByRole('heading', { level: 3 })).toHaveText(fixture.title);
      await expect(item.locator('.ExamCard__meta')).toHaveText(`${fixture.questionCount} multiple-choice questions and a written section`);
      await expect(item.locator('.ExamCard__status')).toHaveText('Not started');
    }
  });

  test('3 one exam\'s questions load on demand', { tag: '@file' }, async ({ page, appUrl }) => {
    const requested = requestsOf(page);
    await boot(page, appUrl);
    const entry = miniEntry();
    const fixture = readFixture(entry.id);
    expect(scriptsFor(requested, 'questions'), 'no questions script is requested at boot').toEqual([]);
    expect(await dataKeys(page)).toEqual(BOOT_KEYS);

    // Choose on home (#90) has the app's loader inject the one questions script.
    await choose(page, entry);
    const envelope = await page.evaluate((key) => (window as unknown as { APCY_DATA: Record<string, unknown> }).APCY_DATA[key], `${entry.id}/questions`) as {
      kind: string; exam_id: string; exam_hash: string; schema_version: number; payload: { section1: { questions: { id: string }[] } } & Record<string, unknown>;
    };
    expect(envelope).toMatchObject({ kind: 'questions', exam_id: fixture.id, exam_hash: fixture.hash, schema_version: 1 });
    expect(envelope.payload.section1.questions.map(question => question.id)).toEqual(fixture.questionIds);
    expect(envelope.payload.section1.questions).toHaveLength(8);
    expect(scriptsFor(requested, 'questions')).toHaveLength(1);
    expect(await dataKeys(page)).toEqual([...BOOT_KEYS, `${entry.id}/questions`]);
  });

  test('4 answers are not loaded before results', { tag: '@file' }, async ({ page, appUrl }) => {
    test.info().annotations.push({ type: 'limitation', description: 'Results has no screen yet; home opens it only for a finished attempt (home.spec.ts). This asserts that boot, Choose and setup request or register no answer data.' });
    const requested = requestsOf(page);
    await boot(page, appUrl);
    expect(scriptsFor(requested, 'answers')).toEqual([]);
    expect(await dataKeys(page)).not.toContain('fx-mini/answers');
    const entry = miniEntry();
    await choose(page, entry);
    expect(scriptsFor(requested, 'answers'), 'loading questions does not load answers').toEqual([]);
    const keys = await dataKeys(page);
    expect(keys.filter(key => key.endsWith('/answers'))).toEqual([]);
    const payloadHasAnswers = await page.evaluate(key => 'answers' in ((window as unknown as { APCY_DATA: Record<string, { payload: object }> }).APCY_DATA[key].payload), `${entry.id}/questions`);
    expect(payloadHasAnswers, 'the questions payload carries no answer key').toBe(false);
  });

  test('5 the policy refuses inline script, eval, an inline style attribute and fetch', { tag: '@file' }, async ({ page, appUrl, guard }) => {
    const violations = await recordCspViolations(page);
    await boot(page, appUrl);

    const inline = await page.evaluate(() => {
      const script = document.createElement('script');
      script.textContent = 'window.__inlineScriptRan = true';
      document.head.append(script);
      return (window as unknown as { __inlineScriptRan?: boolean }).__inlineScriptRan === true;
    });
    expect(inline, 'inline script must not run').toBe(false);

    // eval and Function are tried by a script the page loads from its own origin: a function run through page.evaluate is
    // exempt from the page's policy, so it would prove nothing. The probe file is synthesised by the test, not shipped.
    await page.route('**/__apcy-probe__.js', route => route.fulfill({ contentType: 'text/javascript', body:
      "const attempt = run => { try { return 'ran:' + String(run()); } catch (error) { return 'refused:' + error.name; } };" +
      "window.__probe = { eval: attempt(() => eval('1 + 1')), fn: attempt(() => new Function('return 2')()) };" }));
    await page.addScriptTag({ url: new URL('__apcy-probe__.js', page.url()).href });
    const probe = await page.evaluate(() => (window as unknown as { __probe: { eval: string; fn: string } }).__probe);
    expect(probe, 'eval and Function must be refused').toEqual({ eval: 'refused:EvalError', fn: 'refused:EvalError' });

    const styled = await page.evaluate(() => {
      document.body.insertAdjacentHTML('beforeend', '<p id="styled" style="color: rgb(255, 0, 0)">styled</p>');
      return getComputedStyle(document.querySelector('#styled')!).color;
    });
    expect(styled, 'an inline style attribute must not apply').not.toBe('rgb(255, 0, 0)');

    const fetches = await page.evaluate(async () => {
      const attempt = (url: string) => fetch(url).then(() => 'allowed', () => 'refused');
      return { external: await attempt('https://example.invalid/csp'), sibling: await attempt('exams/catalog.js') };
    });
    expect(fetches).toEqual({ external: 'refused', sibling: 'refused' });

    const seen = await violations();
    const directives = new Set(seen.map(violation => violation.directive));
    for (const wanted of [/^script-src/, /^style-src/, /^connect-src$/]) expect([...directives].some(directive => wanted.test(directive)), `a ${wanted} violation was reported (saw ${[...directives].join(', ')})`).toBe(true);
    expect(seen.some(violation => violation.blockedURI.includes('example.invalid'))).toBe(true);
    guard.assertNoAttempts(); // the policy refused them before any request left the page
  });

  test('6 no network attempts, and any attempt fails the test', { tag: '@file' }, async ({ page, appUrl, guard }) => {
    // Prove the guard first. A fetch from the app page is refused by the policy before routing, so the seed is made from a
    // page that has no policy; it shares this browser context and therefore the guard.
    const seeder = await page.context().newPage();
    await seeder.goto('about:blank');
    const seeded = await seeder.evaluate(() => fetch('https://example.invalid/seeded', { mode: 'no-cors' }).then(() => 'sent', () => 'aborted'));
    await seeder.close();
    expect(seeded, 'the seeded request was aborted by the guard').toBe('aborted');
    expect(guard.attempts).toEqual(['https://example.invalid/seeded']);
    expect(() => guard.assertNoAttempts()).toThrow(/example\.invalid\/seeded/);
    guard.reset();

    // Then the app itself: boot, reload, and load a data script. The guard must stay empty. A request the policy refuses
    // never reaches the guard, so the boot must also raise no policy violation.
    const violations = await recordCspViolations(page);
    await boot(page, appUrl);
    expect(await violations(), "first boot").toEqual([]);
    await page.reload();
    await expect(page.getByRole('heading', { level: 2, name: HEADING })).toBeVisible();
    await choose(page, readDistCatalogue()[0]);
    guard.assertNoAttempts();
    expect(await violations(), 'the app raised no policy violation while booting').toEqual([]);
  });

  test('7 a storage round-trip', { tag: '@file' }, async ({ page, appUrl }) => {
    test.info().annotations.push({ type: 'limitation', description: 'A test-side entry point drives the real loader, engine and storage adapter until sitting screens ship.' });
    await boot(page, appUrl);
    // This check does not request the guard. A seed must still fail during automatic teardown.
    if (test.info().project.name === 'chromium-file' && process.env.APCY_E2E_SEED_FAILURE === 'chromium-file') {
      const probe = await page.context().newPage();
      await probe.evaluate(() => fetch('http://127.0.0.1:9020/seed', { mode: 'no-cors' }).catch(() => null));
      await probe.close();
    }
    await exerciseStorage(page, appUrl);
  });

  test('8 fonts load by relative URL', { tag: '@file' }, async ({ page, appUrl }) => {
    const requested = requestsOf(page);
    const violations = await recordCspViolations(page);
    await boot(page, appUrl);
    await page.evaluate(() => document.fonts.ready);

    // How the built stylesheets name their sources, read from disk: file:// stylesheets are cross-origin to the page, so
    // their rules cannot be read from inside it. Every source is relative (no scheme, no leading slash, so no data:),
    // there is no local() and each face is WOFF2 (ADR 0002 section 6).
    const manifest = JSON.parse(readFileSync(join(appRoot, 'src', 'assets', 'fonts', 'fonts.json'), 'utf8')) as { roles: Record<string, { faces: unknown[] }> };
    const declared = Object.values(manifest.roles).reduce((sum, role) => sum + role.faces.length, 0);
    for (const name of ['app.css', 'gallery.css'].filter(file => existsSync(join(distDir(), file)))) {
      const stylesheet = readFileSync(join(distDir(), name), 'utf8');
      const blocks = [...stylesheet.matchAll(/@font-face\s*{[^}]*}/g)].map(block => block[0]);
      expect(blocks, `${name} declares every vendored face`).toHaveLength(declared);
      expect(stylesheet, `${name} has no local() source`).not.toMatch(/local\(/);
      for (const block of blocks) {
        const sources = [...block.matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)\s*format\(\s*["']?([^"')]+)["']?\s*\)/g)];
        expect(sources, 'one woff2 source per face').toHaveLength(1);
        expect(sources[0][1], 'font source is a relative URL').not.toMatch(/^([a-z][a-z0-9+.-]*:|\/)/i);
        expect(sources[0][1]).toMatch(/^fonts\/[a-z0-9-]+\/[a-z0-9-]+\.woff2$/);
        expect(sources[0][2]).toBe('woff2');
      }
    }

    // Every face the document declares loads from beside the page, in this serving mode.
    const statuses = await page.evaluate(async () => Promise.all(Array.from(document.fonts).map(face => face.load().then(() => face.status, () => 'error'))));
    expect(statuses).toHaveLength(declared);
    expect(statuses.every(status => status === 'loaded'), `all ${declared} faces loaded (${statuses.join(', ')})`).toBe(true);
    const families = await page.evaluate(() => [...new Set(Array.from(document.fonts).map(face => face.family.replace(/^"|"$/g, '')))].sort());
    expect(families).toEqual(['Noto Sans Math', 'Noto Serif', 'Roboto', 'Roboto Mono']);
    for (const family of families) expect(await page.evaluate(name => document.fonts.check(`16px "${name}"`), family), `${family} is usable`).toBe(true);
    // The UI role is drawn in the vendored face, not a system fallback ahead of it.
    expect(await page.evaluate(() => getComputedStyle(document.body).fontFamily)).toMatch(/^"?Roboto"?, "?Noto Sans Math"?,/);

    const base = new URL('.', page.url()).href;
    const fontRequests = requested.filter(url => /\.woff2(\?|$)/i.test(url));
    expect(fontRequests).toHaveLength(declared);
    expect(fontRequests.every(url => url.startsWith(`${base}fonts/`)), 'each font request stays under the app\'s own fonts/ directory').toBe(true);
    expect(await violations(), 'no font-src or other policy violation').toEqual([]);

    // The development gallery (absent from a release build) draws from the same faces in this serving mode too.
    if (existsSync(join(distDir(), 'gallery.html'))) {
      await page.goto(new URL('gallery.html', page.url()).href);
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      const loaded = await page.evaluate(async () => Promise.all(Array.from(document.fonts).map(face => face.load().then(() => face.status, () => 'error'))));
      expect(loaded.filter(status => status === 'loaded')).toHaveLength(declared);
      expect(await violations(), 'the gallery raised no policy violation').toEqual([]);
    }
    // The formula lab (#342, ADR 0005; development builds only): its formulas are MathML laid out in the vendored math
    // face, loaded beside the page, with the exam's data scripts read by relative path in this serving mode too.
    if (existsSync(join(distDir(), 'gallery-math.html'))) {
      await page.goto(new URL('gallery-math.html', page.url()).href);
      await expect(page.locator('main.MathLab')).toHaveAttribute('data-ready', 'true');
      await page.evaluate(() => document.fonts.ready);
      const screen = page.locator('#screen');
      expect(await screen.locator('math').count()).toBeGreaterThan(0);
      await expect(screen.locator('.Math__fallback'), 'no formula falls back to linear text').toHaveCount(0);
      expect(await screen.locator('math').first().evaluate(math => getComputedStyle(math).fontFamily)).toMatch(/^"?Noto Sans Math"?,/);
      expect(await page.evaluate(() => Array.from(document.fonts).filter(face => face.family.replace(/^"|"$/g, '') === 'Noto Sans Math')
        .map(face => face.status)), 'the math face loaded').toEqual(['loaded']);
      expect(await screen.locator('mfrac').first().evaluate(fraction => {
        const [numerator, denominator] = Array.from(fraction.children);
        return numerator.getBoundingClientRect().bottom <= denominator.getBoundingClientRect().top + 1;
      }), 'a fraction is stacked, so MathML is laid out').toBe(true);
      expect(fontRequests.every(url => url.startsWith(`${base}fonts/`))).toBe(true);
      expect(requested.filter(url => /\.woff2(\?|$)/i.test(url)).every(url => url.startsWith(base)), 'the lab\'s faces load from beside it').toBe(true);
      expect(await violations(), 'the formula lab raised no policy violation').toEqual([]);
    }
  });
});
