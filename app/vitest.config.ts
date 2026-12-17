import { configDefaults, defineConfig } from 'vitest/config';
import { installedExams } from './scripts/read-package.ts';
// Playwright specs under e2e/ are run by `playwright test`, never by Vitest.
export default defineConfig(async () => ({
  define: (await installedExams()).define,
  test: { environment: 'node', include: ['src/**/*.test.ts', 'scripts/**/*.test.ts'], exclude: [...configDefaults.exclude, 'e2e/**', 'dist/**'] }
}));
