import { defineConfig } from '@playwright/test';
import type { Serving } from './e2e/fixtures';
import config from './playwright.config';

const chromium = config.projects!.find(project => project.name === 'chromium-file')!;
const webkit = config.projects!.find(project => project.name === 'webkit-http')!;

export default defineConfig<{ serving: Serving }>({
  ...config,
  testMatch: '**/calculator-qualification.pw.ts',
  projects: [
    { ...chromium, grep: undefined },
    { ...webkit, name: 'webkit-file', use: { ...webkit.use, serving: 'file' } },
  ],
});
