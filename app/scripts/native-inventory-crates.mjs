// Per-crate approval evidence and the Rust section of THIRD-PARTY-LICENSES.txt.

import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { elect } from './native-inventory-licence.mjs';
import { sha256 } from './native-inventory-policy.mjs';

const LICENCE_FILE = /^(?:licen[cs]e|copying|notice|copyright|unlicense)(?:[-_. ].*)?$/i;
const LICENCE_DIR = /^licen[cs]es?$/i;
const MAX_TEXT = 1024 * 1024;
const CRATES_IO = ['registry+https://github.com/rust-lang/crates.io-index', 'sparse+https://index.crates.io/'];

function decode(bytes, where) {
  if (bytes.length > MAX_TEXT) throw new Error(where + ': licence file is larger than 1 MiB');
  const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes).replace(/^﻿/, '');
  return text.replace(/\r\n?/g, '\n');
}

// The licence texts a published crate carries, from its unpacked source.
export async function crateTexts(dir) {
  const found = [];
  const entries = await readdir(dir, { withFileTypes: true });
  for (const entry of entries.sort((a, b) => a.name.localeCompare(b.name))) {
    if (entry.isFile() && LICENCE_FILE.test(entry.name)) found.push(entry.name);
    if (entry.isDirectory() && LICENCE_DIR.test(entry.name)) {
      for (const inner of (await readdir(path.join(dir, entry.name), { withFileTypes: true }))
        .sort((a, b) => a.name.localeCompare(b.name))) {
        if (inner.isFile()) found.push(entry.name + '/' + inner.name);
      }
    }
  }
  const texts = [];
  for (const name of found) {
    const bytes = await readFile(path.join(dir, name));
    texts.push({ file: name, sha256: sha256(bytes), text: decode(bytes, name) });
  }
  return texts;
}

const sameSet = (left, right) => {
  const a = Object.keys(left).sort();
  const b = Object.keys(right).sort();
  return a.length === b.length && a.every((key, index) => key === b[index] && left[key] === right[key]);
};

export function provision(pkg, checksum) {
  if (!CRATES_IO.includes(pkg.source)) return { registry: pkg.source, sha256: checksum };
  return {
    registry: pkg.source,
    page: 'https://crates.io/crates/' + pkg.name + '/' + pkg.version,
    archive: 'https://static.crates.io/crates/' + pkg.name + '/' + pkg.name + '-' + pkg.version + '.crate',
    sha256: checksum,
  };
}

const repositoryKey = value => String(value).trim().replace(/\/+$/, '').replace(/\.git$/, '').toLowerCase();

// Offline half of upstream verification: the crate's own published VCS record must name the commit and folder the
// reviewed notice was taken from, and the repository must be the one the crate declares (or the review must say the
// crate declares none). The online half, native-inventory-upstream.mjs, re-reads the file at that commit.
async function checkUpstream(pkg, upstream, fail) {
  let vcs = null;
  try {
    vcs = JSON.parse(await readFile(path.join(path.dirname(pkg.manifest_path), '.cargo_vcs_info.json'), 'utf8'));
  } catch {
    fail('notice provenance needs the crate\'s .cargo_vcs_info.json, which is missing or unreadable');
    return;
  }
  if (vcs?.git?.sha1 !== upstream.commit) {
    fail('reviewed notice is from commit ' + upstream.commit + ' but the published crate records ' + JSON.stringify(vcs?.git?.sha1));
  }
  if ((vcs?.path_in_vcs ?? '') !== (upstream.crateDir ?? '')) {
    fail('reviewed notice is for folder ' + JSON.stringify(upstream.crateDir ?? '') + ' but the published crate records ' +
      JSON.stringify(vcs?.path_in_vcs ?? ''));
  }
  if (upstream.repositoryDeclared) {
    if (!pkg.repository || repositoryKey(pkg.repository) !== repositoryKey(upstream.repository)) {
      fail('reviewed repository ' + upstream.repository + ' differs from the declared ' + JSON.stringify(pkg.repository ?? null));
    }
  } else if (pkg.repository) {
    fail('review says the crate declares no repository but it declares ' + pkg.repository);
  }
}

