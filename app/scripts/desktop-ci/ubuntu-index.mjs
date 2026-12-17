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

import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import path from 'node:path';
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

// Verify a clearsigned InRelease and return the signed text only.
export function verifyRelease(file, { keyring = UBUNTU_KEYRING, keys = UBUNTU_ARCHIVE_KEYS, gpgv = 'gpgv', work }) {
  const output = path.join(work, path.basename(file) + '.verified');
  let status;
  try {
    status = execFileSync(gpgv, ['--keyring', keyring, '--status-fd', '1', '--output', output, file], {
      encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'],
    });
  } catch (error) {
    throw new Error(file + ' has no good signature from the Ubuntu keyring: ' + String(error.stderr || error.message).trim());
  }
  const valid = status.split('\n').filter(line => line.startsWith('[GNUPG:] VALIDSIG '))
    .map(line => line.trim().split(' ').at(-1).toUpperCase());
  if (!valid.some(fingerprint => keys.has(fingerprint))) {
    throw new Error(file + ' is not signed by a pinned Ubuntu archive key (' + (valid.join(', ') || 'no valid signature') + ')');
  }
  return readFileSync(output, 'utf8');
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
  mkdirSync(work, { recursive: true });
  const store = cache ?? path.join(work, 'indexes');
  mkdirSync(store, { recursive: true });
  const get = async (name, url, check) => {
    const file = path.join(store, name);
    if (existsSync(file)) {
      const bytes = readFileSync(file);
      if (!check || check(bytes)) return bytes;
    }
    const bytes = await fetchBytes(url);
    if (check && !check(bytes)) throw new Error(url + ' does not match its signed SHA-256 and size');
    writeFileSync(file + '.part', bytes);
    renameSync(file + '.part', file);
    return bytes;
  };
  const index = { binaries: new Map(), sources: new Map(), releases: {} };
  for (const pocket of pockets) {
    const suite = codename + pocket;
    const base = mirror + '/dists/' + suite + '/';
    // A cached InRelease is always verified again; it is never trusted as is.
    const name = suite + '_InRelease';
    await get(name, base + 'InRelease', null);
    const signed = verifyRelease(path.join(store, name), { keyring, keys, gpgv, work });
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

// The one index entry a downloaded .deb matches, or an error.
export function bindDeb(index, { name, version, architecture, sha256: hash, size }) {
  const entries = index.binaries.get(name + '\0' + version + '\0' + architecture) ?? [];
  if (!entries.length) throw new Error(name + ' ' + version + ' ' + architecture + ' is not in a signed Ubuntu index');
  const match = entries.find(entry => entry.sha256 === hash && entry.size === size);
  if (!match) throw new Error(name + '_' + version + '_' + architecture + '.deb SHA-256 ' + hash + ' is not in a signed Ubuntu index');
  const sources = (index.sources.get(match.source + '\0' + match.sourceVersion) ?? []);
  const dsc = new Set(sources.map(item => item.sha256 + ' ' + item.url));
  if (dsc.size !== 1) {
    throw new Error('source ' + match.source + ' ' + match.sourceVersion + ' of ' + name + ' has ' + dsc.size + ' signed descriptors');
  }
  return { ...match, dsc: sources[0] };
}

// Compare the step's package report with the packaged source manifest
// (appimage-review.json, shipped as SOURCES.json). Hashes in the manifest are
// the bundler's output; `bundled` holds those bytes for each package file.
export function reconcileManifest(manifest, files, removed, bundled) {
  const problems = [];
  const removedSet = new Set(removed);
  const bySource = new Map();
  const listed = new Map();
  for (const entry of manifest.ubuntu ?? []) {
    const key = entry.name + '\0' + entry.version;
    if (bySource.has(key)) problems.push('manifest lists ' + entry.name + ' ' + entry.version + ' twice');
    bySource.set(key, { entry, packages: new Set(), files: new Set() });
    for (const name of Object.keys(entry.files)) {
      if (listed.has(name)) problems.push('manifest lists ' + name + ' twice');
      listed.set(name, key);
    }
  }
  const licences = manifest.commonLicences ?? {};
  for (const [name, record] of Object.entries(files)) {
    const pkg = record.package.replace(/:.*/, '');
    if (Object.hasOwn(licences, name)) {
      if (record.sha256 !== licences[name]) problems.push('common licence ' + name + ' differs from the manifest');
      continue;
    }
    const key = record.source + '\0' + record.sourceVersion;
    const group = bySource.get(key);
    if (!group) {
      problems.push(name + ' comes from source ' + record.source + ' ' + record.sourceVersion + ', which the manifest does not list');
      continue;
    }
    if (listed.get(name) !== key) problems.push('manifest does not list ' + name + ' under ' + record.source);
    if (!group.entry.packages.includes(pkg)) problems.push('manifest ' + record.source + ' does not list binary package ' + pkg);
    if (group.entry.sha256 !== record.dsc.sha256 || group.entry.source !== record.dsc.url) {
      problems.push('manifest descriptor for ' + record.source + ' ' + record.sourceVersion + ' differs from the signed Sources index');
    }
    if (bundled[name] !== group.entry.files[name]) problems.push(name + ' bundler bytes differ from the manifest pin');
    group.packages.add(pkg);
    group.files.add(name);
  }
  for (const name of Object.keys(licences)) if (!files[name]) problems.push('common licence ' + name + ' missing from the image');
  for (const { entry, packages, files: seen } of bySource.values()) {
    const names = Object.keys(entry.files);
    for (const name of names) {
      if (!seen.has(name) && !removedSet.has(name)) problems.push('manifest file ' + name + ' is missing from the image');
    }
    // A listed binary package may be absent only when the omission removed its files.
    const omitted = names.some(name => removedSet.has(name));
    for (const pkg of entry.packages) {
      if (!packages.has(pkg) && !omitted) problems.push('manifest package ' + pkg + ' has no file in the image');
    }
  }
  return problems;
}
