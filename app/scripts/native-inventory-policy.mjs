// Strict loader for native-inventory.policy.json. The policy is the reviewed
// record: licence tiers, per-crate approvals, per-component approvals and the
// OS-provided components. Unknown keys, wrong types and empty evidence are all
// errors so a typo cannot silently approve something.

import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { parseExpression } from './native-inventory-licence.mjs';

export const FORMATS = ['deb', 'appimage', 'nsis', 'dmg', 'zip'];
export const COMPONENT_KINDS = ['library', 'installer', 'launcher'];
const SHA256 = /^[0-9a-f]{64}$/;
const LICENCE_ID = /^[A-Za-z0-9][A-Za-z0-9.-]*$/;

export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

function object(value, where, required, optional = []) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error(where + ': expected an object');
  for (const key of Object.keys(value)) {
    if (![...required, ...optional].includes(key)) throw new Error(where + ': unknown key ' + key);
  }
  for (const key of required) if (!Object.hasOwn(value, key)) throw new Error(where + ': missing ' + key);
  return value;
}

function text(value, where) {
  if (typeof value !== 'string' || !value.trim() || value !== value.trim()) {
    throw new Error(where + ': expected a non-empty trimmed string');
  }
  return value;
}

function list(value, where, check = text, { empty = false } = {}) {
  if (!Array.isArray(value) || (!empty && !value.length)) throw new Error(where + ': expected a non-empty array');
  const items = value.map((item, index) => check(item, where + '[' + index + ']'));
  if (new Set(items.map(item => JSON.stringify(item))).size !== items.length) throw new Error(where + ': duplicate entries');
  return items;
}

const licenceId = (value, where) => {
  if (!LICENCE_ID.test(text(value, where)) || value.endsWith('+')) throw new Error(where + ': invalid licence id');
  return value;
};
const formats = (value, where) => list(value, where, (item, at) => {
  if (!FORMATS.includes(item)) throw new Error(at + ': unknown format ' + item);
  return item;
});
const relative = (value, where) => {
  text(value, where);
  if (value.includes('\\') || path.posix.isAbsolute(value) || value.split('/').includes('..') ||
      path.posix.normalize(value) !== value) {
    throw new Error(where + ': expected a normalized relative path');
  }
  return value;
};

// A file the reviewer read: its location, which root it is relative to, and its hash.
// root "policy" is relative to the policy file; the others to an extracted tree.
function evidence(value, where) {
  object(value, where, ['path', 'sha256'], ['root']);
  relative(value.path, where + '.path');
  if (!SHA256.test(value.sha256)) throw new Error(where + '.sha256: expected lowercase SHA-256');
  const root = value.root ?? 'payload';
  if (!['payload', 'installed', 'policy'].includes(root)) throw new Error(where + '.root: unknown root ' + root);
  return { root, path: value.path, sha256: value.sha256 };
}

function crate(value, where) {
  object(value, where, ['name', 'version', 'applied', 'basis', 'unmodified'], ['expression', 'texts', 'notice']);
  text(value.name, where + '.name');
  text(value.version, where + '.version');
  list(value.applied, where + '.applied', licenceId);
  text(value.basis, where + '.basis');
  if (value.unmodified !== true) throw new Error(where + '.unmodified: must be true; modified crates are not approved');
  if (value.expression !== undefined) parseExpression(text(value.expression, where + '.expression'));
  if (value.texts !== undefined) {
    object(value.texts, where + '.texts', Object.keys(value.texts));
    for (const [name, hash] of Object.entries(value.texts)) {
      if (!SHA256.test(hash) || /[\\/]/.test(name)) throw new Error(where + '.texts.' + name + ': invalid evidence');
    }
  }
  if (value.notice !== undefined) value.notice = notice(value.notice, where + '.notice');
  return value;
}

