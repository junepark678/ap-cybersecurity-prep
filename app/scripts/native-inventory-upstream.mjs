// Online re-verification of reviewed notice files against their upstream repository (ADR 0002 section 8).
//
// A reviewed notice that a crate does not ship must be a file the crate's own repository holds at the commit the
// published crate records in .cargo_vcs_info.json. The offline evaluation already ties the review to that record;
// this reads the file again from the repository at that exact commit and checks that
//   - its bytes and SHA-256 equal the policy's notice file, and
//   - the crate folder's Cargo.toml at that commit names the same package and version.
// Only reads public files; it sends nothing but the URL.

import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from './native-inventory-policy.mjs';

const MAX_BYTES = 1024 * 1024;

export async function fetchBytes(url, { timeout = 30_000 } = {}) {
  const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(timeout) });
  if (response.status !== 200) throw new Error(url + ': HTTP ' + response.status);
  const bytes = Buffer.from(await response.arrayBuffer());
  if (bytes.length > MAX_BYTES) throw new Error(url + ': larger than 1 MiB');
  return bytes;
}

export const rawUrl = (upstream, file) => {
  const [, owner, repo] = /^https:\/\/github\.com\/([^/]+)\/([^/]+)$/.exec(upstream.repository);
  return 'https://raw.githubusercontent.com/' + owner + '/' + repo + '/' + upstream.commit + '/' + file;
};

// The few Cargo.toml facts needed, read without a TOML parser: the [package] name and version, or the
// workspace inheritance of the version.
export function packageIdentity(toml) {
  const section = name => {
    const lines = [];
    let inside = false;
    for (const line of toml.split(/\r?\n/)) {
      const header = /^\s*\[([^\]]+)\]\s*(?:#.*)?$/.exec(line);
      if (header) inside = header[1].trim() === name;
      else if (inside) lines.push(line);
    }
    return lines.join('\n');
  };
  const pick = (body, key) => new RegExp('^\\s*' + key + '\\s*=\\s*"([^"]*)"', 'm').exec(body)?.[1] ?? null;
  const pkg = section('package');
  const inherits = /^\s*version\s*\.\s*workspace\s*=\s*true\b/m.test(pkg) || /^\s*version\s*=\s*\{\s*workspace\s*=\s*true\s*\}/m.test(pkg);
  return { name: pick(pkg, 'name'), version: pick(pkg, 'version'), inheritsVersion: inherits, workspaceVersion: pick(section('workspace.package'), 'version') };
}

// reviews: [{ name, version, notice: { path, sha256, upstream } }] from the policy. Returns the problems found.
export async function verifyUpstream(reviews, { policyDir, fetchFile = fetchBytes }) {
  const problems = [];
  for (const { name, version, notice } of reviews) {
    const id = name + ' ' + version;
    const { upstream } = notice;
    try {
      const ours = await readFile(path.join(policyDir, notice.path));
      const theirs = await fetchFile(rawUrl(upstream, upstream.file));
      if (sha256(theirs) !== notice.sha256) problems.push(id + ': upstream ' + upstream.file + ' at ' + upstream.commit + ' has SHA-256 ' + sha256(theirs) + ', not the reviewed ' + notice.sha256);
      else if (!ours.equals(theirs)) problems.push(id + ': notice file differs from upstream ' + upstream.file);
      const manifest = (upstream.crateDir ? upstream.crateDir + '/' : '') + 'Cargo.toml';
      const identity = packageIdentity((await fetchFile(rawUrl(upstream, manifest))).toString('utf8'));
      let upstreamVersion = identity.version;
      if (identity.inheritsVersion) {
        upstreamVersion = packageIdentity((await fetchFile(rawUrl(upstream, 'Cargo.toml'))).toString('utf8')).workspaceVersion;
      }
      if (identity.name !== name) problems.push(id + ': upstream ' + manifest + ' at ' + upstream.commit + ' names package ' + JSON.stringify(identity.name));
      else if (upstreamVersion !== version) problems.push(id + ': upstream ' + manifest + ' at ' + upstream.commit + ' is version ' + JSON.stringify(upstreamVersion));
    } catch (error) {
      problems.push(id + ': cannot verify upstream: ' + error.message);
    }
  }
  return problems;
}
