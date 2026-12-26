// Alpine provenance comes from the checked APK database, the locked Rust
// summary, and an independent walk of the runtime-extracted AppDir.
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { readRegular, sha256 } from '../check-no-python-files.mjs';
import { walkTree } from '../native-inventory-bundle.mjs';
import { checkContract, defaultPolicy } from '../native-inventory.mjs';
import { reviewedPackages } from './apk-policy.mjs';

export const docDir = 'usr/share/doc/practice-exam';
export const nativePath = 'usr/bin/practice-exam';
export const target = 'x86_64-alpine-linux-musl';
// The libraries build.sh writes itself in place of ones the app never runs.
const standIn = /^usr\/lib\/(libgallium-[0-9.]+\.so|libflite[a-z0-9_]*\.so\.1)$/;

export async function appImageInventory({ installed, bundle, report, lock, rust, runtime, runtimePolicy }) {
  const table = await readRegular(join(report, 'alpine-packages.tsv'));
  assert.deepEqual(await readRegular(join(installed, docDir, 'ALPINE-PACKAGES.tsv')), table,
    'packaged Alpine inventory changed');
  const packages = reviewedPackages(table, lock, join(installed, docDir));
  const rows = (await readRegular(join(report, 'file-owners.tsv'))).toString().trimEnd().split('\n');
  const owners = new Map();
  const counts = new Map();
  for (const row of rows) {
    const [name, recorded, ...extra] = row.split('\t');
    assert.ok(name && recorded && !extra.length && !owners.has(name), 'invalid APK ownership row: ' + row);
    const owner = recorded.replace(/ \(generated\)$/, '');
    assert.ok(owner === 'built' || packages.has(owner), 'unknown APK owner: ' + owner);
    owners.set(name, recorded);
    if (owner !== 'built') counts.set(owner, (counts.get(owner) ?? 0) + 1);
  }
  for (const pkg of packages.values()) assert.equal(counts.get(pkg.name), pkg.files, 'APK owner count: ' + pkg.name);

  const problems = [];
  const tree = await walkTree(installed, problems, 'installed');
  assert.deepEqual(problems, [], 'invalid AppImage tree');
  for (const name of owners.keys()) assert.ok(tree.has(name), 'APK inventory path is missing: ' + name);

  const notice = name => {
    const path = docDir + '/' + name;
    const file = tree.get(path);
    assert.ok(file && !file.link && !file.type, 'missing component notice: ' + path);
    return { root: 'payload', path, sha256: file.hash };
  };
  const shell = 'cargo:' + rust.shell.name + '@' + rust.shell.version;
  const built = new Set(['AppRun', 'usr/lib/libapcy-relocate.so']);
  const firstParty = {
    id: 'apcy-launcher', name: 'library:apcy-launcher', kind: 'library', licence: 'MIT',
    applied: ['MIT'], approval: 'Practice Exam launcher and helper shim',
    source: null, copyright: [notice('NOTICE.md')],
  };
  const runtimeTerms = [...new Set(runtime.components.map(component => component.licence))];
  const runtimeNotices = runtime.components.flatMap(component => component.notices.map(({ file, sha256: digest }) => {
    const entry = notice('appimage-runtime/' + file);
    assert.equal(entry.sha256, digest, 'outer runtime notice changed: ' + file);
    return entry;
  }));
  const launcher = {
    id: 'type2-runtime', name: 'launcher:type2-runtime@' + runtime.revision, kind: 'launcher',
    licence: runtimeTerms.join(' AND '), applied: runtimeTerms,
    approval: 'Pinned type-2 runtime and linked components', source: runtime.source,
    copyright: [notice('appimage-runtime/ATTRIBUTION.txt'), notice('appimage-runtime/components.json'),
      ...runtimeNotices, ...runtimeTerms.map(id => notice('spdx/' + id + '.txt'))],
  };
  const components = [firstParty, launcher];
  for (const pkg of packages.values()) {
    const texts = [...new Set(pkg.terms.flatMap(({ id, exception }) => exception ? [id, exception] : [id]))];
    const prefix = docDir + '/licenses/' + pkg.name + '/';
    const packageNotices = [...tree.keys()].filter(name => name.startsWith(prefix));
    components.push({
      id: 'apk:' + pkg.name, name: 'library:apk:' + pkg.name + '@' + pkg.version, kind: 'library',
      licence: pkg.expression, applied: pkg.applied, approval: pkg.approval,
      source: 'https://gitlab.alpinelinux.org/alpine/aports/-/commit/' + pkg.commit,
      copyright: [...texts.map(id => notice('spdx/' + id + '.txt')),
        ...packageNotices.map(name => notice(name.slice(docDir.length + 1)))],
    });
  }

  const binaries = new Map([[bundle.sha256, launcher.name]]);
  for (const [name, entry] of tree) {
    if (!entry.type) continue;
    assert.equal(entry.type, 'ELF', 'unexpected native format: ' + name);
    const owner = owners.get(name);
    let component;
    if (owner === 'built' && name === nativePath) component = shell;
    else if (owner === 'built' && (built.has(name) || standIn.test(name))) component = firstParty.name;
    else if (packages.has(owner)) component = 'library:apk:' + owner + '@' + packages.get(owner).version;
    assert.ok(component, 'unreviewed ELF: ' + name);
    assert.ok(!binaries.has(entry.hash) || binaries.get(entry.hash) === component, 'conflicting ELF owners: ' + name);
    binaries.set(entry.hash, component);
  }
  for (const name of [...built, nativePath]) assert.equal(tree.get(name)?.type, 'ELF', 'missing ELF: ' + name);

  const inventory = {
    schema: 1, generator: 'native-inventory', format: 'appimage',
    shell: rust.shell, targets: rust.targets, crates: rust.crates,
    components,
    runtime: [shell, ...rust.crates.runtime.map(crate => crate.id), ...components.map(component => component.name)].sort(),
    binaries: Object.fromEntries(binaries), differences: [], osProvided: [],
    inputs: {
      bundle, native: { name: 'practice-exam', sha256: tree.get(nativePath).hash },
      cargoLock: rust.inputs.cargoLock, notices: rust.inputs.notices,
      policy: sha256(Buffer.concat([
        await readRegular(defaultPolicy), await readRegular(new URL('./licence-policy.json', import.meta.url)), runtimePolicy,
      ])),
    },
  };
  checkContract(inventory);
  return inventory;
}
