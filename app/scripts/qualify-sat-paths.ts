import { spawnSync } from 'node:child_process';
import { closeSync, mkdirSync, openSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative } from 'node:path';
import { pathToFileURL } from 'node:url';
import { stripVTControlCharacters } from 'node:util';

type Stage = 'paths' | 'regressions' | 'negative';
type Outcome = { exit: number | null; seededAssertionFailed?: boolean };

export function qualifies(run: (stage: Stage) => Outcome): boolean {
  if (run('paths').exit !== 0 || run('regressions').exit !== 0) return false;
  const negative = run('negative');
  return negative.exit === 1 && negative.seededAssertionFailed === true;
}

function seededAssertionFailed(out: string): boolean {
  type Report = {
    stats: { expected: number; unexpected: number; skipped: number; flaky: number };
    suites: { specs: { title: string; tests: { results: { status: string; errors: { message: string }[] }[] }[] }[] }[];
  };
  const report = JSON.parse(readFileSync(join(out, 'results.json'), 'utf8')) as Report;
  const { expected, unexpected, skipped, flaky } = report.stats;
  if (expected !== 0 || unexpected !== 1 || skipped !== 0 || flaky !== 0) return false;
  const spec = report.suites[0]?.specs[0];
  const result = spec?.tests[0]?.results[0];
  if (!spec?.title.startsWith('ST0.4 upper-lower') || result?.status !== 'failed' || result.errors.length !== 1) return false;
  const error = stripVTControlCharacters(result.errors[0].message);
  return error.startsWith('Error: distinct presented items\n') && /Expected: 99\nReceived: 98/.test(error);
}

function main(distArg: string | undefined, outArg: string | undefined) {
  if (!distArg || !outArg) throw new Error('Usage: node app/scripts/qualify-sat-paths.ts QUALIFICATION_DIST FRESH_OUTPUT_DIR');
  const repo = realpathSync(new URL('../..', import.meta.url));
  const dist = realpathSync(distArg);
  const deps = realpathSync(join(repo, 'app/node_modules'));
  const out = join(realpathSync(dirname(outArg)), relative(dirname(outArg), outArg));
  const fromRepo = relative(repo, out);
  if (!(fromRepo.startsWith('../') || isAbsolute(fromRepo))) throw new Error('Output must be outside the checkout');
  mkdirSync(out);
  const projects = ['--project=chromium-http', '--project=webkit-http', '--workers=6'];
  const specs: Record<Stage, string[]> = {
    paths: ['sat-paths.spec.ts', ...projects, '--repeat-each=3'],
    regressions: ['sat-modules.spec.ts', 'plan-transitions.spec.ts', 'qualification-isolation.spec.ts', ...projects],
    negative: ['sat-paths.spec.ts', '--project=chromium-http', '--grep', 'upper-lower', '--workers=1'],
  };
  const passed = qualifies(stage => {
    const seed = stage === 'negative' ? 'upper-lower' : stage === 'paths' ? process.env.APCY_ST04_SEED_FAILURE ?? '' : '';
    const log = join(out, stage + '.log');
    const fd = openSync(log, 'w');
    let exit: number | null;
    try {
      const result = spawnSync('podman', [
        'run', '--rm', '--network', 'none', '-v', `${repo}:/src:ro`,
        '-v', `${deps}:${deps}:ro`, '-v', `${dirname(dist)}:/qualification:ro`, '-v', `${out}:/proof`,
        '-w', '/src/app', '-e', 'TMPDIR=/proof', '-e', 'APCY_E2E_DIST=/qualification/dist',
        '-e', 'APCY_SWEEP_QUALIFICATION=/qualification/compiled', '-e', `APCY_E2E_OUT=/proof/${stage}`,
        '-e', `APCY_ST04_SEED_FAILURE=${seed}`, 'localhost/apcy-rc1-e2e:1',
        'npx', '--no-install', 'playwright', 'test', ...specs[stage],
      ], { stdio: ['ignore', fd, fd] });
      exit = result.status;
      if (result.error) throw result.error;
    } finally {
      closeSync(fd);
    }
    writeFileSync(join(out, stage + '.exit'), String(exit) + '\n');
    console.log(`${stage} exited ${exit}. ${log}`);
    return { exit, seededAssertionFailed: stage === 'negative' && exit === 1 && seededAssertionFailed(join(out, stage)) };
  });
  console.log(passed ? 'PASS' : 'FAIL');
  if (!passed) process.exitCode = 1;
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  try {
    main(process.argv[2], process.argv[3]);
  } catch (error) {
    console.error('FAIL', error);
    process.exitCode = 1;
  }
}