const GITHUB = /^https:\/\/github\.com\/([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+)$/;
const COMMIT = /^[0-9a-f]{40}$/;

// Where a notice file a crate does not ship itself came from. Exactly one of:
//   upstream: the file at an exact commit of the crate's own repository. The commit and the folder must equal the
//     crate's published .cargo_vcs_info.json, and the file must sit in that folder or one above it.
//   sibling: byte-identical to a licence text another locked crate ships (checked against that crate's files).
// An unprovenanced notice file is an error: a reviewer's own text would be an unreviewed exception.
function notice(value, where) {
  // `root` is what an earlier parse of the same object added; only "policy" is meaningful here.
  object(value, where, ['path', 'sha256'], ['upstream', 'sibling', 'root']);
  if (value.root !== undefined && value.root !== 'policy') throw new Error(where + '.root: a notice file is read from the policy folder');
  const { upstream, sibling, root: _root, ...file } = value;
  if ((upstream === undefined) === (sibling === undefined)) throw new Error(where + ': needs exactly one of upstream or sibling');
  const checked = { ...evidence({ root: 'policy', ...file }, where) };
  if (upstream !== undefined) {
    object(upstream, where + '.upstream', ['repository', 'repositoryDeclared', 'commit', 'file'], ['crateDir']);
    if (!GITHUB.test(text(upstream.repository, where + '.upstream.repository'))) {
      throw new Error(where + '.upstream.repository: expected https://github.com/OWNER/REPO');
    }
    if (typeof upstream.repositoryDeclared !== 'boolean') throw new Error(where + '.upstream.repositoryDeclared: expected boolean');
    if (!COMMIT.test(upstream.commit)) throw new Error(where + '.upstream.commit: expected a 40-hex commit');
    relative(upstream.file, where + '.upstream.file');
    if (upstream.crateDir !== undefined) relative(upstream.crateDir, where + '.upstream.crateDir');
    const dir = path.posix.dirname(upstream.file);
    const crateDir = upstream.crateDir ?? '';
    if (dir !== '.' && crateDir !== dir && !crateDir.startsWith(dir + '/')) {
      throw new Error(where + '.upstream.file: must be in the crate folder or a folder above it');
    }
    checked.upstream = upstream;
  } else {
    object(sibling, where + '.sibling', ['crate', 'version', 'file']);
    text(sibling.crate, where + '.sibling.crate');
    text(sibling.version, where + '.sibling.version');
    if (/[\\/]/.test(text(sibling.file, where + '.sibling.file'))) throw new Error(where + '.sibling.file: expected a file name');
    checked.sibling = sibling;
  }
  return checked;
}

function component(value, where) {
  object(value, where, ['id', 'name', 'kind', 'formats', 'licences', 'approval', 'unmodified', 'copyright'],
    ['version', 'files', 'source', 'optional']);
  text(value.id, where + '.id');
  text(value.name, where + '.name');
  if (value.version !== undefined) text(value.version, where + '.version');
  if (!COMPONENT_KINDS.includes(value.kind)) throw new Error(where + '.kind: unknown kind ' + value.kind);
  formats(value.formats, where + '.formats');
  parseExpression(text(value.licences, where + '.licences'));
  text(value.approval, where + '.approval');
  if (value.unmodified !== true) throw new Error(where + '.unmodified: must be true; modified components are not approved');
  value.copyright = list(value.copyright, where + '.copyright', evidence);
  if (value.kind === 'launcher') {
    if (value.files !== undefined) throw new Error(where + ': a launcher is the bundle file itself and takes no files');
  } else {
    list(value.files, where + '.files', relative);
  }
  if (value.source !== undefined) text(value.source, where + '.source');
  if (value.optional !== undefined && typeof value.optional !== 'boolean') throw new Error(where + '.optional: expected boolean');
  return value;
}

export function parsePolicy(raw) {
  const where = 'policy';
  object(raw, where, ['schema', 'permissive', 'extended', 'copyleft', 'libraries', 'exceptions', 'registries', 'crates',
    'components', 'osProvided', 'installDifferences']);
  if (raw.schema !== 1) throw new Error('policy.schema: expected 1');
  const policy = {
    permissive: list(raw.permissive, 'policy.permissive', licenceId),
    extended: list(raw.extended, 'policy.extended', licenceId, { empty: true }),
    copyleft: list(raw.copyleft, 'policy.copyleft', licenceId, { empty: true }),
    libraries: list(raw.libraries, 'policy.libraries', licenceId, { empty: true }),
    exceptions: object(raw.exceptions, 'policy.exceptions', Object.keys(raw.exceptions)),
    registries: list(raw.registries, 'policy.registries'),
    crates: list(raw.crates, 'policy.crates', crate, { empty: true }),
    components: list(raw.components, 'policy.components', component, { empty: true }),
    osProvided: list(raw.osProvided, 'policy.osProvided', (item, at) => {
      object(item, at, ['name', 'formats', 'provider', 'basis'], ['package']);
      text(item.name, at + '.name');
      formats(item.formats, at + '.formats');
      text(item.provider, at + '.provider');
      text(item.basis, at + '.basis');
      if (item.package !== undefined) text(item.package, at + '.package');
      return item;
    }, { empty: true }),
    installDifferences: list(raw.installDifferences, 'policy.installDifferences', (item, at) => {
      object(item, at, ['path', 'formats', 'reason']);
      relative(item.path.replaceAll('*', 'x'), at + '.path');
      formats(item.formats, at + '.formats');
      text(item.reason, at + '.reason');
      return item;
    }, { empty: true }),
  };
  for (const [name, licences] of Object.entries(policy.exceptions)) {
    list(licences, 'policy.exceptions.' + name, licenceId);
  }
  const ids = [...policy.permissive, ...policy.extended, ...policy.libraries];
  if (new Set(ids).size !== ids.length) throw new Error('policy: a licence appears in more than one tier');
  for (const id of policy.copyleft) {
    if (!ids.includes(id)) throw new Error('policy.copyleft: ' + id + ' is not in any tier');
  }
  const keys = policy.crates.map(item => item.name + '@' + item.version);
  if (new Set(keys).size !== keys.length) throw new Error('policy.crates: duplicate name and version');
  const componentIds = policy.components.map(item => item.id);
  if (new Set(componentIds).size !== componentIds.length) throw new Error('policy.components: duplicate id');
  return policy;
}

export async function loadPolicy(file) {
  let raw;
  try {
    raw = JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    throw new Error('cannot read policy ' + file + ': ' + error.message);
  }
  return parsePolicy(raw);
}
