// Run from app/ on a fresh runner. Only the verified output directory is uploaded.
import assert from 'node:assert/strict';
import {
  copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync,
} from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { withPayload, bundleType } from '../native-archive.mjs';
import { checksums, install, one, run } from './install.mjs';
import { checkCatalogue, checkPackedNotices, expected, launch } from './release.mjs';
import { requireWindowsReview, windowsEvidence } from './windows-inventory.mjs';

const { RUNNER_TEMP, APCY_RUST_NOTICES, GITHUB_SHA } = process.env;
const output = join(RUNNER_TEMP, 'desktop');
const evidence = join(output, 'evidence');
const mac = process.platform === 'darwin';
const windows = process.platform === 'win32';
const release = resolve('src-tauri/target', mac ? 'universal-apple-darwin' : '', 'release');
const targets = mac ? ['aarch64-apple-darwin', 'x86_64-apple-darwin']
  : [windows ? 'x86_64-pc-windows-msvc' : 'x86_64-unknown-linux-gnu'];
const graph = ['--manifest', 'src-tauri/Cargo.toml', ...targets.flatMap(target => ['--target', target])];
const script = (name, ...args) => run(process.execPath, ['scripts/' + name + '.mjs', ...args]);
const scan = (...args) => script('check-no-python', ...args);
const licence = 'THIRD-PARTY-LICENSES.txt';

async function verifyOne(format, bundle, work) {
  console.log('Checking ' + format + ' ' + basename(bundle));
  const bytes = readFileSync(bundle);
  assert.equal(bundleType(bundle, bytes), format);
  const inventory = join(output, format + '-inventory.json');
  const report = join(output, format + '-verification.json');
  const folder = join(work, format);
  mkdirSync(folder);
  const nsis = windows ? one(release, '**/*.nsi') : undefined;

  // Inventory the extraction and a separate installation. Release the mount
  // before the no-Python scanner independently reopens the final package.
  const { native, application, installed, reviewError } = await withPayload(bundle, bytes, format, async (payload, control) => {
    const result = install(format, bundle, payload, folder);
    const { installed, native, application } = result;
    // Keep diagnostics even if the packed notices, launch or independent
    // scanner subsequently fail. Never pass this evidence as an inventory.
    const components = windows && await windowsEvidence({
      bundle, payload, installed, release, script: nsis, evidence, noticesFile: join(output, licence),
    });
    checkPackedNotices(readFileSync(join(output, licence), 'utf8'), readFileSync(APCY_RUST_NOTICES, 'utf8'),
      one(installed, '**/' + licence));
    scan('--native', native);
    if (mac) {
      run(join(work, 'mac-launch'), [application, join(evidence, format), ...expected]);
    } else {
      await launch(application, format, evidence);
    }
    const failures = [];
    if (windows) {
      try {
        requireWindowsReview(components);
      } catch (error) {
        failures.push(error);
      }
    }
    try {
      script('native-inventory', ...graph, '--native', native, '--format', format, '--bundle', bundle,
        '--payload', payload, '--installed', installed, ...(control ? ['--control', control] : []),
        '--output', inventory, '--expect-notices', APCY_RUST_NOTICES);
    } catch (error) {
      failures.push(error);
    }
    return failures.length ? { ...result, reviewError: new AggregateError(failures, 'inventory blocked') } : result;
  });
  if (reviewError) {
    // Preserve the complete list of files and imports for component review even
    // when the policy blocks distribution. This is never a verification report.
    const { inspectNative } = await import('../native-scan.mjs');
    const inspection = await inspectNative({ native, bundle, installed, nsis }).catch(error => {
      throw new AggregateError([reviewError, error], 'inventory and independent inspection failed');
    });
    writeFileSync(join(evidence, format + '-unverified.json'), JSON.stringify(inspection, null, 2) + '\n');
    throw reviewError;
  }
  scan('--native', native, '--bundle', bundle, '--installed', installed, '--inventory', inventory, '--report', report,
    ...(nsis ? ['--nsis', nsis] : []));
  return { native, application, bundle, report };
}

