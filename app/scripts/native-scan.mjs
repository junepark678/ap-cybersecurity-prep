import { writeFile } from 'node:fs/promises';
import path from 'node:path';
import { archiveType, bundleType, withPayload } from './native-archive.mjs';
import { binaryType, checkRuntime, inspectBinary } from './native-binary.mjs';
import {
  checkDependency, checkName, checkText, decodeText, readRegular, sha256, staticAsset, walk,
} from './check-no-python-files.mjs';

// Xlib's locale alias table uses a legacy encoding. Keep its exact APK bytes
// reviewed. The other Alpine resources have dedicated paths and format headers.
const x11Alias = '0a38697633b994e98d9c60d4669b3b22009c60516b91a4c702c00777e8991613';

export function knownResource(name, bytes) {
  const magic = bytes.subarray(0, 4).toString('hex');
  return staticAsset(name, bytes) ||
    (/\.mo$/i.test(name) && ['de120495', '950412de'].includes(magic)) ||
    (/(?:^|\/)girepository-1\.0\/[^/]+\.typelib$/.test(name) &&
      bytes.toString('latin1', 0, 16) === 'GOBJ\nMETADATA\r\n\x1a') ||
    (/gschemas\.compiled$/.test(name) && bytes.toString('latin1', 0, 8) === 'GVariant') ||
    (/icon-theme\.cache$/.test(name) && magic === '00010000') ||
    (name === 'usr/share/X11/locale/locale.alias' && sha256(bytes) === x11Alias) ||
    (/^usr\/share\/fonts\/dejavu\/DejaVu[A-Za-z-]*\.ttf$/.test(name) && magic === '00010000') ||
    (/^usr\/share\/icons\/Adwaita\/cursors\/[^/]+$/.test(name) && magic === '58637572') ||
    (/^usr\/share\/icu\/\d+\.\d+\/icudt\d+l\.dat$/.test(name) && bytes.subarray(2, 4).toString('hex') === 'da27') ||
    (name === 'usr/share/mime/magic' && bytes.toString('latin1', 0, 12) === 'MIME-Magic\0\n') ||
    (name === 'usr/share/mime/treemagic' && bytes.toString('latin1', 0, 16) === 'MIME-TreeMagic\0\n') ||
    (name === 'usr/share/mime/mime.cache' && magic === '00010002');
}

export function checkData(name, bytes) {
  const text = decodeText(bytes);
  if (text !== null) {
    checkText(name, text);
    if (/(?:^|\/)AppRun$/i.test(name) && !text.trim()) throw new Error('empty launcher: ' + name);
    if (/\.(?:exe|dll|dylib|so(?:\.\d+)*)$/i.test(name)) throw new Error('invalid native file: ' + name);
    return;
  }
  checkRuntime(name, bytes);
  if (!knownResource(name, bytes)) throw new Error('unknown opaque sidecar: ' + name);
}

function inspectTree(root, label, binaries, depth = 0) {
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
      checkData(name, bytes);
    }
    if (kind) {
      await withPayload(file, bytes, kind, payload => inspectTree(payload, location + '!', binaries, depth + 1));
    }
  }, { native: true });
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
  binaries.launcher = { sha256: bundle.record.sha256, ...inspectBinary(options.bundle, bundle.bytes) };
  report.files = await withPayload(options.bundle, bundle.bytes, kind, root => inspectTree(root, 'payload', binaries));
  if (!report.files.AppRun) throw new Error('missing AppImage AppRun');
  report.installed = await inspectTree(options.installed, 'installed', binaries);
  for (const tree of [report.files, report.installed]) {
    if (tree['usr/bin/practice-exam'] !== native.record.sha256) throw new Error('native binary missing or changed');
  }
  return report;
}

export async function scanNative(options) {
  const report = await inspectNative(options);
  if (!options.bundle) return report;
  const inventory = await input(options.inventory);
  const resolved = JSON.parse(inventory.bytes.toString('utf8'));
  reconcile(resolved, report.binaries);
  compareTrees(report.files, report.installed, resolved.differences);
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
