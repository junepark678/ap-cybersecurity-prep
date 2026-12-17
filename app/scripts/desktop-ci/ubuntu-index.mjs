// Authenticated Ubuntu archive indexes for linux-library-bytes.mjs (#132).
//
// Each suite's InRelease must carry a good signature from a pinned Ubuntu
// archive key, checked with gpgv against the build host's Ubuntu keyring. Only
// the text gpgv reports as signed is parsed. Packages and Sources files are
// fetched by hash and must match the signed SHA-256 and size. A .deb counts as
// an Ubuntu package only when its SHA-256 and size appear in one of these
// indexes for its exact name, version and architecture. Its source package
// is then bound to the signed Sources index, and from there to the packaged
// source manifest (SOURCES.json).
//
// The cache directory is untrusted input. It must be a real directory, every
// entry is opened without following links and must be a regular file, and new
// entries are written to a fresh exclusive temporary file, then renamed.

import { spawnSync } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';
import {
  closeSync, constants, fstatSync, lstatSync, mkdirSync, mkdtempSync, openSync, readFileSync, renameSync, rmSync,
  writeFileSync,
} from 'node:fs';
import path from 'node:path';
import { isDeepStrictEqual } from 'node:util';
import { gunzipSync } from 'node:zlib';

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

export const UBUNTU_KEYRING = '/usr/share/keyrings/ubuntu-archive-keyring.gpg';
// Ubuntu Archive Automatic Signing Key (2018) <ftpmaster@ubuntu.com>. Jammy's
// InRelease files are signed by this key alone.
export const UBUNTU_ARCHIVE_KEYS = new Set(['F6ECB3762474EDA9D21B7022871920D1991BC93C']);
export const MIRROR = 'http://archive.ubuntu.com/ubuntu';
// The manifest names descriptors by their canonical archive URL.
const CANONICAL = 'https://archive.ubuntu.com/ubuntu';
export const COMPONENTS = ['main', 'restricted', 'universe', 'multiverse'];
export const POCKETS = ['', '-updates', '-security'];

// Debian control paragraphs. Continuation lines join their field with '\n'.
export function paragraphs(text) {
  const out = [];
  for (const block of text.split(/\n[ \t]*\n/)) {
    if (!block.trim()) continue;
    const fields = {};
    let last = null;
    for (const line of block.split('\n')) {
      if (!line) continue;
      if (/^[ \t]/.test(line)) {
        if (!last) throw new Error('continuation line without a field');
        fields[last] += '\n' + line.trim();
        continue;
      }
      const match = /^([A-Za-z0-9][A-Za-z0-9-]*):[ \t]*(.*)$/.exec(line);
      if (!match) throw new Error('bad control line ' + JSON.stringify(line.slice(0, 80)));
      if (Object.hasOwn(fields, match[1])) throw new Error('repeated field ' + match[1]);
      fields[match[1]] = match[2];
      last = match[1];
    }
    out.push(fields);
  }
  return out;
}

// Verify a clearsigned InRelease and return the signed text only. gpgv reads
// a private copy of `bytes`. Keep the authenticated plaintext on stdout
// separate from the status channel so it cannot introduce a VALIDSIG.
export function verifyRelease(name, bytes, { keyring = UBUNTU_KEYRING, keys = UBUNTU_ARCHIVE_KEYS, gpgv = 'gpgv', work }) {
  const dir = mkdtempSync(path.join(work, 'gpgv-'));
  const file = path.join(dir, 'InRelease');
  try {
    writeFileSync(file, bytes, { flag: 'wx', mode: 0o600 });
    const result = spawnSync(gpgv, ['--keyring', keyring, '--status-fd', '3', '--output', '-', file], {
      encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe', 'pipe'], maxBuffer: 8 * 1024 * 1024,
    });
    if (result.error || result.status !== 0) {
      throw new Error(name + ' has no good signature from the Ubuntu keyring: ' + String(result.error?.message || result.stderr).trim());
    }
    const valid = result.output[3].split('\n').filter(line => line.startsWith('[GNUPG:] VALIDSIG '))
      .map(line => line.trim().split(' ').at(-1).toUpperCase());
    if (!valid.some(fingerprint => keys.has(fingerprint))) {
      throw new Error(name + ' is not signed by a pinned Ubuntu archive key (' + (valid.join(', ') || 'no valid signature') + ')');
    }
    if (!result.stdout.trim()) throw new Error(name + ' has no verified release text');
    return result.stdout;
  } finally {
    rmSync(dir, { recursive: true });
  }
}