async function verify() {
  script('check-release-content', 'dist');
  scan('dist');
  checkCatalogue(readFileSync('dist/exams/catalog.js', 'utf8'));
  scan('--native', join(release, windows ? 'practice-exam.exe' : 'practice-exam'));
  copyFileSync(join('dist', licence), join(output, licence));
  const work = mkdtempSync(join(RUNNER_TEMP, 'installer-'));
  try {
    if (mac) run('xcrun', ['swiftc', 'scripts/desktop-ci/mac-launch.swift', '-o', join(work, 'mac-launch')]);
    const formats = mac ? ['dmg', 'zip'] : windows ? ['nsis'] : ['deb', 'appimage'];
    const files = { nsis: 'nsis/*.exe', dmg: 'dmg/*.dmg', deb: 'deb/*.deb', appimage: 'appimage/*.AppImage' };
    const verified = [];
    const errors = [];
    for (const format of formats) {
      let bundle;
      if (format === 'zip') {
        const app = verified[0].application;
        bundle = join(output, basename(app) + '.zip');
        run('ditto', ['-c', '-k', '--keepParent', app, bundle]);
      } else {
        const built = one(join(release, 'bundle'), files[format]);
        bundle = join(output, basename(built));
        if (format === 'appimage') {
          // Only the independently reopened image may enter verification or upload.
          const { main: restoreLibraries } = await import('./linux-library-bytes.mjs');
          const staging = join(work, 'ubuntu');
          try {
            await restoreLibraries([
              '--appdir', one(join(release, 'bundle'), 'appimage/*.AppDir'),
              '--appimage', built, '--output', bundle, '--work', staging,
              '--report', join(evidence, 'appimage-provenance.json'),
            ]);
          } catch (error) {
            const corrections = join(staging, 'manifest-corrections.json');
            if (existsSync(corrections)) copyFileSync(corrections, join(evidence, 'manifest-corrections.json'));
            throw error;
          }
        } else {
          copyFileSync(built, bundle);
        }
      }
      try {
        verified.push(await verifyOne(format, bundle, work));
      } catch (error) {
        // The Linux formats are independent. Collect both sets of diagnostics
        // even if, for example, a deb dependency still needs review.
        if (mac) throw error; // The ZIP is derived from the installed DMG.
        errors.push(error);
      }
    }
    if (errors.length) throw new AggregateError(errors, 'installer verification failed');
    // Verify names and hashes again at the upload boundary, after every launch.
    for (const { native, bundle, report } of verified) {
      scan('--verify', report, '--native', native, '--bundle', bundle);
    }
    writeFileSync(join(output, 'verification.json'), JSON.stringify({
      commit: GITHUB_SHA, targets, formats, catalogue: 'empty pending #96',
      verified: verified.map(item => basename(item.report)),
    }, null, 2) + '\n', { flag: 'wx' });
    const sums = checksums(output, '**/*');
    console.log(sums);
    writeFileSync(join(output, 'SHA256SUMS'), sums, { flag: 'wx' });
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

switch (process.argv[2]) {
  case 'notices':
    mkdirSync(output);
    mkdirSync(evidence);
    script('native-inventory-rust-notices', ...graph, '--output', APCY_RUST_NOTICES);
    break;
  case 'tools': {
    const hashes = checksums(join(release, 'bundle/appimage/tools'), '*');
    console.log(hashes);
    assert.match(hashes, /  linuxdeploy-plugin-appimage.*\.AppImage\n/, 'continuous AppImage plugin missing');
    writeFileSync(join(evidence, 'bundler-tools.sha256'), hashes, { flag: 'wx' });
    break;
  }
  case 'verify':
    await verify();
    break;
  default:
    throw new Error('usage: bundles.mjs notices|tools|verify');
}