// Approve one locked third-party crate or record why it cannot ship. Permissive
// crates that carry their own texts need no review. A crate that needs an
// extended licence, or ships no text at all, needs a pinned, reviewed entry.
export async function evaluateCrate(pkg, { lock, policy, policyDir, problems }) {
  const id = pkg.name + ' ' + pkg.version;
  const fail = message => problems.push(id + ': ' + message);
  if (pkg.source === null) fail('path dependency outside the workspace');
  else if (!policy.registries.includes(pkg.source)) fail('source not approved: ' + pkg.source);
  const locked = lock.get([pkg.name, pkg.version, pkg.source ?? ''].join('\0'));
  if (!locked) fail('not in Cargo.lock');
  else if (pkg.source && !/^[0-9a-f]{64}$/.test(locked.checksum ?? '')) fail('Cargo.lock has no checksum');

  const review = policy.crates.find(item => item.name === pkg.name && item.version === pkg.version);
  if (review?.expression && pkg.license && review.expression !== pkg.license) {
    fail('reviewed expression differs from the published licence ' + JSON.stringify(pkg.license));
  }
  const expression = pkg.license ?? review?.expression ?? null;
  let applied = [];
  let tier = null;
  if (!expression) {
    fail('no SPDX licence expression' + (pkg.license_file ? ' (only license-file ' + pkg.license_file + ')' : ''));
  } else {
    try {
      ({ applied, tier } = elect(expression, {
        tiers: [{ name: 'permissive', ids: policy.permissive }, { name: 'extended', ids: policy.extended }],
        exceptions: policy.exceptions,
      }));
    } catch (error) {
      fail(error.message);
    }
  }

  let texts = [];
  try {
    texts = await crateTexts(path.dirname(pkg.manifest_path));
  } catch (error) {
    fail('cannot read licence files: ' + error.message);
  }
  const have = Object.fromEntries(texts.map(item => [item.file, item.sha256]));
  if (tier) {
    if (review && !sameSet(Object.fromEntries(applied.map(item => [item, 1])),
      Object.fromEntries(review.applied.map(item => [item, 1])))) {
      fail('review approves ' + review.applied.join(' AND ') + ' but the licence resolves to ' + applied.join(' AND '));
    }
    if (tier !== 'permissive' && !review) {
      fail(applied.join(' AND ') + ' needs a reviewed policy entry with the licence texts it was approved on ' +
        JSON.stringify(have));
    }
    if (review?.texts && !sameSet(review.texts, have)) {
      fail('licence texts differ from the reviewed evidence ' + JSON.stringify(have));
    }
    if (tier !== 'permissive' && review && !review.texts && texts.length) {
      fail('review lacks pinned licence texts ' + JSON.stringify(have));
    }
  }
  let notice = texts;
  if (!texts.length && tier) {
    if (!review?.notice) {
      fail('ships no licence text; add a reviewed notice file to the policy');
    } else {
      const bytes = await readFile(path.join(policyDir, review.notice.path)).catch(() => null);
      if (!bytes) fail('reviewed notice file is missing: ' + review.notice.path);
      else if (sha256(bytes) !== review.notice.sha256) fail('reviewed notice file changed: ' + review.notice.path + ' ' + sha256(bytes));
      else {
        notice = [{
          file: review.notice.path, sha256: review.notice.sha256, text: decode(bytes, review.notice.path),
          source: review.notice.upstream
            ? review.notice.upstream.file + ' at ' + review.notice.upstream.repository + ' commit ' + review.notice.upstream.commit
            : review.notice.sibling.file + ' shipped by ' + review.notice.sibling.crate + ' ' + review.notice.sibling.version,
        }];
        if (review.notice.upstream) await checkUpstream(pkg, review.notice.upstream, fail);
      }
    }
  } else if (review?.notice && texts.length) {
    fail('the crate ships licence text, so its reviewed notice file is not used; remove the notice from the review');
  }
  return {
    record: {
      name: pkg.name, version: pkg.version, id: 'cargo:' + pkg.name + '@' + pkg.version,
      expression, applied, tier,
      approval: tier === 'permissive' && !review ? 'permissive allowlist (ADR 0001 section 7)'
        : review ? review.basis : null,
      reviewed: Boolean(review),
      notice: notice.map(item => ({ file: item.file, sha256: item.sha256 })),
      noticeSource: !texts.length && review?.notice ? (review.notice.upstream ? { upstream: review.notice.upstream }
        : { sibling: review.notice.sibling }) : null,
      source: provision(pkg, locked?.checksum ?? null),
    },
    texts: notice,
  };
}

