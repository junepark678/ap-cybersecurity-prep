import { integratedRun } from './support/integrated-run.ts';
import { createHash } from 'node:crypto';
import { cp, mkdir, readdir, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { join, relative } from 'node:path';
import { startStaticServer } from './static-server.ts';
import { distDir, fileRootDir, outDir, runId } from './support/paths.ts';
import { prepareTrainerBanks } from './support/trainer-bank.ts';

async function listFiles(root: string, directory = root): Promise<string[]> {
  const found: string[] = [];
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) found.push(...await listFiles(root, path));
    else found.push(relative(root, path));
  }
  return found.sort();
}
const digest = async (path: string) => createHash('sha256').update(await readFile(path)).digest('hex');

export default async function globalSetup() {
  const dist = distDir();
  for (const required of ['index.html', 'app.js', 'exams/catalog.js']) {
    try { await stat(join(dist, required)); }
    catch { throw new Error(`${join(dist, required)} is missing: run \`pnpm build\` before the browser tests (APCY_E2E_DIST selects another build).`); }
  }
  const candidate = integratedRun();
  if (candidate) {
    const names = await listFiles(dist);
    if (JSON.stringify(names) !== JSON.stringify(Object.keys(candidate.files).sort()))
      throw new Error('Browser build inventory differs from the candidate');
    for (const name of names) if (await digest(join(dist, name)) !== candidate.files[name])
      throw new Error(`Browser build differs from the candidate at ${name}`);
  }
  const out = outDir();
  // Empty only the directories this harness owns, so a reused APCY_E2E_OUT cannot leak an earlier run into this one.
  for (const owned of ['coverage', 'screenshots', 'file root', 'test-results', 'report']) await rm(join(out, owned), { recursive: true, force: true });
  await rm(join(out, 'results.json'), { force: true });
  await mkdir(out, { recursive: true });
  await writeFile(join(out, 'run.json'), `${JSON.stringify({ runId: runId(), ...candidate?.metadata, startedAt: new Date().toISOString(), dist }, null, 2)}\n`);

  // file:// mode runs from a copy of dist in a path with a space and a non-ASCII character; prove it is the same build.
  const destination = fileRootDir();
  await mkdir(destination, { recursive: true });
  await cp(dist, destination, { recursive: true });
  const source = await listFiles(dist);
  const copy = await listFiles(destination);
  if (JSON.stringify(source) !== JSON.stringify(copy)) throw new Error('The file:// copy of dist does not list the same files as dist.');
  for (const name of source) if (await digest(join(dist, name)) !== await digest(join(destination, name))) throw new Error(`The file:// copy of dist differs from dist at ${name}.`);

  if (process.env.APCY_E2E_PREPARE_BANKS === '1') prepareTrainerBanks();
  const server = await startStaticServer(dist);
  process.env.APCY_HTTP_ORIGIN = server.origin;
  return async () => { await server.close(); };
}