// A directory that is really a directory, not a link to one.
function realDirectory(dir) {
  mkdirSync(dir, { recursive: true });
  if (!lstatSync(dir).isDirectory()) throw new Error(dir + ' must be a directory, not a link');
}

// A cache entry's bytes, or null when there is none. A link or any other
// non-regular entry is an error, never followed.
export function readCacheEntry(file) {
  let fd;
  try {
    fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW | (constants.O_NONBLOCK ?? 0));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    if (error.code === 'ELOOP' || error.code === 'EMLINK') throw new Error('cache entry ' + file + ' is a link');
    throw error;
  }
  try {
    if (!fstatSync(fd).isFile()) throw new Error('cache entry ' + file + ' is not a regular file');
    return readFileSync(fd);
  } finally {
    closeSync(fd);
  }
}

// Write a cache entry through a new, exclusively created temporary file (a
// random name, O_EXCL, so an existing file or link there is never opened) and
// rename it over the entry. rename replaces the directory entry itself.
export function writeCacheEntry(file, bytes) {
  const temporary = path.join(path.dirname(file), '.' + path.basename(file) + '.' + randomBytes(12).toString('hex') + '.part');
  writeFileSync(temporary, bytes, { flag: 'wx', mode: 0o644 });
  try {
    renameSync(temporary, file);
  } catch (error) {
    rmSync(temporary, { force: true });
    throw error;
  }
}

// The signed Release fields and SHA-256 list.
export function parseRelease(text, { codename, suite }) {
  const [fields] = paragraphs(text);
  if (!fields) throw new Error('empty Release');
  for (const [key, want] of [['Origin', 'Ubuntu'], ['Label', 'Ubuntu'], ['Codename', codename], ['Suite', suite]]) {
    if (fields[key] !== want) throw new Error('Release ' + key + ' is ' + JSON.stringify(fields[key]) + ', expected ' + want);
  }
  if (fields['Valid-Until'] && Date.parse(fields['Valid-Until']) < Date.now()) throw new Error('Release for ' + suite + ' has expired');
  const files = new Map();
  for (const line of (fields.SHA256 ?? '').split('\n')) {
    const match = /^([0-9a-f]{64})\s+(\d+)\s+(\S+)$/.exec(line.trim());
    if (match) files.set(match[3], { sha256: match[1], size: Number(match[2]) });
  }
  if (!files.size) throw new Error('Release for ' + suite + ' lists no SHA-256 files');
  return { date: fields.Date, byHash: fields['Acquire-By-Hash'] === 'yes', files };
}

