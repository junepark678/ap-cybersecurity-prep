import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve } from 'node:path';
import { stripVTControlCharacters } from 'node:util';

const [distArg, outArg, oracleArg] = process.argv.slice(2);
if (!distArg || !outArg || !oracleArg || process.argv.length !== 5) {
  throw new Error('Usage: node app/scripts/qualify-calculator.mjs QUALIFICATION_DIST FRESH_OUTPUT_DIR ORACLE_JSON');
}
const repo = realpathSync(new URL('../..', import.meta.url));
const dist = realpathSync(distArg);
const out = join(realpathSync(dirname(outArg)), relative(dirname(outArg), resolve(outArg)));
const fromRepo = relative(repo, out);
if (!(fromRepo.startsWith('../') || isAbsolute(fromRepo))) throw new Error('Output must be outside the checkout');
const oracle = realpathSync(oracleArg);
const deps = realpathSync(join(repo, 'app/node_modules'));
const manifest = JSON.parse(readFileSync(join(dist, 'QUALIFICATION-ONLY.json'), 'utf8'));
if (manifest.purpose !== 'qualification-only' || manifest.release !== false ||
    !manifest.plans.some(plan => plan.id === 'cyber/1/fx-calc')) throw new Error('Expected a calculator qualification build');
mkdirSync(out);

function run(stage, args, seed = '') {
  const result = spawnSync('podman', [
    'run', '--rm', '--pull=never', '--network', 'none',
    '-v', `${repo}:/src:ro`, '-v', `${deps}:${deps}:ro`, '-v', `${dist}:/qualification:ro`,
    '-v', `${oracle}:/oracle.json:ro`, '-v', `${out}:/proof`,
    '-w', '/src/app', '-e', 'TMPDIR=/proof', '-e', 'APCY_E2E_DIST=/qualification',
    '-e', 'APCY_ME17_ORACLE=/oracle.json', '-e', `APCY_E2E_OUT=/proof/${stage}`, '-e', `APCY_ME17_SEED=${seed}`,
    'localhost/apcy-rc1-e2e:1', 'npx', '--no-install', 'playwright', 'test', ...args,
  ], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
  writeFileSync(join(out, stage + '.log'), (result.stdout ?? '') + (result.stderr ?? ''));
  writeFileSync(join(out, stage + '.exit'), String(result.status) + '\n');
  if (result.error) throw result.error;
  const report = JSON.parse(readFileSync(join(out, stage, 'results.json'), 'utf8'));
  console.log(`${stage} exited ${result.status}. ${join(out, stage, 'results.json')}`);
  return { exit: result.status, report };
}

function positivePassed({ exit, report }, count) {
  const { expected, unexpected, skipped, flaky } = report.stats;
  return exit === 0 && expected === count && unexpected === 0 && skipped === 0 && flaky === 0;
}

function negativeFailed({ exit, report }, title, checksMessage) {
  const { expected, unexpected, skipped, flaky } = report.stats;
  if (exit !== 1 || expected !== 0 || unexpected !== 1 || skipped !== 0 || flaky !== 0) return false;
  const spec = report.suites[0]?.specs[0];
  const result = spec?.tests[0]?.results[0];
  if (spec?.title !== title || result?.status !== 'failed' || result.errors.length !== 1) return false;
  const message = stripVTControlCharacters(result.errors[0].message);
  return checksMessage(message);
}

const config = ['-c', 'playwright.calculator-qualification.config.ts'];
const spec = 'calculator-qualification.pw.ts';
const positive = run('paths', [spec, ...config, '--grep-invert=expanded multiple roots', '--workers=2'], process.env.APCY_ME17_SEED);
if (!positivePassed(positive, 18)) {
  console.error('FAIL: required calculator file cases');
  process.exitCode = 1;
} else {
  const controlsPassed = ['chromium-file', 'webkit-file'].map(project => {
    const suffix = project === 'chromium-file' ? '' : '-webkit';
    const settings = [spec, ...config, `--project=${project}`, '--workers=1'];
    const negative = run(`negative${suffix}`, [...settings, '--grep=standalone scalar'], 'standalone');
    const notesNegative = run(`negative-notes${suffix}`, [...settings, '--grep=standalone points'], 'notes');
    const numericFailed = negativeFailed(negative, 'ME1.7 standalone scalar corpus', message =>
      message.startsWith('Error: ME1.7 seeded numeric assertion\n') && /Received:\s+1(?:\s|$)/.test(message));
    const notesFailed = negativeFailed(notesNegative, 'ME1.7 standalone points corpus', message =>
      message.startsWith('Error: a step function: zero on a stretch, not at a point: notes\n') && message.includes('Array []') && message.includes('"kind": "zero"'));
    return numericFailed && notesFailed;
  });
  if (!controlsPassed.every(Boolean)) {
    console.error('FAIL: negative control did not fail on the expected assertion');
    process.exitCode = 1;
  } else {
    const probes = run('probes', [spec, ...config, '--grep=expanded multiple roots', '--workers=2']);
    const budget = (name, args) => {
      const result = spawnSync(process.execPath, ['scripts/calculator-qualification-budget.mjs', ...args], {
        cwd: join(repo, 'app'), encoding: 'utf8',
      });
      if (result.error) throw result.error;
      writeFileSync(join(out, name + '.json'), result.stdout);
      writeFileSync(join(out, name + '.log'), result.stderr);
      writeFileSync(join(out, name + '.exit'), String(result.status) + '\n');
      return { exit: result.status, ...JSON.parse(result.stdout) };
    };
    const measured = budget('budget', []);
    const overCap = budget('budget-negative', ['--seed-over-cap']);
    const passed = positivePassed(probes, 2) && measured.exit === 0 && overCap.exit === 1 &&
      overCap.total > overCap.limit && overCap.developmentInputs.length === 0;
    console.log(passed ? 'PASS: calculator browser qualification' : 'FAIL: calculator probes or integrated bundle budget');
    if (!passed) process.exitCode = 1;
  }
}
