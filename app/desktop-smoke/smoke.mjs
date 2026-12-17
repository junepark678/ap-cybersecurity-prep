#!/usr/bin/env node
// The desktop smoke (ADR 0002 section 7): our own W3C WebDriver client driving the
// real Tauri build through `tauri-driver`, in an isolated profile, loopback only,
// with a timeout and teardown. See README.md for the command line and the coverage.
//
//   xvfb-run -a dbus-run-session -- node desktop-smoke/smoke.mjs \
//       --app src-tauri/target/release/practice-exam --report smoke-report.json
//
// Exit status: 0 every check passed (gaps are listed, not failed), 1 a check failed or
// the run timed out, 2 the environment is not usable (nothing was run).

import { createHash, randomUUID } from 'node:crypto';
import { accessSync, constants, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

import { checks } from './checks.mjs';
import { createHarness, which } from './harness.mjs';
import { formatResults, runChecks, summarise } from './kit.mjs';
import { DEV_IDENTIFIER } from './profile.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const appRoot = resolve(here, '..');

export const OPTIONS = {
  app: { type: 'string' },
  'tauri-driver': { type: 'string' },
  'native-driver': { type: 'string' },
  identifier: { type: 'string' },
  'timeout-ms': { type: 'string' },
  report: { type: 'string' },
  'artifacts-dir': { type: 'string' },
  only: { type: 'string' },
  'kill-loss-ms': { type: 'string' },
  'app-export-selector': { type: 'string' },
  'app-import-selector': { type: 'string' },
  'fail-on-gap': { type: 'boolean' },
  'keep-profile': { type: 'boolean' },
  'shared-profile': { type: 'boolean' },
  'reset-dev-profile': { type: 'boolean' },
  list: { type: 'boolean' },
  help: { type: 'boolean', short: 'h' },
};

export const USAGE = `usage: node desktop-smoke/smoke.mjs [options]

  --app <path>                 the development build's binary
                               (APCY_SMOKE_APP; default src-tauri/target/release/practice-exam)
  --tauri-driver <path>        tauri-driver (APCY_SMOKE_TAURI_DRIVER; default: PATH)
  --native-driver <path>       WebKitWebDriver (APCY_SMOKE_NATIVE_DRIVER; default: PATH)
  --identifier <id>            must be ${DEV_IDENTIFIER}
  --timeout-ms <n>             whole-run budget (APCY_SMOKE_TIMEOUT_MS; default 420000)
  --report <file>              write the JSON report here (APCY_SMOKE_REPORT)
  --artifacts-dir <dir>        keep driver logs and the first screenshot here (APCY_SMOKE_ARTIFACTS)
  --only <ids>                 comma-separated check ids or id prefixes, e.g. csp,blob.own-marked
  --kill-loss-ms <n>           most write time a forced kill may lose (default 1500)
  --app-export-selector <css>  the app's own export control (APCY_SMOKE_APP_EXPORT_SELECTOR)
  --app-import-selector <css>  the app's own import file input (APCY_SMOKE_APP_IMPORT_SELECTOR)
  --fail-on-gap                treat a gap as a failure
  --keep-profile               keep the temporary profile folder
  --shared-profile             Windows only: run against the development identifier's own folders
                               (known folders cannot be redirected); a throwaway runner is assumed
  --reset-dev-profile          Windows only: delete an existing development data folder before the run
  --list                       print the check ids and exit
`;

function fail(message) {
  process.stderr.write(`desktop-smoke: ${message}\n`);
  process.exit(2);
}

export async function main(argv = process.argv.slice(2), env = process.env) {
  let parsed;
  try {
    parsed = parseArgs({ args: argv, options: OPTIONS, allowPositionals: false });
  } catch (error) {
    fail(`${error.message}\n${USAGE}`);
  }
  const values = parsed.values;
  if (values.help) {
    process.stdout.write(USAGE);
    return 0;
  }
  if (values.list) {
    for (const check of checks) process.stdout.write(`${check.id}\t${check.title}\n`);
    return 0;
  }

  if (process.platform !== 'linux' && process.platform !== 'win32') {
    fail(`there is no tauri-driver on ${process.platform}; the macOS launch check lives in the desktop-bundle job`);
  }
  const linux = process.platform === 'linux';
  if (!linux && !values['shared-profile']) {
    fail('Windows cannot redirect its profile: pass --shared-profile to run against the development identifier\'s own folders on a throwaway runner');
  }

  const identifier = values.identifier ?? DEV_IDENTIFIER;
  if (identifier !== DEV_IDENTIFIER) fail(`refusing identifier ${identifier}: the smoke runs the development build (${DEV_IDENTIFIER}) only`);

  const appPath = resolve(values.app ?? env.APCY_SMOKE_APP ?? resolve(appRoot, 'src-tauri/target/release/practice-exam'));
  try {
    accessSync(appPath, constants.X_OK);
  } catch {
    fail(`the app binary ${appPath} is missing or not executable (build it with pnpm desktop:dev-build)`);
  }
  // The build must be the development one: its embedded configuration names the .dev identifier.
  if (!readFileSync(appPath).includes(Buffer.from(DEV_IDENTIFIER))) {
    fail(`${appPath} does not embed the identifier ${DEV_IDENTIFIER}: this is not the development build`);
  }

  const driverBin = values['tauri-driver'] ?? env.APCY_SMOKE_TAURI_DRIVER ?? (await which('tauri-driver'));
  if (!driverBin) fail('tauri-driver is not on PATH (cargo install tauri-driver --locked --version 2.2.0)');
  const nativeDriver = values['native-driver'] ?? env.APCY_SMOKE_NATIVE_DRIVER ?? (await which(linux ? 'WebKitWebDriver' : 'msedgedriver'));
  if (!nativeDriver) {
    fail(linux ? 'WebKitWebDriver is not on PATH (Debian and Ubuntu: apt install webkit2gtk-driver)' : 'msedgedriver is not on PATH (use the version that matches the installed WebView2 runtime)');
  }
  if (linux && !env.DISPLAY) fail('DISPLAY is not set: run under xvfb-run -a');
  if (linux && !env.DBUS_SESSION_BUS_ADDRESS) fail('no D-Bus session bus: run under dbus-run-session; the single-instance guard is inert without one');

  const timeoutMs = Number(values['timeout-ms'] ?? env.APCY_SMOKE_TIMEOUT_MS ?? 420_000);
  const killLossMs = Number(values['kill-loss-ms'] ?? 1500);
  const artifacts = values['artifacts-dir'] ?? env.APCY_SMOKE_ARTIFACTS;
  if (artifacts) mkdirSync(resolve(artifacts), { recursive: true });
  const only = values.only ? values.only.split(',').map((text) => text.trim()).filter(Boolean) : undefined;
  const started = Date.now();
  const deadline = started + timeoutMs;

  const harness = await createHarness({
    appPath,
    driverBin,
    nativeDriver,
    token: randomUUID(),
    identifier,
    killLossMs,
    sharedProfile: Boolean(values['shared-profile']),
    resetDevProfile: Boolean(values['reset-dev-profile']),
    logDir: artifacts ? resolve(artifacts) : undefined,
    appExportSelector: values['app-export-selector'] ?? env.APCY_SMOKE_APP_EXPORT_SELECTOR,
    appImportSelector: values['app-import-selector'] ?? env.APCY_SMOKE_APP_IMPORT_SELECTOR,
  });

  let stopped = null;
  const teardown = async () => {
    stopped ??= harness.stop({ keepProfile: Boolean(values['keep-profile']) });
    return stopped;
  };
  const onSignal = (signal) => async () => {
    process.stderr.write(`desktop-smoke: ${signal}, tearing down\n`);
    await teardown();
    process.exit(signal === 'SIGINT' ? 130 : 143);
  };
  process.once('SIGINT', onSignal('SIGINT'));
  process.once('SIGTERM', onSignal('SIGTERM'));
  // A hang inside the driver must not hold the job: tear down and fail once the budget and a grace period pass.
  const watchdog = setTimeout(async () => {
    process.stderr.write(`desktop-smoke: no result after ${timeoutMs} ms, tearing down\n`);
    await teardown();
    process.exit(1);
  }, timeoutMs + 60_000);
  watchdog.unref();

  const results = [];
  let engine = null;
  let capabilities = null;
  try {
    capabilities = await harness.start();
    engine = await harness.engine();
    if (artifacts) {
      try {
        writeFileSync(resolve(artifacts, 'smoke-launch.png'), await harness.ctx.drive.screenshot());
      } catch {
        // evidence only
      }
    }
    const output = await runChecks(checks, harness.ctx, {
      only,
      deadline,
      onResult: (result) => {
        result.notes = harness.ctx.notes.splice(0);
        process.stdout.write(`${formatResults([result]).split('\n')[0]}\n`);
        results.push(result);
      },
    });
    void output;
  } catch (error) {
    results.push({ id: 'run', title: 'the run itself', status: 'fail', detail: `${error.name}: ${error.message}`, ms: 0, notes: [] });
    process.stdout.write(`FAIL run - ${error.message}\n`);
  }

  const teardownReport = await teardown();
  const teardownChecks = [
    {
      id: 'teardown.no-leftovers',
      title: 'no app, webview or driver process outlives the run',
      status: !teardownReport.closeError && teardownReport.leftovers.length === 0 ? 'pass' : 'fail',
      detail: teardownReport.closeError ?? (teardownReport.leftovers.length === 0 ? 'none left' : `leftovers: ${JSON.stringify(teardownReport.leftovers)}`),
    },
    {
      id: 'teardown.profile',
      title: 'the temporary profile is removed',
      status: values['keep-profile'] ? 'skip' : teardownReport.profileRemoved ? 'pass' : 'fail',
      detail: values['keep-profile'] ? `kept at ${teardownReport.profileKept}` : teardownReport.profileRemoved ? 'removed' : 'still present',
    },
    {
      id: 'teardown.real-profile',
      title: 'nothing was written to the real data folder',
      status: teardownReport.realProfileChanges.length === 0 ? 'pass' : 'fail',
      detail: teardownReport.realProfileChanges.length === 0 ? 'no new app folder' : `new: ${teardownReport.realProfileChanges.join(', ')}`,
    },
  ];
  for (const result of teardownChecks) {
    result.ms = 0;
    results.push(result);
    process.stdout.write(`${formatResults([result]).split('\n')[0]}\n`);
  }

  const summary = summarise(results);
  const failed = summary.fail > 0 || (values['fail-on-gap'] && summary.gap > 0);
  process.stdout.write(`${summary.pass} passed, ${summary.fail} failed, ${summary.gap} gaps, ${summary.skip} skipped (${Date.now() - started} ms)\n`);

  const report = {
    schema: 1,
    finishedAt: new Date().toISOString(),
    durationMs: Date.now() - started,
    platform: process.platform,
    node: process.version,
    app: { path: appPath, sha256: createHash('sha256').update(readFileSync(appPath)).digest('hex'), identifier },
    engine,
    driver: { tauriDriver: driverBin, nativeDriver, capabilities },
    options: { timeoutMs, killLossMs, only: only ?? null, failOnGap: Boolean(values['fail-on-gap']) },
    summary,
    results,
    teardown: teardownReport,
  };
  const reportPath = values.report ?? env.APCY_SMOKE_REPORT;
  if (reportPath) {
    mkdirSync(dirname(resolve(reportPath)), { recursive: true });
    writeFileSync(resolve(reportPath), `${JSON.stringify(report, null, 2)}\n`);
  }
  clearTimeout(watchdog);
  return failed ? 1 : 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  main().then(
    (code) => process.exit(code),
    (error) => {
      process.stderr.write(`desktop-smoke: ${error.stack ?? error}\n`);
      process.exit(2);
    },
  );
}
