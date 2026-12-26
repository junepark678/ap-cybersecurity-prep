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
 * The programs of trainer/skills.json whose content is finished. A release holds exactly their questions: the desktop
 * release, the AppImage pipeline and the candidate manifest compile the bank and refuse to go on without all of each
 * program. The change that lands a program's last content adds its name. Were the list empty, the desktop release would
 * carry no Trainer and a Trainer-only release would be refused.
 */
export const RELEASE_PROGRAMS = ['cy', 'bc', 'sat-rw', 'sat-math'];

export const FIXTURE_BANK = resolve(import.meta.dirname, '../e2e/fixtures/trainer/compiled');

/** Bytes. `embedded` is what Tauri adds to the program: each file as its own Brotli stream at quality 9. */
export const LIMITS = { raw: 80_000_000, pack: 1_500_000, index: 1_000_000, embedded: 8_000_000 };

// A question or stimulus id of a mock exam, which the Trainer never shows.
const MOCK_ID = /\b(?:exam|bc|sat)-[1-5](?:-[a-z0-9]+)*-[qs]\d{2}\b/;

/** The skills of trainer/skills.json that a release of these programs holds. */
async function releaseSkills(programs) {
  if (!programs.length) throw new Error('Trainer bank: no program is finished; RELEASE_PROGRAMS in app/scripts/trainer-packs.mjs is empty');
  const { skills } = JSON.parse(await readFile(resolve(import.meta.dirname, '../../trainer/skills.json'), 'utf8'));
  const unknown = programs.find(program => !skills.some(skill => skill.program === program));
  if (unknown !== undefined) throw new Error(`Trainer bank: ${unknown} is not a program of trainer/skills.json`);
  return skills.filter(skill => programs.includes(skill.program));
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
 * Every file of a bank, held in memory, after checking it. `complete` is for a release: exactly the skills
 * of `programs`, each with its pack, questions and a sheet, and nothing of the fixture.
 */
export async function readBank(root, { complete = false, programs = RELEASE_PROGRAMS } = {}) {
  if (!existsSync(resolve(root, 'index.js'))) throw new Error(`Trainer bank: no index.js in ${root}`);
  // Imported here: the pipeline runs this script before `pnpm gen` to ask whether the desktop release carries the Trainer.
  const { validateTrainerIndexShape, validateTrainerPackShape } = await import('../src/content/generated/validators.js');
  const files = new Map();
  await walk(root, (name, _file, bytes) => {
    const mock = MOCK_ID.exec(bytes.toString('utf8'));
    if (mock) throw new Error(`Trainer bank: ${name} holds the mock exam id ${mock[0]}`);
    files.set(name, bytes);
  });
  const index = registered('index.js', files.get('index.js'), 'trainer/index', validateTrainerIndexShape);
  const listed = new Set(['index.js']);
  for (const entry of index.packs) {
    const name = `packs/${entry.id}.js`;
    if (entry.file !== name || listed.has(name)) throw new Error(`Trainer bank: the index lists pack ${entry.id} wrongly`);
    const bytes = files.get(name);
    if (!bytes) throw new Error(`Trainer bank: ${name} is missing`);
    if (createHash('sha256').update(bytes).digest('hex') !== entry.hash)
      throw new Error(`Trainer bank: ${name} does not have the hash in the index`);
    const pack = registered(name, bytes, `trainer/pack/${entry.id}`, validateTrainerPackShape);
    if (pack.id !== entry.id) throw new Error(`Trainer bank: ${name} holds another pack`);
    // The app asks for a pack by its skill, and adds the dropped questions of that skill to it (src/trainer/packs.ts).
    if (entry.skills.length !== 1 || entry.skills[0] !== entry.id || [...pack.items, ...pack.sheets].some(({ skill }) => skill !== entry.id))
      throw new Error(`Trainer bank: pack ${entry.id} must hold the skill ${entry.id} and no other`);
    listed.add(name);
  }
  for (const name of files.keys()) {
    if (!listed.has(name) && !/^figures\/[a-z0-9-]+\/[a-z0-9][a-z0-9._-]*\.svg$/.test(name))
      throw new Error(`Trainer bank: ${name} is not in the index`);
  }
  if (complete) {
    const skills = await releaseSkills(programs);
    const release = `a release of ${programs.join(', ')}`;
    const stray = index.packs.find(entry => !skills.some(({ id }) => id === entry.id));
    if (stray) throw new Error(`Trainer bank: pack ${stray.id} is not part of ${release}`);
    const sheets = new Set(index.sheets.map(sheet => sheet.skill));
    const short = skills.filter(({ id }) => !listed.has(`packs/${id}.js`) || !index.pools[id]?.length || !sheets.has(id)).map(({ id }) => id);
    if (short.length) {
      throw new Error(`Trainer bank: ${release} needs a pack with questions and a sheet for every skill; ${short.length} lack something: ` +
        short.slice(0, 8).join(', ') + (short.length > 8 ? ', ...' : ''));
    }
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

// The AppImage pipeline asks which programs to compile before it compiles anything.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.slice(2).join() !== '--release-programs') throw new Error('usage: node scripts/trainer-packs.mjs --release-programs');
  console.log(RELEASE_PROGRAMS.join(' '));
}
