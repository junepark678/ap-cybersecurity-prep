// The Trainer's compiled bank in a build (ADR 0010 section 3.5): read it, check it, copy it into <dist>/trainer/.
// `apcy trainer compile` makes a real bank; development builds take the fixture's committed output, so they need no Python.
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { brotliCompressSync, constants } from 'node:zlib';
import { trainerScript } from '../src/content/trainer-script.ts';
import { walk } from './check-no-python-files.mjs';

/**
 * Whether the desktop release carries the Trainer. A Trainer-only release always does. The issue that lands the last
 * content sets this to true: the desktop release, the AppImage pipeline and the candidate manifest then compile the
 * bank and refuse to go on without all of it.
 */
export const DESKTOP_SHIPS_TRAINER = false;

export const FIXTURE_BANK = resolve(import.meta.dirname, '../e2e/fixtures/trainer/compiled');

/** Bytes. `embedded` is what Tauri adds to the program: each file as its own Brotli stream at quality 9. */
export const LIMITS = { raw: 30_000_000, pack: 3_000_000, index: 1_000_000, embedded: 8_000_000 };

/** The group packs a complete bank has, one for each group of trainer/skills.json. */
export async function bankGroups() {
  const { skills } = JSON.parse(await readFile(resolve(import.meta.dirname, '../../trainer/skills.json'), 'utf8'));
  return [...new Set(skills.map(skill => skill.group))];
}

function registered(name, bytes, key, validate) {
  const text = bytes.toString('utf8');
  let value;
  try {
    value = JSON.parse(text.slice(text.indexOf(']=') + 2, text.lastIndexOf(';})(')));
  } catch {
    throw new Error(`Trainer bank: ${name} is not a data script`);
  }
  // The app rebuilds these bytes to check a pack's hash, so any other spelling would be refused on the device.
  if (!Buffer.from(trainerScript(key, value)).equals(bytes))
    throw new Error(`Trainer bank: ${name} does not register ${key} in the compiler's form`);
  if (!validate(value)) {
    const [error] = validate.errors;
    throw new Error(`Trainer bank: ${name} is not valid: ${error.instancePath || '/'} ${error.message}`);
  }
  return value;
}

/**
 * Every file of a bank, held in memory, after checking it. `complete` is for a release: all group packs and nothing
 * of the fixture.
 */
export async function readBank(root, { complete = false } = {}) {
  if (!existsSync(resolve(root, 'index.js'))) throw new Error(`Trainer bank: no index.js in ${root}`);
  // Imported here: the pipeline runs this script before `pnpm gen` to ask whether the desktop release carries the Trainer.
  const { validateTrainerIndexShape, validateTrainerPackShape } = await import('../src/content/generated/validators.js');
  const files = new Map();
  await walk(root, (name, _file, bytes) => { files.set(name, bytes); });
  const index = registered('index.js', files.get('index.js'), 'trainer/index', validateTrainerIndexShape);
  const listed = new Set(['index.js']);
  for (const entry of index.packs) {
    const name = `packs/${entry.id}.js`;
    if (entry.file !== name || listed.has(name)) throw new Error(`Trainer bank: the index lists pack ${entry.id} wrongly`);
    const bytes = files.get(name);
    if (!bytes) throw new Error(`Trainer bank: ${name} is missing`);
    if (createHash('sha256').update(bytes).digest('hex') !== entry.hash)
      throw new Error(`Trainer bank: ${name} does not have the hash in the index`);
    if (registered(name, bytes, `trainer/pack/${entry.id}`, validateTrainerPackShape).id !== entry.id)
      throw new Error(`Trainer bank: ${name} holds another pack`);
    listed.add(name);
  }
  for (const name of files.keys()) {
    if (!listed.has(name) && !/^figures\/[a-z0-9-]+\/[a-z0-9][a-z0-9._-]*\.svg$/.test(name))
      throw new Error(`Trainer bank: ${name} is not in the index`);
  }
  if (complete) {
    const groups = await bankGroups();
    const lacking = groups.filter(group => !listed.has(`packs/${group}.js`));
    if (lacking.length) throw new Error(`Trainer bank: a release needs all ${groups.length} group packs; missing ${lacking.join(', ')}`);
    if (index.packs.length !== groups.length) throw new Error(`Trainer bank: a release holds only the ${groups.length} group packs`);
    for (const [name, bytes] of files) {
      if (/fx-?trainer/i.test(bytes.toString('utf8'))) throw new Error(`Trainer bank: fixture content in ${name}`);
    }
  }
  return { files, index };
}

/** Sizes of a bank, and a refusal when one is over its limit. */
export function bankSizes({ files, index }) {
  const sizes = { raw: 0, pack: 0, index: files.get('index.js').length, embedded: 0 };
  for (const [name, bytes] of files) {
    sizes.raw += bytes.length;
    if (name.startsWith('packs/')) sizes.pack = Math.max(sizes.pack, bytes.length);
    sizes.embedded += brotliCompressSync(bytes, { params: { [constants.BROTLI_PARAM_QUALITY]: 9 } }).length;
  }
  for (const [name, limit] of Object.entries(LIMITS)) {
    if (sizes[name] > limit) throw new Error(`Trainer bank: ${name} size ${sizes[name]} bytes is over the limit of ${limit}`);
  }
  return { packs: index.packs.length, ...sizes };
}

export async function writeBank({ files }, destination) {
  for (const [name, bytes] of files) {
    const file = resolve(destination, name);
    await mkdir(dirname(file), { recursive: true });
    await writeFile(file, bytes);
  }
}

// The AppImage pipeline asks before it compiles anything.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.slice(2).join() !== '--desktop-ships') throw new Error('usage: node scripts/trainer-packs.mjs --desktop-ships');
  console.log(DESKTOP_SHIPS_TRAINER ? 'yes' : 'no');
}
