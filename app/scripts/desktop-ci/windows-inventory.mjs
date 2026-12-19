// Evidence for the Windows component review. This is deliberately a separate
// diagnostic, never an --inventory input or an alternative to the native scan.
import { lstatSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { withPayload } from '../native-archive.mjs';
import { cargoMetadata, classify, shellPackage } from '../native-inventory-cargo.mjs';
import { sha256 } from '../native-inventory-policy.mjs';
import { components, loader, nsis, template, temporary, uninstaller } from './windows-inputs.mjs';

const app = 'practice-exam.exe';
const notices = 'THIRD-PARTY-LICENSES.txt';
const remove = 'uninstall.exe';

function regular(file) {
  if (!lstatSync(file).isFile()) throw new Error('expected regular file ' + file);
  return readFileSync(file);
}

function hashes(root, prefix = '', result = new Map()) {
  if (!lstatSync(root).isDirectory()) throw new Error('expected directory ' + root);
  for (const name of readdirSync(root).sort()) {
    const file = join(root, name);
    const path = prefix + name;
    if (lstatSync(file).isDirectory()) hashes(file, path + '/', result);
    else result.set(path, sha256(regular(file)));
  }
  return result;
}

export function compareFiles(tree, actual, expected, problems) {
  for (const [path, [, digest]] of Object.entries(expected)) {
    if (!actual.has(path)) problems.push('missing ' + tree + '/' + path);
    else if (digest !== null && actual.get(path) !== digest) problems.push('changed ' + tree + '/' + path);
  }
  return [...actual].map(([path, sha256]) => {
    const component = Object.hasOwn(expected, path) ? expected[path][0] : null;
    if (!component) problems.push('unknown ' + tree + '/' + path);
    return { path, sha256, expectedComponent: component, expectedSha256: component ? expected[path][1] : null };
  });
}

export function reviewNotices(packed, problems) {
  return Object.entries(components).map(([name, { notices, ...info }]) => {
    const evidence = notices.map(([path, prefix, length, digest]) => {
      // Search for complete, byte-identical texts, even when two notices
      // share a heading. A licence name or a URL alone cannot satisfy this.
      let present = false;
      for (let i = packed.indexOf(prefix); i !== -1; i = packed.indexOf(prefix, i + 1)) {
        if (sha256(packed.subarray(i, i + length)) === digest) {
          present = true;
          break;
        }
      }
      if (!present) problems.push('missing exact notice ' + name + '/' + path);
      return { path, sha256: digest, present };
    });
    return { name, ...info, approval: null, notices: evidence };
  });
}

function checkInput(component, actual, expected, problems) {
  if (Array.isArray(expected) ? !expected.includes(actual) : actual !== expected) problems.push('changed ' + component);
  return { sha256: actual, expected };
}

export function scriptInputs(script, problems) {
  const bytes = regular(script);
  // Ignore build paths and the estimated size only. Keep the mode, filenames,
  // version, compression and all action lines in the generated script digest.
  const canonical = bytes.toString('utf8').replaceAll('\r\n', '\n')
    .replace(/^(!define ESTIMATEDSIZE )"[0-9]+"$/m, '$1"SIZE"')
    .replace(/"[^"\r\n$]+[\\/](x86-unicode|src-tauri|practice-exam\.exe|MicrosoftEdgeWebview2Setup\.exe|English\.nsh|THIRD-PARTY-LICENSES\.txt)"$/gm, '"PATH/$1"');
  const includes = hashes(dirname(script));
  includes.delete('installer.nsi');
  const entries = [...includes].sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0);
  return {
    component: template, sha256: sha256(bytes),
    canonical: checkInput('installer.nsi', sha256(canonical),
      'b9570dcf0c730597042cbdb2e03c0fa0c887b48ac4f5c15510dbf2eeb7f83c4a', problems),
    includes: Object.fromEntries(entries),
    // Pin whole sets, so even a single mixed line ending is detected.
    includeSet: checkInput('NSIS includes', sha256(JSON.stringify(entries)), [
      '0dcd3d08ee4eead033c1a192981df2e4b60f0deeaa704d2325532a84a0e4c9af', // LF
      '0caba2a4d2b41b4e37a366f1c8fb050436cb6475af6df703272482ba8d47b1c0', // CRLF
    ], problems),
  };
}

