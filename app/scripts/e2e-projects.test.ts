import { spawnSync } from 'node:child_process';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

type Suite = { title: string; specs?: { title: string; tests: { projectName: string }[] }[]; suites?: Suite[] };
const root = resolve(import.meta.dirname, '..');

/** `playwright test --list` needs no browser: it reports what each project would run. */
function list(env: Record<string, string> = {}, config?: string): { projects: string[]; tests: Map<string, string[]> } {
  const result = spawnSync(process.execPath, ['node_modules/@playwright/test/cli.js', 'test', '--list', '--reporter=json', ...(config ? ['--config', config] : [])], {
    cwd: root, encoding: 'utf8', env: { ...process.env, ...env, APCY_E2E_OUT: resolve(root, 'node_modules', '.cache', 'e2e-list') },
    // The JSON list is over 1 MiB, spawnSync's default: past it the child is killed with SIGTERM and says nothing.
    maxBuffer: 64 * 1024 * 1024,
  });
  if (result.status !== 0) throw new Error(`playwright --list failed (status ${result.status}, signal ${result.signal}): ${result.stderr}${result.stdout}`);
  const report = JSON.parse(result.stdout) as { config: { projects: { name: string }[] }; suites: Suite[] };
  const tests = new Map<string, string[]>();
  const walk = (suite: Suite) => {
    for (const spec of suite.specs ?? []) for (const test of spec.tests) tests.set(test.projectName, [...(tests.get(test.projectName) ?? []), spec.title]);
    suite.suites?.forEach(walk);
  };
  report.suites.forEach(walk);
  return { projects: report.config.projects.map(project => project.name), tests };
}

describe('playwright projects (ADR 0002 section 7, R20)', () => {
  const plain = list();

  it('has exactly chromium-http, chromium-file and webkit-http, and no Firefox', () => {
    expect(plain.projects).toEqual(['chromium-http', 'chromium-file', 'webkit-http']);
  });

  it('runs exactly the eight enumerated checks from file://', () => {
    const titles = (plain.tests.get('chromium-file') ?? []).filter(title => /^\d+ /.test(title));
    expect(titles).toHaveLength(8);
    expect(titles.map(title => title.split(' ')[0])).toEqual(['1', '2', '3', '4', '5', '6', '7', '8']);
  });

  it('includes exactly one calculator worksheet case for each Unit 1 through Unit 10', () => {
    const titles = (plain.tests.get('chromium-file') ?? []).filter(title => /^Unit .* worksheet\b/.test(title));
    expect(titles).toHaveLength(10);
    expect(titles.map(title => Number(/^Unit (\d+) worksheet\b/.exec(title)?.[1])).sort((a, b) => a - b)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
  });

  it('registers the four opt-in BC replays, the three Trainer bank checks and no other file tests', () => {
    const titles = plain.tests.get('chromium-file') ?? [];
    expect(titles.filter(title => title.startsWith('replays '))).toEqual(
      [2, 3, 4, 5].map(n => `replays bc-${n} through the standalone graphing calculator`),
    );
    expect(titles).toEqual(expect.arrayContaining(['loads and checks every group pack under the policy',
      'names a missing, a cut-short and an altered pack and still loads the rest', 'the Trainer page opens on Start with the fixture packs']));
    expect(titles).toHaveLength(8 + 10 + 4 + 3);
  });

  it('runs the whole suite, eight checks included, in both HTTP projects', () => {
    const http = plain.tests.get('chromium-http') ?? [];
    expect(http.length).toBeGreaterThan(8);
    expect(plain.tests.get('webkit-http')).toEqual(http);
    for (const title of plain.tests.get('chromium-file') ?? []) expect(http).toContain(title);
  });

  it('keeps the release sweep separate and registers exactly five timed sittings and both sizes on each HTTP engine', () => {
    const sweep = list({}, 'playwright.sweep.config.ts');
    expect(sweep.projects).toEqual(['chromium-http', 'webkit-http']);
    for (const project of sweep.projects) {
      const titles = [1, 2, 3, 4, 5].flatMap(slot => [
        `form ${slot} sweep 1920x1080`, `form ${slot} sweep 1366x768`,
        `form ${slot} timed sitting, ${[1, 3, 5].includes(slot) ? 'skip' : 'resume'}`,
      ]);
      expect(sweep.tests.get(project)).toEqual(titles);
      expect(plain.tests.get(project)?.filter(title => titles.includes(title))).toEqual([]);
    }
  });

  it('does not run a seeded ninth spec from file://', () => {
    const seeded = list({ APCY_E2E_SEED_NINTH: '1' });
    expect(seeded.tests.get('chromium-http')).toContain('seeded ninth spec');
    expect(seeded.tests.get('webkit-http')).toContain('seeded ninth spec');
    expect(seeded.tests.get('chromium-file')).not.toContain('seeded ninth spec');
    expect(seeded.tests.get('chromium-file')).toEqual(plain.tests.get('chromium-file'));
  });
});
