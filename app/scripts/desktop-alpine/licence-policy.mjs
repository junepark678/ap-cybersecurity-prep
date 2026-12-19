// Licence gate for the Alpine AppImage (#132).
//
//   node licence-policy.mjs <alpine-packages.tsv> [policy.json] [cargo-metadata.json]
//
// Input is the per-package table licenses.sh builds from the apk database, and
// optionally `cargo metadata` for the musl target. Each package's SPDX
// expression must be satisfiable from the policy's allowlist. Anything else
// fails: an identifier that is not allowed, an expression that does not parse
// ("custom", "Public Domain"), or an override that no longer matches what
// Alpine declares. Overrides are the only reviewed-by-hand part: one line per
// package whose Alpine field covers more than the files we ship.

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { elect } from '../native-inventory-licence.mjs';

const [tablePath, policyPath = fileURLToPath(new URL('licence-policy.json', import.meta.url)), cargoPath] = process.argv.slice(2);
if (!tablePath) throw new Error('usage: node licence-policy.mjs <alpine-packages.tsv> [policy.json] [cargo-metadata.json]');
const policy = JSON.parse(readFileSync(policyPath, 'utf8'));
const tiers = [{ name: 'allowed', ids: policy.allowed }];
const exceptions = policy.exceptions ?? {};

// Alpine sometimes lists identifiers with no operator; read that as AND.
function normalise(field) {
  const words = field.trim().split(/\s+/);
  const out = [];
  const operand = (word) => word !== undefined && !['AND', 'OR', 'WITH', '('].includes(word.toUpperCase()) ;
  const operandStart = (word) => word !== undefined && !['AND', 'OR', 'WITH', ')'].includes(word.toUpperCase());
  for (let i = 0; i < words.length; i += 1) {
    out.push(words[i]);
    if (operand(words[i]) && words[i] !== '(' && operandStart(words[i + 1]) && words[i + 1] !== ')') out.push('AND');
  }
  return out.join(' ');
}

const rows = readFileSync(tablePath, 'utf8').trim().split('\n').slice(1).map((line) => {
  const [name, version, origin, license, commit, url, files] = line.split('\t');
  return { name, version, origin, license, commit, url, files: Number(files) };
});
const failures = [];
const report = [];
const used = new Set();
for (const row of rows) {
  const override = policy.packages?.[row.name];
  let expression = normalise(row.license);
  let source = 'apk';
  if (override) {
    used.add(row.name);
    if (override.declared !== row.license) {
      failures.push(`${row.name}: override is stale (Alpine now declares ${JSON.stringify(row.license)}, the override was written for ${JSON.stringify(override.declared)})`);
      continue;
    }
    expression = override.applied;
    source = 'override';
  }
  try {
    const { applied } = elect(expression, { tiers, exceptions });
    report.push({ ...row, applied: applied.join(' AND '), source });
  } catch (error) {
    failures.push(`${row.name} ${row.version}: ${error.message}`);
  }
}
for (const name of Object.keys(policy.packages ?? {})) {
  if (!used.has(name)) failures.push(`${name}: override names a package that is not shipped`);
}

let crates = 0;
if (cargoPath) {
  const metadata = JSON.parse(readFileSync(cargoPath, 'utf8'));
  const crateTiers = [{ name: 'allowed', ids: policy.crates.allowed }];
  const reached = new Set(metadata.resolve.nodes.map((node) => node.id));
  for (const pkg of metadata.packages) {
    if (!reached.has(pkg.id) || pkg.source === null) continue;   // not built for this target, or the app itself
    crates += 1;
    try { elect(pkg.license ?? '', { tiers: crateTiers, exceptions: policy.crates.exceptions ?? {} }); }
    catch (error) { failures.push(`crate ${pkg.name} ${pkg.version}: ${error.message}`); }
  }
}

const tally = new Map();
for (const row of report) for (const id of row.applied.split(' AND ')) tally.set(id, (tally.get(id) ?? 0) + 1);
console.log(`${rows.length} Alpine packages, ${report.length} accepted (${report.filter((row) => row.source === 'override').length} by override)${cargoPath ? `, ${crates} crates checked` : ''}`);
console.log([...tally].sort((a, b) => b[1] - a[1]).map(([id, count]) => `${id} ${count}`).join(', '));
if (failures.length) {
  console.error(`\n${failures.length} not accepted:`);
  for (const failure of failures) console.error('  ' + failure);
  process.exit(1);
}
