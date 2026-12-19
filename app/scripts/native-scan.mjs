import { writeFile } from 'node:fs/promises';
import path from 'node:path';
import { archiveType, bundleType, withPayload } from './native-archive.mjs';
import { binaryType, checkRuntime, inspectBinary, run } from './native-binary.mjs';
import {
  checkDependency, checkName, checkText, decodeText, readRegular, sha256, staticAsset, walk,
} from './check-no-python-files.mjs';

export function knownResource(name, bytes) {
  // Spike only. Fail on any change to the three new opaque data resources.
  const alpine = new Map([
    ['usr/share/mime/mime.cache', '55bf963befe83997397a57b793c45f7f6e86dcd2881da1ac53584537454b56a6'],
    ['usr/share/icu/78.3/icudt78l.dat', '2b23d1713650c8b6809668465e832f10b9b0b83261c5754f0201b0b125513c5a'],
    ['usr/share/fonts/dejavu/DejaVuSans.ttf', '7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954'],
  ]);
  if (alpine.has(name)) return sha256(bytes) === alpine.get(name);
  // Only the exact NSIS 3.13 wizard image from the pinned tool archive.
  if (name === '$PLUGINSDIR/modern-wizard.bmp') {
    return sha256(bytes) === '3ad2dc318056d0a2024af1804ea741146cfc18cc404649a44610cbf8b2056cf2';
  }
  const magic = bytes.subarray(0, 4).toString('hex');
  return staticAsset(name, bytes) ||
    (/\.icns$/i.test(name) && magic === '69636e73') ||
    (/\.mo$/i.test(name) && ['de120495', '950412de'].includes(magic)) ||
    (/(?:^|\/)girepository-1\.0\/[^/]+\.typelib$/.test(name) &&
      bytes.toString('latin1', 0, 16) === 'GOBJ\nMETADATA\r\n\x1a') ||
    (/\.DS_Store$/.test(name) && bytes.toString('latin1', 4, 8) === 'Bud1') ||
    (/gschemas\.compiled$/.test(name) && bytes.toString('latin1', 0, 8) === 'GVariant') ||
    (/icon-theme\.cache$/.test(name) && magic === '00010000');
}

function checkData(name, file, bytes) {
  const text = bytes.toString('latin1', 0, 8) === 'bplist00' && /\.plist$/i.test(name)
    ? run('plutil', ['-convert', 'xml1', '-o', '-', file]).stdout
    : decodeText(bytes);
  if (text !== null) {
    checkText(name, text);
    if (/(?:^|\/)AppRun$|\.(?:nsi|nsh)$/i.test(name) && !text.trim()) throw new Error('empty launcher: ' + name);
    if (/\.(?:exe|dll|dylib|so(?:\.\d+)*)$/i.test(name)) throw new Error('invalid native file: ' + name);
    return;
  }
  checkRuntime(name, bytes);
  if (!knownResource(name, bytes)) throw new Error('unknown opaque sidecar: ' + name);
}

function inspectTree(root, label, binaries, depth = 0, dmg = false) {
  if (depth > 8) throw new Error('archive nesting limit reached: ' + label);
  return walk(root, async (name, file, bytes) => {
    const location = label + '/' + name;
    const kind = archiveType(bytes);
    if (binaryType(bytes)) {
      binaries[location] = { sha256: sha256(bytes), ...inspectBinary(file, bytes) };
    } else if (!kind) {
      if (/\.(?:zip|tar|gz|7z|rar|cab|deb|dmg|msi|appimage|xz|bz2|zst|tgz)$/i.test(name)) {
        throw new Error('unreadable or unsupported archive: ' + location);
      }
      checkData(name, file, bytes);
    }
    if (kind) {
      await withPayload(file, bytes, kind, async (payload, control) => {
        if (control) await inspectControl(control, location, binaries, depth + 1);
        await inspectTree(payload, location + '!', binaries, depth + 1, kind === 'dmg');
      });
    }
  }, { native: true, dmg });
}

async function inspectControl(root, label, binaries, depth) {
  const text = decodeText(await readRegular(path.join(root, 'control')));
  if (!text || !/^Package:\s*\S+/im.test(text)) throw new Error('missing deb package metadata');
  return inspectTree(root, label + '/control', binaries, depth);
}

function installedPayload(kind, files) {
  if (kind === 'appimage' && !files.AppRun) throw new Error('missing AppImage AppRun');
  if (kind !== 'zip' && kind !== 'dmg') return files;
  // A DMG can also carry Finder layout files, a background and an Applications
  // alias. We inspected those too, but only the .app is copied at installation.
  const plists = Object.keys(files).filter(name => /^[^/]+\.app\/Contents\/Info\.plist$/.test(name));
  if (plists.length !== 1) throw new Error('expected one .app with Info.plist');
  const prefix = plists[0].split('/')[0] + '/';
  return Object.fromEntries(Object.entries(files)
    .filter(([name]) => name.startsWith(prefix))
    .map(([name, hash]) => [name.slice(prefix.length), hash]));
}