function launcher(path, bytes, problems) {
  // makensis rewrites the PE headers and resources. The raw .text, .rdata
  // and .data sections of Stubs/lzma_solid-x86-unicode remain contiguous.
  return {
    component: nsis, sha256: sha256(bytes),
    sections: checkInput(path + ' NSIS stub', sha256(bytes.subarray(0x400, 0x8600)),
      '2105e947e979aedb2b10da02d7a5c43042f33c22062247435292cc74df81345c', problems),
  };
}

function staticLoader(problems) {
  const metadata = cargoMetadata({ manifest: resolve('src-tauri/Cargo.toml'), target: 'x86_64-pc-windows-msvc' });
  const graph = classify(metadata, shellPackage(metadata));
  const matches = [...graph.runtime.values()].filter(pkg => pkg.name === 'webview2-com-sys');
  if (matches.length !== 1 || matches[0].version !== '0.39.1') throw new Error('unexpected webview2-com-sys version');
  const root = dirname(matches[0].manifest_path);
  return {
    component: loader, crate: 'webview2-com-sys 0.39.1',
    buildScript: checkInput('loader build script', sha256(regular(join(root, 'build.rs'))),
      'deafb36ba38083bd048fadb28b2266a94322bb5a793e85f4c50a040cf3da5c8a', problems),
    linkage: checkInput('MSVC linkage', sha256(regular(join(root, 'src/lib.rs'))),
      '9e8ead3a21710d872bcc1d6ed214af1b91eca24e158733305bb77b1199247ea1', problems),
    library: checkInput('WebView2LoaderStatic.lib', sha256(regular(join(root, 'x64/WebView2LoaderStatic.lib'))),
      '89c6b872783b8f6c3cedbff618adb42082d455c615453ae10cfc753f1e8f25d8', problems),
  };
}

export async function windowsEvidence({ bundle, payload, installed, release, script, diagnostics, noticesFile }) {
  const problems = [];
  const cli = createRequire(import.meta.url)('@tauri-apps/cli/package.json').version;
  if (cli !== '2.13.1') problems.push('unexpected Tauri CLI version ' + cli);
  const report = {
    status: 'unverified', problems, osProvided: ['Shared WebView2 Evergreen Runtime'],
    buildOnly: ['@tauri-apps/cli ' + cli, 'makensis'],
  };
  try {
    const files = hashes(payload);
    report.components = reviewNotices(files.has(notices) ? regular(join(payload, notices)) : Buffer.alloc(0), problems);
    report.script = scriptInputs(script, problems);
    report.installer = launcher('installer', regular(bundle), problems);
    const retained = {
      [app]: ['practice-exam', sha256(regular(join(release, app)))],
      [notices]: ['combined notices', sha256(regular(noticesFile))],
    };
    // The generated uninstaller has no fixed whole-file hash. Check its stub
    // and nested payload below and require an identical installed copy.
    report.payload = compareFiles('payload', files, { ...retained, ...temporary, [remove]: [nsis, null] }, problems);
    report.installed = compareFiles('installed', hashes(installed), { ...retained, [remove]: [nsis, files.get(remove) ?? null] }, problems);
    const path = join(payload, remove);
    const bytes = regular(path);
    report.uninstaller = launcher(remove, bytes, problems);
    await withPayload(path, bytes, 'nsis', root => {
      report.uninstaller.files = compareFiles(remove, hashes(root), uninstaller, problems);
    });
    report.staticLoader = staticLoader(problems);
  } catch (error) {
    problems.push(error.message);
  }
  writeFileSync(join(diagnostics, 'nsis-components-unverified.json'), JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  return report;
}

export function requireWindowsReview(report) {
  const blocked = Object.entries(components)
    .filter(([name]) => !report.components?.some(item => item.name === name && item.approval))
    .map(([name, item]) => name + ' — ' + item.pending);
  if (report.problems.length || blocked.length) {
    throw new Error('Windows component inventory blocked\n' + [...report.problems, ...blocked].join('\n'));
  }
}
