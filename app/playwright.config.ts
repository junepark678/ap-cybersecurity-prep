import { defineConfig, devices } from '@playwright/test';
import { join } from 'node:path';
import type { Serving } from './e2e/fixtures.ts';
import { outDir } from './e2e/support/paths.ts';

// ADR 0002 section 7 (R20): three required projects and no Firefox. Output lives outside the tree.
const out = outDir();
process.env.APCY_E2E_OUT = out; // workers evaluate this file again; keep them on the same directory

export default defineConfig<{ serving: Serving }>({
  globalSetup: './e2e/global-setup.ts',
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: [['list'], ['html', { outputFolder: join(out, 'report'), open: 'never' }], ['json', { outputFile: join(out, 'results.json') }]],
  outputDir: join(out, 'test-results'),
  timeout: 30_000,
  expect: { timeout: 5_000 },
  use: { trace: 'retain-on-failure', screenshot: 'only-on-failure', video: 'retain-on-failure' },
  projects: [
    // The full suite over the static server.
    { name: 'chromium-http', use: { ...devices['Desktop Chrome'], serving: 'http' } },
    // `file://` from a path with a space and a non-ASCII character: the offline subset, BC path replays and calculator worksheet cases tagged @file (ADR 0002 section 7).
    { name: 'chromium-file', grep: process.env.APCY_SWEEP_QUALIFICATION ? /@(?:qualification-)?file/ : /@file/, use: { ...devices['Desktop Chrome'], serving: 'file' } },
    // The full suite over the static server; Playwright's WebKit is never desktop evidence.
    // Match Chromium's default for paired screenshots. Zoom tests still set their own device scale.
    { name: 'webkit-http', use: { ...devices['Desktop Safari'], deviceScaleFactor: 1, serving: 'http' } },
  ],
});
