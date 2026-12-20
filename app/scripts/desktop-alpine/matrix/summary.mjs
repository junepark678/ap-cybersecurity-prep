// Prints the launch-matrix table from the result.json files (#132) and exits
// non-zero if any run is missing or has a failed check. usage: summary.mjs <matrix dir> <run>...
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';

const [dir, ...runs] = process.argv.slice(2);
let bad = 0;
const rows = [['run', 'checks', 'window ms', 'painted ms', 'RSS MiB', 'foreign code', 'failed']];
for (const run of runs) {
  const file = path.join(dir, run, 'result.json');
  const skip = path.join(dir, run, 'skipped.txt');
  if (existsSync(skip)) { rows.push([run, 'skipped', '', '', '', '', 'no DRM render node']); continue; }
  if (!existsSync(file)) { bad += 1; rows.push([run, 'no result', '', '', '', '', 'see log.txt']); continue; }
  const result = JSON.parse(readFileSync(file, 'utf8'));
  const checks = Object.entries(result.checks);
  const failed = checks.filter(([, value]) => !value.pass).map(([name]) => name);
  if (failed.length > 0 || checks.length === 0) bad += 1;
  const t = result.timings ?? {};
  const p = result.processes ?? {};
  rows.push([run, `${checks.length - failed.length}/${checks.length}`, t.windowMs ?? '', t.paintedMs ?? '',
    p.rssMib ?? '', p.foreignCode ? (p.foreignCode.length === 0 ? 'none' : String(p.foreignCode.length)) : '?', failed.join('; ')]);
}
const width = rows[0].map((_, column) => Math.max(...rows.map((row) => String(row[column]).length)));
for (const row of rows) console.log(row.map((cell, column) => String(cell).padEnd(width[column])).join('  ').trimEnd());
process.exit(bad === 0 ? 0 : 1);