// A sibling notice must be byte-identical to a licence file that another locked runtime crate really ships.
// Returns [{ name, version, message }] for each crate whose sibling evidence does not hold.
export function checkSiblings(evaluated) {
  const found = [];
  for (const { record, texts } of evaluated) {
    const sibling = record.noticeSource?.sibling;
    if (!sibling) continue;
    const source = evaluated.find(item => item.record.name === sibling.crate && item.record.version === sibling.version);
    const shipped = source?.texts.find(item => item.file === sibling.file && !item.source);
    const issue = message => found.push({ name: record.name, version: record.version, message });
    if (!source) issue('sibling crate ' + sibling.crate + ' ' + sibling.version + ' is not in the graph');
    else if (!shipped) issue(sibling.crate + ' does not ship ' + sibling.file);
    else if (shipped.sha256 !== texts[0]?.sha256) issue('notice differs from ' + sibling.crate + ' ' + sibling.file + ' (' + shipped.sha256 + ')');
  }
  return found;
}

const compareCrate = (a, b) => a.name.localeCompare(b.name) || a.version.localeCompare(b.version, 'en', { numeric: true });

// The text appended to THIRD-PARTY-LICENSES.txt. Deterministic for a given inventory.
export function renderNotices(shell, evaluated, copyleft) {
  const crates = [...evaluated].sort((a, b) => compareCrate(a.record, b.record));
  const groups = new Map();
  for (const { record, texts } of crates) {
    for (const item of texts) {
      const hash = sha256(item.text.trimEnd());
      const group = groups.get(hash) ?? { text: item.text, files: new Set(), users: [] };
      group.files.add(item.source ? item.source : item.file);
      group.users.push(record.name + ' ' + record.version);
      groups.set(hash, group);
    }
  }
  const lines = [
    'RUST CRATES LINKED INTO THE DESKTOP SHELL',
    '=========================================',
    '',
    shell.name + ' ' + shell.version + ' links the ' + crates.length + ' third-party Rust crates listed below. Each is the unmodified',
    'crate published on crates.io, pinned by the checksum in Cargo.lock. Each is used under the licence named for it.',
    '',
    'CRATES',
    '------',
  ];
  for (const { record } of crates) {
    lines.push('', record.name + ' ' + record.version,
      '  Licence: ' + record.expression,
      '  Used under: ' + record.applied.join(' AND '),
      '  Source: ' + (record.source.page ?? record.source.registry) + ' (sha256 ' + record.source.sha256 + ')');
    if (record.applied.some(id => copyleft.includes(id))) {
      lines.push('  Source Code Form (unmodified, ' + record.applied.filter(id => copyleft.includes(id)).join(', ') + '): ' +
        (record.source.archive ?? record.source.registry));
    }
  }
  lines.push('', '', 'LICENCE AND NOTICE TEXTS', '------------------------');
  let number = 0;
  for (const group of [...groups.values()].sort((a, b) => [...a.files][0].localeCompare([...b.files][0]) ||
    a.text.localeCompare(b.text))) {
    lines.push('', '[' + ++number + '] ' + [...group.files].sort().join(', '), 'Used by: ' + group.users.join('; '), '',
      group.text.trimEnd(), '', '-'.repeat(78));
  }
  return lines.join('\n') + '\n';
}