// Fetch, or reuse from `cache`, every index named below and verify it.
// `fetchBytes(url)` returns a Buffer; the default uses fetch().
export async function loadIndexes({
  codename, mirror = MIRROR, components = COMPONENTS, pockets = POCKETS, architecture = 'amd64',
  cache, work, keyring, keys, gpgv, fetchBytes = defaultFetch,
}) {
  realDirectory(work);
  const store = cache ?? path.join(work, 'indexes');
  realDirectory(store);
  const get = async (name, url, check) => {
    const file = path.join(store, name);
    const cached = readCacheEntry(file);
    if (cached && (!check || check(cached))) return cached;
    const bytes = await fetchBytes(url);
    if (check && !check(bytes)) throw new Error(url + ' does not match its signed SHA-256 and size');
    writeCacheEntry(file, bytes);
    return bytes;
  };
  const index = { binaries: new Map(), sources: new Map(), releases: {} };
  for (const pocket of pockets) {
    const suite = codename + pocket;
    const base = mirror + '/dists/' + suite + '/';
    // A cached InRelease is always verified again; it is never trusted as is.
    const name = suite + '_InRelease';
    const signed = verifyRelease(name, await get(name, base + 'InRelease', null), { keyring, keys, gpgv, work });
    const release = parseRelease(signed, { codename, suite });
    index.releases[suite] = release.date;
    for (const component of components) {
      for (const [kind, relative] of [['binary', component + '/binary-' + architecture + '/Packages.gz'],
        ['source', component + '/source/Sources.gz']]) {
        const want = release.files.get(relative);
        if (!want) throw new Error('Release for ' + suite + ' does not list ' + relative);
        const url = base + (release.byHash
          ? path.posix.dirname(relative) + '/by-hash/SHA256/' + want.sha256 : relative);
        const check = data => data.length === want.size && sha256(data) === want.sha256;
        const text = gunzipSync(await get('sha256-' + want.sha256, url, check)).toString('utf8');
        const origin = { suite, component };
        if (kind === 'binary') addBinaries(index.binaries, text, origin);
        else addSources(index.sources, text, origin);
      }
    }
  }
  return index;
}

async function defaultFetch(url) {
  const response = await fetch(url, { redirect: 'error' });
  if (!response.ok) throw new Error(url + ': HTTP ' + response.status);
  return Buffer.from(await response.arrayBuffer());
}

export function addBinaries(map, text, origin) {
  for (const fields of paragraphs(text)) {
    const key = fields.Package + '\0' + fields.Version + '\0' + fields.Architecture;
    const source = /^(\S+)(?:\s+\((\S+)\))?$/.exec(fields.Source ?? fields.Package);
    if (!source || !/^[0-9a-f]{64}$/.test(fields.SHA256 ?? '') || !fields.Filename?.startsWith('pool/')) {
      throw new Error('malformed Packages entry ' + fields.Package);
    }
    if (!map.has(key)) map.set(key, []);
    map.get(key).push({
      ...origin, sha256: fields.SHA256, size: Number(fields.Size), filename: fields.Filename,
      source: source[1], sourceVersion: source[2] ?? fields.Version,
    });
  }
}

export function addSources(map, text, origin) {
  for (const fields of paragraphs(text)) {
    const dsc = (fields['Checksums-Sha256'] ?? '').split('\n').map(line => line.trim().split(/\s+/))
      .filter(([, , name]) => name?.endsWith('.dsc'));
    if (dsc.length !== 1 || !fields.Directory?.startsWith('pool/')) throw new Error('malformed Sources entry ' + fields.Package);
    const key = fields.Package + '\0' + fields.Version;
    if (!map.has(key)) map.set(key, []);
    map.get(key).push({ ...origin, sha256: dsc[0][0], url: CANONICAL + '/' + fields.Directory + '/' + dsc[0][2] });
  }
}

function descriptor(index, entry, name) {
  const sources = (index.sources.get(entry.source + '\0' + entry.sourceVersion) ?? []);
  const dsc = new Set(sources.map(item => item.sha256 + ' ' + item.url));
  if (dsc.size !== 1) {
    throw new Error('source ' + entry.source + ' ' + entry.sourceVersion + ' of ' + name + ' has ' + dsc.size + ' signed descriptors');
  }
  return { ...entry, dsc: sources[0] };
}

const entriesFor = (index, { name, version, architecture }) => {
  const entries = index.binaries.get(name + '\0' + version + '\0' + architecture) ?? [];
  if (!entries.length) throw new Error(name + ' ' + version + ' ' + architecture + ' is not in a signed Ubuntu index');
  return entries;
};

// The one index entry a downloaded .deb matches, or an error.
export function bindDeb(index, { name, version, architecture, sha256: hash, size }) {
  const entries = entriesFor(index, { name, version, architecture });
  const match = entries.find(entry => entry.sha256 === hash && entry.size === size);
  if (!match) throw new Error(name + '_' + version + '_' + architecture + '.deb SHA-256 ' + hash + ' is not in a signed Ubuntu index');
  return descriptor(index, match, name);
}