export function compareTrees(extracted, installed, differences = []) {
  if (!Array.isArray(differences)) throw new Error('invalid install differences');
  const expected = new Map(differences.map(entry => [entry.path, entry]));
  if (expected.size !== differences.length) throw new Error('duplicate install differences');
  for (const name of new Set([...Object.keys(extracted), ...Object.keys(installed)])) {
    const before = Object.hasOwn(extracted, name) ? extracted[name] : null;
    const after = Object.hasOwn(installed, name) ? installed[name] : null;
    if (before === after) continue;
    const entry = expected.get(name);
    if (entry?.extracted !== before || entry.installed !== after ||
        typeof entry.reason !== 'string' || !entry.reason.trim()) {
      throw new Error('unexplained installed tree difference: ' + name + ' (' + before + ' -> ' + after + ')');
    }
    expected.delete(name);
  }
  if (expected.size) throw new Error('stale install difference: ' + expected.keys().next().value);
}

// The runtime inventory supplies resolved package names and a hash -> component
// name map for this artifact. A stripped binary needs provenance too. Inventory
// generation and licence approval are independent of this scanner.
export function reconcile(inventory, binaries) {
  if (!Array.isArray(inventory.runtime) || inventory.runtime.length === 0 ||
      !inventory.binaries || typeof inventory.binaries !== 'object' || Array.isArray(inventory.binaries)) {
    throw new Error('expected runtime names and binary hashes in inventory');
  }
  inventory.runtime.forEach(checkDependency);
  const remaining = new Set(Object.keys(inventory.binaries));
  for (const [name, binary] of Object.entries(binaries)) {
    if (!Object.hasOwn(inventory.binaries, binary.sha256)) {
      throw new Error('unaccounted binary: ' + name + ' ' + binary.sha256);
    }
    checkDependency(inventory.binaries[binary.sha256]);
    remaining.delete(binary.sha256);
  }
  if (remaining.size) throw new Error('inventory binary missing: ' + remaining.values().next().value);
}

async function input(file) {
  checkName(path.basename(file));
  const bytes = await readRegular(file);
  return { bytes, record: { name: path.basename(file), sha256: sha256(bytes) } };
}

// Allows the inventory producer to enumerate inputs. Only scanNative can produce
// the verified report, once the independently resolved inventory is available.
export async function inspectNative(options) {
  const native = await input(options.native);
  const binaries = { native: { sha256: native.record.sha256, ...inspectBinary(options.native, native.bytes) } };
  if (!options.bundle) return { native: native.record, binaries };

  const bundle = await input(options.bundle);
  const kind = bundleType(options.bundle, bundle.bytes);
  const report = { kind, native: native.record, bundle: bundle.record, binaries };
  const type = { deb: 'ELF', appimage: 'ELF', nsis: 'PE', zip: 'Mach-O', dmg: 'Mach-O' }[kind];
  if (binaries.native.type !== type) throw new Error('native format does not match bundle');
  if (binaryType(bundle.bytes)) {
    binaries.launcher = { sha256: bundle.record.sha256, ...inspectBinary(options.bundle, bundle.bytes) };
  }
  if (kind === 'nsis') {
    if (!options.nsis || !/\.nsi$/i.test(options.nsis)) throw new Error('expected generated NSIS script (--nsis)');
    const script = await input(options.nsis);
    const text = decodeText(script.bytes);
    if (!text || !/^\s*Section\b/im.test(text)) throw new Error('invalid NSIS installer script');
    checkText(script.record.name, text);
    report.nsis = script.record;
  }
  await withPayload(options.bundle, bundle.bytes, kind, async (root, control) => {
    if (control) report.control = await inspectControl(control, 'deb', binaries, 0);
    report.files = await inspectTree(root, 'payload', binaries, 0, kind === 'dmg');
  });
  report.payload = installedPayload(kind, report.files);
  report.installed = await inspectTree(options.installed, 'installed', binaries);
  for (const tree of [report.payload, report.installed]) {
    const matches = Object.entries(tree).some(([name, hash]) => {
      if (hash !== native.record.sha256) return false;
      if (type === 'Mach-O') return /^Contents\/MacOS\/[^/]+$/.test(name);
      if (type === 'PE') return /\.exe$/i.test(name);
      return true;
    });
    if (!matches) throw new Error('native binary missing or changed');
  }
  return report;
}

export async function scanNative(options) {
  const report = await inspectNative(options);
  if (!options.bundle) return report;
  const inventory = await input(options.inventory);
  const resolved = JSON.parse(inventory.bytes.toString('utf8'));
  reconcile(resolved, report.binaries);
  compareTrees(report.payload, report.installed, resolved.differences);
  delete report.payload;
  report.differences = resolved.differences || [];
  report.inventory = inventory.record;
  // Bind the report to the actual files even if a build changed them during extraction.
  await verify(report, options);
  if (options.report) await writeFile(options.report, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  return report;
}

export async function verify(report, options) {
  for (const key of ['bundle', 'native']) {
    const { record } = await input(options[key]);
    if (report[key]?.name !== record.name || report[key].sha256 !== record.sha256) {
      throw new Error(key + ' filename or SHA-256 differs from scan report');
    }
  }
}
