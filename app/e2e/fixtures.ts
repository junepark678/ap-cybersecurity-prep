import { test as base, expect, type Locator, type Page } from '@playwright/test';
import { mkdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { installNetworkGuard, type NetworkGuard } from './support/network-guard.ts';
import { fileEntryUrl, outDir } from './support/paths.ts';

export type Serving = 'http' | 'file';
export type CspViolation = { directive: string; blockedURI: string };

type Options = { serving: Serving };
type Fixtures = {
  /** Entry URL of the built app in this project's serving mode. */
  appUrl: string;
  /** Aborts and records every request outside the app (file: only in file mode, the static server over HTTP). */
  guard: NetworkGuard;
  /** Auto fixture: records the engine name and version the test ran against as an annotation (ADR 0002 section 6). */
  engine: void;
  /**
   * Saves a full-page screenshot (given a locator, a screenshot of that element; given 'viewport', of the window as
   * it stands, which is how a fixed modal layer reads) as
   * `<out>/screenshots/<project>/<spec>--<name>.png` (`--repeat-<n>` before `.png` in a repeat of the test) and
   * returns its path.
   */
  shot: (name: string, target?: Locator | 'viewport') => Promise<string>;
};

const slug = (value: string) => value.replace(/[^A-Za-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '');

export const test = base.extend<Fixtures & Options>({
  serving: ['http', { option: true }],
  appUrl: async ({ serving }, use) => {
    const origin = process.env.APCY_HTTP_ORIGIN;
    if (serving === 'http' && !origin) throw new Error('APCY_HTTP_ORIGIN is not set: global setup did not start the static server.');
    await use(serving === 'file' ? fileEntryUrl() : `${origin}/index.html`);
  },
  engine: [async ({ browser }, use, testInfo) => {
    testInfo.annotations.push({ type: 'engine', description: `${browser.browserType().name()} ${browser.version()}` });
    await use();
  }, { auto: true }],
  guard: [async ({ context, serving }, use) => {
    const origin = process.env.APCY_HTTP_ORIGIN;
    const guard = await installNetworkGuard(context, url => serving === 'file' ? url.protocol === 'file:' : url.origin === origin);
    await use(guard);
    guard.assertNoAttempts();
  }, { auto: true }],
  shot: async ({ page }, use, testInfo) => {
    await use(async (name: string, target?: Locator | 'viewport') => {
      const directory = join(outDir(), 'screenshots', slug(testInfo.project.name));
      // A repeat of the test (--repeat-each) writes its own file; within one run of a test a name is still used once.
      const repeat = testInfo.repeatEachIndex ? `--repeat-${testInfo.repeatEachIndex}` : '';
      const path = join(directory, `${slug(testInfo.file.split('/').pop()!.replace(/\.spec\.ts$/, ''))}--${slug(name)}${repeat}.png`);
      if (existsSync(path)) throw new Error(`Screenshot name collision: ${path} was already written in this run`);
      mkdirSync(directory, { recursive: true });
      if (target === 'viewport') await page.screenshot({ path });
      else if (target) await target.screenshot({ path, animations: 'disabled' });
      else await page.screenshot({ path, fullPage: true });
      await testInfo.attach(name, { path, contentType: 'image/png' });
      return path;
    });
  },
});
export { expect };

/** Records `securitypolicyviolation` events in the page from the first script onward (test side only; nothing enters the bundle). */
export async function recordCspViolations(page: Page): Promise<() => Promise<CspViolation[]>> {
  const store: CspViolation[] = [];
  await page.exposeFunction('__recordViolation', (event: CspViolation) => { store.push(event); });
  await page.addInitScript(() => {
    const report = (window as unknown as { __recordViolation: (event: CspViolation) => Promise<void> }).__recordViolation;
    document.addEventListener('securitypolicyviolation', event => {
      void report({ directive: event.effectiveDirective, blockedURI: event.blockedURI });
    });
  });
  return async () => {
    await page.evaluate(() => new Promise<void>(resolve => setTimeout(resolve, 0)));
    return store.slice();
  };
}