// An installed package that is not downloaded (its files are omitted from the
// image) still has to be the Ubuntu package of that exact name, version and
// architecture, and every signed entry for it must name the same source.
export function bindPackage(index, { name, version, architecture }) {
  const entries = entriesFor(index, { name, version, architecture });
  const sources = new Set(entries.map(entry => entry.source + ' ' + entry.sourceVersion));
  if (sources.size !== 1) throw new Error(name + ' ' + version + ' has entries for ' + [...sources].join(', '));
  return descriptor(index, entries[0], name);
}

// appimage-omitted.json is build evidence only. Pin the bundler bytes and
// exact owner/member for each removed file, including its signed source.
// Which Ubuntu pocket served that same package or descriptor may vary.
export function omissionChanges(omitted, pins) {
  const changes = {};
  for (const [name, record] of Object.entries(omitted)) {
    const { package: pkg, version, architecture, member, bundled, source, sourceVersion, dsc } = record;
    const pin = {
      package: pkg, version, architecture, member, bundled, source, sourceVersion,
      dsc: { sha256: dsc?.sha256, url: dsc?.url },
    };
    if (!isDeepStrictEqual(pins[name], pin)) changes[name] = pin;
  }
  for (const name of Object.keys(pins)) if (!Object.hasOwn(omitted, name)) changes[name] = null;
  return changes;
}

// Each Ubuntu entry in SOURCES.json must match shipped .deb members under
// their signed source. Only shipped files count toward the package list,
// even if the owner also has omitted files (the GdkPixbuf TIFF loader).
export function reconcileManifest(manifest, files, omitted = {}, omissionPins = {}) {
  const problems = [];
  const bySource = new Map();
  const listed = new Map();
  for (const entry of manifest.ubuntu ?? []) {
    const key = entry.name + '\0' + entry.version;
    if (bySource.has(key)) problems.push('manifest lists ' + entry.name + ' ' + entry.version + ' twice');
    if (new Set(entry.packages).size !== entry.packages.length) problems.push('manifest ' + entry.name + ' lists a binary package twice');
    bySource.set(key, { entry, packages: new Set(), files: new Set() });
    const names = Object.keys(entry.files);
    if (!names.length) problems.push('manifest ' + entry.name + ' lists no shipped files');
    for (const name of names) {
      if (listed.has(name)) problems.push('manifest lists ' + name + ' twice');
      listed.set(name, key);
    }
  }
  const licences = manifest.commonLicences ?? {};
  for (const [name, record] of Object.entries(files)) {
    if (Object.hasOwn(omitted, name)) problems.push(name + ' is both shipped and omitted');
    if (Object.hasOwn(licences, name)) {
      if (record.sha256 !== licences[name]) problems.push('common licence ' + name + ' differs from the manifest');
      continue;
    }
    const pkg = record.package.replace(/:.*/, '');
    const key = record.source + '\0' + record.sourceVersion;
    const group = bySource.get(key);
    if (!group) {
      problems.push('shipped ' + name + ' comes from source ' + record.source + ' ' + record.sourceVersion
        + ', which the manifest does not list');
      continue;
    }
    if (listed.get(name) !== key) problems.push('manifest does not list ' + name + ' under ' + record.source);
    if (!group.entry.packages.includes(pkg)) {
      problems.push('manifest ' + record.source + ' does not list binary package ' + pkg + ', which owns shipped ' + name);
    }
    if (!record.dsc || group.entry.sha256 !== record.dsc.sha256 || group.entry.source !== record.dsc.url) {
      problems.push('manifest descriptor for ' + record.source + ' ' + record.sourceVersion + ' differs from the signed Sources index');
    }
    if (record.sha256 !== group.entry.files[name]) problems.push(name + ' package bytes differ from the manifest pin');
    group.packages.add(pkg);
    group.files.add(name);
  }
  for (const name of Object.keys(omitted)) {
    if (Object.hasOwn(licences, name)) problems.push('common licence ' + name + ' was omitted');
    if (listed.has(name)) problems.push('omitted file ' + name + ' is listed in the shipped manifest');
  }
  for (const [name, pin] of Object.entries(omissionChanges(omitted, omissionPins))) {
    if (!pin) problems.push('expected omission ' + name + ' is missing from the report');
    else if (!Object.hasOwn(omissionPins, name)) problems.push('unexpected omission ' + name);
    else problems.push('omitted file ' + name + ' differs from its pinned owner, signed source or bundler bytes');
  }
  for (const name of Object.keys(licences)) if (!files[name]) problems.push('common licence ' + name + ' missing from the image');
  for (const { entry, packages, files: seen } of bySource.values()) {
    for (const name of Object.keys(entry.files)) {
      if (!seen.has(name)) problems.push('manifest file ' + name + ' is not shipped by its owner');
    }
    for (const pkg of entry.packages) {
      if (!packages.has(pkg)) problems.push('manifest package ' + pkg + ' owns no shipped file under ' + entry.name);
    }
  }
  return problems;
}

