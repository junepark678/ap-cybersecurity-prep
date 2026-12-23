import { integratedRun } from './e2e/support/integrated-run.ts';
import { defineConfig } from '@playwright/test';
import base from './playwright.config.ts';

// Separate from the fixture suite. A release with no forms must fail, never discover zero tests.
export default defineConfig({
  ...base,
  metadata: integratedRun()?.metadata ?? {},
  globalSetup: './e2e/sweep/setup.ts',
  testMatch: '**/sweep/*.pw.ts',
  projects: base.projects!.filter(project => project.name?.endsWith('-http')),
  timeout: 300_000,
  use: { ...base.use, serviceWorkers: 'block', actionTimeout: 5_000 },
});
