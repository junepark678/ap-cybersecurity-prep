// The data of the Licences page (#606), over the lists of what the APK ships (#557).
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { afterAll, describe, expect, it } from 'vitest';
import { appVersion } from './app-version.mjs';
import { apkLicences, checkApkLicences, checkLibraryList, crateLicences, libraryLicences, readLicences, rustStd, writeLicences } from './licences.mjs';

const dist = mkdtempSync(join(tmpdir(), 'licences-'));
afterAll(() => rmSync(dist, { recursive: true, force: true }));

const listed = (name: string) => readFileSync(resolve(import.meta.dirname, 'android', name), 'utf8').split('\n').filter(line => line && !line.startsWith('#'));
const crates = listed('apk-crates.txt'), libraries = listed('apk-libraries.txt');
/** What `resolveCrates` gives for the crates of the list, with made-up texts. */
const evaluated = crates.map(line => {
  const [name, version, ...licence] = line.split(' ');
  return {
    record: { name, version, applied: licence.join(' ').split(' AND '), source: { archive: `https://example.org/${name}.crate` } },
    texts: [{ text: 'The shared text.\r\n\r\n' }, { text: `Copyright the authors of ${name}` }],
  };
});

describe('the licences of the APK', () => {
  it('cover every crate and library on the two lists, with a text each', async () => {
    const std = { id: 'std', packages: [await rustStd()] };
    const groups = await apkLicences(evaluated, ['MPL-2.0']);
    await writeLicences(dist, [std, ...groups]);
    expect(await checkApkLicences(dist)).toMatch(new RegExp(`^licences: 1 std, ${crates.length} rust, ${libraries.length} java, `));
    const page = await readLicences(dist);
    const packages = page.groups.flatMap(group => group.packages);
    expect(packages).toHaveLength(1 + crates.length + libraries.length);
    // Each text is kept once, however many packages share it.
    expect(new Set(page.texts).size).toBe(page.texts.length);
    expect(page.texts).toContain('The shared text.');
    const textsOf = (name: string) => packages.find(found => found.name === name)!.texts.map(n => page.texts[n]).join('\n');
    expect(textsOf('androidx.core:core')).toContain('Apache License');
    expect(textsOf('com.fasterxml.jackson.core:jackson-core')).toMatch(/Apache License[\s\S]*Tim Buktu[\s\S]*MIT License\s+Copyright \(c\) 2023 Werner Randelshofer[\s\S]*Permission is hereby granted/);
    // The Mozilla licence asks for the way to the source.
    expect(packages.filter(({ source }) => source).map(({ name }) => name)).toEqual(crates.filter(line => line.includes('MPL-2.0')).map(line => line.split(' ')[0]));
  });

  it('stop the build, by name, at a package without a text', async () => {
    const kept = Object.fromEntries(libraries.slice(1).map(name => [name, []]));
    expect(() => libraryLicences(libraries, kept, 'text')).toThrow(libraries[0]);
    expect(() => crateLicences(crates, evaluated.slice(1), [])).toThrow(crates[0]);
    expect(() => crateLicences(crates.slice(1), evaluated, [])).toThrow(crates[0]);
    await expect(writeLicences(dist, [{ id: 'web', packages: [{ name: 'bare', version: '1.2.3', licence: 'MIT', texts: [' \n'] }] }])).rejects.toThrow('bare 1.2.3');
    await writeLicences(dist, [{ id: 'rust', packages: crateLicences(crates, evaluated, []) }]);
    await expect(checkApkLicences(dist)).rejects.toThrow(libraries[0]);
    await expect(checkApkLicences(dist)).rejects.toThrow('Rust standard library');
  });
  it('stop the build when Gradle\'s checksums have changed since the list of libraries was made', () => {
    const list = readFileSync(resolve(import.meta.dirname, 'android/apk-libraries.txt'), 'utf8');
    const metadata = readFileSync(resolve(import.meta.dirname, '../src-tauri/gen/android/gradle/verification-metadata.xml'), 'utf8');
    expect(() => checkLibraryList(list, metadata)).not.toThrow();
    expect(() => checkLibraryList(list, metadata.replace('</components>', '<component group="org.example" name="new" version="1.0"/></components>'))).toThrow(/older than verification-metadata\.xml/);
  });
});

describe('the version', () => {
  const HASH = '85a1277b9'.padEnd(40, '0');
  it('tells two commits apart, and has the version code of the APK\'s file name', () => {
    const of = (seconds: number, hash: string, env = {}) => appVersion(true, env, `${seconds} ${hash}`);
    expect(of(1_798_163_441, HASH)).toBe('0.1.0-29969390 (85a1277)');
    expect(of(1_798_163_441, `9${HASH.slice(1)}`)).toBe('0.1.0-29969390 (95a1277)');
    expect(of(1_798_163_441, HASH, { APCY_VERSION_CODE: '7' })).toBe('0.1.0-7 (85a1277)');
    expect(of(9_999_999_999, HASH).length, 'the device record takes 32 characters').toBeLessThanOrEqual(32);
  });
  it('comes from APCY_COMMIT where there is no git, and says so when there is neither', () => {
    expect(appVersion(true, { APCY_COMMIT: `1798163441 ${HASH}` })).toBe('0.1.0-29969390 (85a1277)');
    expect(() => appVersion(true, { APCY_COMMIT: HASH })).toThrow(/APCY_COMMIT/);
    expect(appVersion(true, {}, null)).toBe('0.1.0 (unknown build)');
    expect(appVersion(false)).toBe('0.1.0 (development)');
  });
});
