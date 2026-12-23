// Exercise the legacy-only loader against the synthetic repositories in release.test.ts.
import { resolve } from 'node:path';
import { buildApp } from './build-app.mjs';
import { installedExams } from './read-package.ts';

await buildApp({
  release: true,
  isolatedTestRunner: true,
  loadExams: () => installedExams(true, resolve('..')),
});
