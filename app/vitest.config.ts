import { configDefaults, defineConfig } from 'vitest/config';
// Playwright specs under e2e/ are run by `playwright test`, never by Vitest.
export default defineConfig({ test: { environment: 'node', include: ['src/**/*.test.ts', 'scripts/**/*.test.ts'], exclude: [...configDefaults.exclude, 'e2e/**', 'dist/**'] } });
