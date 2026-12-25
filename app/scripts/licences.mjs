// The data of the Licences page (#606): `licences/index.js`, the packages by group with the numbers of their texts, and
// `licences/texts.js`, each different text once. Two classic scripts, as the question packs are, so that the list opens
// without the texts. Node only: the Android build image runs this file too, before it has any package installed.
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { trainerScript } from '../src/content/trainer-script.ts';
import { sha256 } from './native-inventory-policy.mjs';

/** The Apache License 2.0 as the repository keeps it, and what else the Java and Kotlin libraries bring along. */
const APACHE = resolve(import.meta.dirname, 'android/Apache-2.0.txt');
const LIBRARIES = resolve(import.meta.dirname, 'android/apk-library-licences.json');

const STD = 'Rust standard library';

/**
 * The Rust standard library, which both programs link and no lock file names. The toolchain brings its notices in
 * `share/doc/rust/COPYRIGHT-library.html`; `rust-std-licence.txt` holds what applies of them. A new pin stops the build
 * until that file, whose first line names the version, has been looked at again.
 */
export async function rustStd() {
  const pin = /^channel *= *"(.*)"$/m.exec(await readFile(resolve(import.meta.dirname, '../src-tauri/rust-toolchain.toml'), 'utf8'))?.[1];
  const text = await readFile(resolve(import.meta.dirname, 'rust-std-licence.txt'), 'utf8');
  if (!text.startsWith(`${STD} ${pin}\n`)) throw new Error(`rust-std-licence.txt is not for the ${STD} ${pin}: look at the toolchain's share/doc/rust/COPYRIGHT-library.html again`);
  return { name: STD, version: pin, licence: 'MIT OR Apache-2.0', texts: [text, await readFile(APACHE, 'utf8')] };
}

const tidy = text => text.replace(/\r\n?/g, '\n').replace(/^\s*\n/, '').trimEnd();
/** The names in one of the lists beside `android/apk-dependencies.mjs`. */
const listed = async file => (await readFile(resolve(import.meta.dirname, 'android', file), 'utf8')).split('\n').filter(line => line && !line.startsWith('#'));

/**
 * Writes the page's data. `groups` is `[{ id, packages: [{ name, version, licence, source?, texts }] }]`, where `source`
 * is the address of the unmodified source, for a licence that asks for it.
 */
export async function writeLicences(dist, groups) {
  const texts = [];
  const lacking = [];
  const numberOf = text => {
    const at = texts.indexOf(text);
    return at < 0 ? texts.push(text) - 1 : at;
  };
  const index = groups.map(({ id, packages }) => ({ id, packages: packages.map(({ texts: own, ...found }) => {
    const tidied = [...new Set(own.map(tidy))].filter(Boolean);
    if (!tidied.length) lacking.push(`${found.name} ${found.version}`);
    return { ...found, texts: tidied.map(numberOf) };
  }) }));
  if (lacking.length) throw new Error(`no licence text for ${lacking.join(', ')}`);
  await mkdir(join(dist, 'licences'), { recursive: true });
  await writeFile(join(dist, 'licences/index.js'), trainerScript('licences/index', index));
  await writeFile(join(dist, 'licences/texts.js'), trainerScript('licences/texts', texts));
}

/** The Java and Kotlin libraries of the APK, each under the Apache licence, with what else it brings along. */
export function libraryLicences(libraries, kept, apache) {
  const lacking = libraries.filter(name => !Object.hasOwn(kept, name));
  if (lacking.length) throw new Error(`no licence is recorded for ${lacking.join(', ')}: run scripts/android/apk-dependencies.mjs`);
  return libraries.map(library => {
    const [group, artifact, version] = library.split(':');
    return { name: `${group}:${artifact}`, version, licence: 'Apache-2.0', texts: [apache, ...kept[library]] };
  });
}

/** The Rust crates of the APK. `evaluated` comes from `resolveCrates` and must be what the committed list names. */
export function crateLicences(crates, evaluated, copyleft) {
  const found = evaluated.map(({ record, texts }) => ({
    name: record.name, version: record.version, licence: record.applied.join(' AND '),
    ...(record.applied.some(id => copyleft.includes(id)) ? { source: record.source.archive ?? record.source.registry } : {}),
    texts: texts.map(({ text }) => text),
  }));
  const names = found.map(({ name, version, licence }) => `${name} ${version} ${licence}`);
  const differ = [...crates.filter(name => !names.includes(name)), ...names.filter(name => !crates.includes(name))];
  if (differ.length) throw new Error(`apk-crates.txt and the locked crates differ in ${differ.join(', ')}: run scripts/android/apk-dependencies.mjs`);
  return found;
}

/**
 * Stops at a list of libraries that is older than Gradle's checksums. The list comes from a finished build, so that a
 * library which was added since would be in the APK and on no list.
 */
export function checkLibraryList(list, metadata) {
  if (!list.includes(`verification-metadata.xml sha256 ${sha256(metadata)}\n`))
    throw new Error('apk-libraries.txt is older than verification-metadata.xml: go back to the checksums that the list names and run the commands for a changed Gradle dependency at the top of tools/android.sh');
}

/** What the APK holds beside the page: for `android/apk-licences.mjs`. */
export async function apkLicences(evaluated, copyleft) {
  checkLibraryList(await readFile(resolve(import.meta.dirname, 'android/apk-libraries.txt'), 'utf8'),
    await readFile(resolve(import.meta.dirname, '../src-tauri/gen/android/gradle/verification-metadata.xml')));
  return [
    { id: 'rust', packages: crateLicences(await listed('apk-crates.txt'), evaluated, copyleft) },
    { id: 'java', packages: libraryLicences(await listed('apk-libraries.txt'), JSON.parse(await readFile(LIBRARIES, 'utf8')), await readFile(APACHE, 'utf8')) },
  ];
}

/** Reads a built page's data back, as the page does. */
export async function readLicences(dist) {
  const self = {};
  for (const name of ['index', 'texts']) runInNewContext(await readFile(join(dist, `licences/${name}.js`), 'utf8'), { self });
  return { groups: self.APCY_DATA['licences/index'], texts: self.APCY_DATA['licences/texts'] };
}

/** Holds the page of an APK to the two lists: each crate and library is on it and the standard library, with a text. Returns the counts, for the log. */
export async function checkApkLicences(dist) {
  const { groups, texts } = await readLicences(dist);
  const named = groups.flatMap(({ packages }) => packages.filter(({ texts: own }) => own.length && own.every(n => texts[n]?.trim())));
  const names = new Set(named.flatMap(({ name, version, licence }) => [`${name} ${version} ${licence}`, `${name}:${version}`]));
  const std = await rustStd();
  const lacking = [`${std.name} ${std.version} ${std.licence}`, ...await listed('apk-crates.txt'), ...await listed('apk-libraries.txt')].filter(name => !names.has(name));
  if (lacking.length) throw new Error(`the Licences page has no text for ${lacking.join(', ')}`);
  return `licences: ${groups.map(({ id, packages }) => `${packages.length} ${id}`).join(', ')}, ${texts.length} texts`;
}
