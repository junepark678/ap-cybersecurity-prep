import { defineConfig, devices } from '@playwright/test';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const outputDir = process.env.APCY_E2E_OUT ?? join(tmpdir(), 'apcy-e2e');
const distDir = process.env.APCY_E2E_DIST ?? join(__dirname, 'dist');
const fileRoot = pathToFileURL(join(outputDir, 'fixture build ü')).href.replace(/\/$/, '');
process.env.APCY_FILE_FIXTURE = fileRoot.slice('file://'.length);
process.env.APCY_REQUIREMENTS_DIR ??= join(__dirname, 'e2e', 'fixtures');

export default defineConfig({
  globalSetup: './e2e/global-setup.mjs',
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { outputFolder: join(outputDir, 'report'), open: 'never' }]],
  outputDir: join(outputDir, 'test-results'),
  timeout: 30_000,
  expect: { timeout: 5_000 },
  use: {
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    ...[
      { name: 'chromium-1920', viewport: { width: 1920, height: 1080 } },
      { name: 'chromium-1366', viewport: { width: 1366, height: 768 } },
      { name: 'chromium-1280', viewport: { width: 1280, height: 800 } },
    ].map(({ name, viewport }) => ({
      name,
      use: { ...devices['Desktop Chrome'], browserName: 'chromium' as const, viewport,
        baseURL: 'http://127.0.0.1:4173' },
      testIgnore: /file\.spec\.ts/,
    })),
    ...[
      { name: 'chromium-file-1920', viewport: { width: 1920, height: 1080 } },
      { name: 'chromium-file-1366', viewport: { width: 1366, height: 768 } },
      { name: 'chromium-file-1280', viewport: { width: 1280, height: 800 } },
    ].map(({ name, viewport }) => ({
      name,
      testMatch: /file\.spec\.ts/,
      use: { ...devices['Desktop Chrome'], browserName: 'chromium' as const, viewport },
    })),
    ...[
      { name: 'webkit-1920', viewport: { width: 1920, height: 1080 } },
      { name: 'webkit-1366', viewport: { width: 1366, height: 768 } },
      { name: 'webkit-1280', viewport: { width: 1280, height: 800 } },
    ].map(({ name, viewport }) => ({
      name,
      testIgnore: /file\.spec\.ts/,
      use: { ...devices['Desktop Safari'], browserName: 'webkit' as const, viewport, baseURL: 'http://127.0.0.1:4173' },
      retries: 0,
    })),
  ],
  webServer: [
    { command: `node e2e/static-server.mjs "${distDir}" 4173`, url: 'http://127.0.0.1:4173', reuseExistingServer: !process.env.CI, timeout: 15_000 },
  ],
});
