import { test } from './fixtures.ts';

// Seeded failures that prove the gates bite. Both are inert unless asked for by the environment.

// APCY_E2E_SEED_FAILURE=webkit-http (any project name) makes that project fail, so the workflow can be shown to fail.
test('seeded failure', async ({}, testInfo) => {
  test.skip(process.env.APCY_E2E_SEED_FAILURE !== testInfo.project.name, 'Set APCY_E2E_SEED_FAILURE to a project name to seed a failure there.');
  throw new Error(`Seeded failure in ${testInfo.project.name}`);
});

// APCY_E2E_SEED_NINTH=1 adds a spec without the @file tag. chromium-file must not run it (the project test lists both).
if (process.env.APCY_E2E_SEED_NINTH) {
  test('seeded ninth spec', async ({ page, appUrl }) => {
    await page.goto(appUrl);
  });
}