// What the manifest would list if it followed the report's provenance
// exactly: per source, the binary packages that own shipped files and those
// files' package pins. Omitted files are context only for a shared owner.
export function provenanceManifest(manifest, files, omitted = {}) {
  const licences = manifest.commonLicences ?? {};
  const derived = new Map();
  for (const [name, record] of Object.entries(files)) {
    if (Object.hasOwn(licences, name)) continue;
    const key = record.source + '\0' + record.sourceVersion;
    if (!derived.has(key)) {
      derived.set(key, {
        name: record.source, version: record.sourceVersion, source: record.dsc?.url, sha256: record.dsc?.sha256, owners: {}, files: {},
      });
    }
    const item = derived.get(key);
    const pkg = record.package.replace(/:.*/, '');
    (item.owners[pkg] ??= { shipped: [], omitted: [] }).shipped.push(name);
    item.files[name] = record.sha256;
  }
  for (const [name, record] of Object.entries(omitted)) {
    const item = derived.get(record.source + '\0' + record.sourceVersion);
    item?.owners[record.package.replace(/:.*/, '')]?.omitted.push(name);
  }
  const changes = [];
  const known = new Map((manifest.ubuntu ?? []).map(entry => [entry.name + '\0' + entry.version, entry]));
  for (const [key, item] of [...derived].sort(([a], [b]) => (a < b ? -1 : 1))) {
    const entry = known.get(key);
    const packages = Object.keys(item.owners).sort();
    const listedPackages = entry?.packages ?? [];
    const change = {
      name: item.name, version: item.version,
      addPackages: packages.filter(pkg => !listedPackages.includes(pkg)),
      removePackages: listedPackages.filter(pkg => !packages.includes(pkg)),
      addFiles: Object.keys(item.files).filter(name => !entry || !Object.hasOwn(entry.files, name)).sort(),
      removeFiles: Object.keys(entry?.files ?? {}).filter(name => !Object.hasOwn(item.files, name)).sort(),
      changedPins: Object.keys(item.files).filter(name => entry && Object.hasOwn(entry.files, name) && entry.files[name] !== item.files[name]).sort(),
      descriptor: entry && (entry.source !== item.source || entry.sha256 !== item.sha256) ? { source: item.source, sha256: item.sha256 } : null,
      owners: Object.fromEntries(packages.map(pkg => [pkg, item.owners[pkg]])),
    };
    if (!entry || change.addPackages.length || change.removePackages.length || change.addFiles.length || change.removeFiles.length
      || change.changedPins.length || change.descriptor) {
      changes.push({ ...change, newSource: !entry });
    }
  }
  for (const [key, entry] of known) if (!derived.has(key)) changes.push({ name: entry.name, version: entry.version, removeSource: true });
  return changes;
}
