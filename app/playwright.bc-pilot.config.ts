import { integratedRun } from './e2e/support/integrated-run.ts';
import { defineConfig, devices } from '@playwright/test';
import { join } from 'node:path';
import type { Serving } from './e2e/fixtures.ts';
import { outDir } from './e2e/support/paths.ts';

const out = outDir();
process.env.APCY_E2E_OUT = out;
export default defineConfig<{ serving: Serving }>({
  metadata: integratedRun()?.metadata ?? {},
  globalSetup: './e2e/global-setup.ts', testDir: './e2e', fullyParallel: false, forbidOnly: true, retries: 0,
  reporter: [['list'], ['json', { outputFile: join(out, 'results.json') }]], outputDir: join(out, 'test-results'),
  timeout: 120_000, expect: { timeout: 8_000 }, use: { trace: 'retain-on-failure' },
  projects: [
    { name: 'chromium-bc-pilot', testMatch: 'bc-pilot.pw.ts', use: { ...devices['Desktop Chrome'], serving: 'http' } },
    { name: 'webkit-bc-pilot', testMatch: 'bc-pilot.pw.ts', use: { ...devices['Desktop Safari'], deviceScaleFactor: 1, serving: 'http' } },
  ],
});
