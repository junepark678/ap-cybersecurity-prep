// Run explicitly in the PDF job with qpdf >= 11 and (Linux) util-linux.
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { crc32, deflateRawSync, deflateSync } from 'node:zlib';

const script = fileURLToPath(new URL('./check-no-python.mjs', import.meta.url));
let work;
test.beforeEach(() => { work = mkdtempSync(path.join(tmpdir(), 'release-test-')); });
test.afterEach(() => rmSync(work, { recursive: true, force: true }));

function run(...args) {
  return spawnSync(process.execPath, [script, ...args], {
    cwd: work, env: { ...process.env, TMPDIR: work }, encoding: 'utf8',
  });
}

function reject(pattern, ...args) {
  const result = run(...args);
  assert.equal(result.status, 1, result.stdout + result.stderr);
  assert.match(result.stderr, pattern);
}

function write(name, bytes) {
  writeFileSync(path.join(work, name), bytes);
  return name;
}

// Construct small, reproducible archives including invalid member names without
// creating those paths or relying on a host zip writer's sanitization.
function zip(entries) {
  const local = [];
  const central = [];
  let offset = 0;
  for (const [name, content] of entries) {
    const bytes = Buffer.from(content);
    const packed = deflateRawSync(bytes);
    const filename = Buffer.from(name);
    const header = Buffer.alloc(30);
    header.writeUInt32LE(0x04034b50);
    header.writeUInt16LE(20, 4);
    header.writeUInt16LE(0x800, 6);
    header.writeUInt16LE(8, 8);
    header.writeUInt32LE(crc32(bytes), 14);
    header.writeUInt32LE(packed.length, 18);
    header.writeUInt32LE(bytes.length, 22);
    header.writeUInt16LE(filename.length, 26);
    const record = Buffer.alloc(46);
    record.writeUInt32LE(0x02014b50);
    header.copy(record, 6, 4);
    record.writeUInt32LE(offset, 42);
    local.push(header, filename, packed);
    central.push(record, filename);
    offset += header.length + filename.length + packed.length;
  }
  const directory = Buffer.concat(central);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50);
  end.writeUInt16LE(entries.length, 8);
  end.writeUInt16LE(entries.length, 10);
  end.writeUInt32LE(directory.length, 12);
  end.writeUInt32LE(offset, 16);
  return Buffer.concat([...local, directory, end]);
}

function attachment(name, bytes) {
  write(name, bytes);
  return execFileSync('qpdf', ['--empty', '--add-attachment', name, '--', '--object-streams=generate', '-'],
    { cwd: work });
}

// A real xref and a compressed stream outside the embedded-files name tree.
function pdf(action = '', data = 'BT (Python is a language.) Tj ET', filter = 'FlateDecode') {
  const compressed = deflateSync(data);
  const objects = [
    '<< /Type /Catalog /Pages 2 0 R ' + action + ' >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 20 20] /Contents 4 0 R >>',
    '<< /Length ' + compressed.length + ' /Filter /' + filter + ' >>\nstream\n' +
      compressed.toString('latin1') + '\nendstream',
  ];
  let result = '%PDF-1.7\n';
  let xref = 'xref\n0 5\n0000000000 65535 f \n';
  for (const [i, object] of objects.entries()) {
    xref += String(result.length).padStart(10, '0') + ' 00000 n \n';
    result += (i + 1) + ' 0 obj\n' + object + '\nendobj\n';
  }
  return Buffer.from(result + xref + 'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n' +
    result.length + '\n%%EOF\n', 'latin1');
}

test('reads the shipped closure, repeated PDFs and inert installer bytes without changing inputs', () => {
  write('validator.py', 'development only');
  const guide = pdf('/OpenAction << /S /GoToR /F (unit-1.pdf) /D [0 /Fit] >>');
  const nested = attachment('inner.pdf', attachment('notes.txt', 'A discussion of Python.'));
  const entries = [
    ['study/guide.pdf', guide], ['study/nested.PDF', nested], ['MANIFEST.json', '{"title":"Python"}'],
    ['desktop/README.md', 'Python is used only by validators.'],
    ['desktop/inventory.json', '{"runtime":["libgtk-3-0"]}'],
    ['desktop/Linux/evidence/deb-window.png', Buffer.from('89504e470d0a1a0a0000000d49484452', 'hex')],
    ...['deb', 'AppImage', 'dmg', 'exe', 'app.zip'].map(ext => ['desktop/app.' + ext, Buffer.from([0, 255, 1])]),
  ];
  const archive = zip(entries);
  write('clean.zip', archive);
  write('a.pdf', pdf('/OpenAction << /S /URI /URI (https://python.org/) >>'));
  write('b.pdf', guide);
  const before = readdirSync(work);
  const result = run('--pdf', 'a.pdf', '--release', 'clean.zip', '--pdf', 'b.pdf');
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /11 ZIP members, 5 PDFs, 2 attachments/);
  assert.deepEqual(readdirSync(work), before);
  assert.deepEqual(readFileSync(path.join(work, 'clean.zip')), archive);
});

for (const [name, content, pattern] of [
  ['cache.PYC', 'fixture', /cache\.PYC: forbidden path/],
  ['package.json', '{"dependencies":{"python":"^3.12"}}', /runtime\/dependency metadata/],
  ['control', 'Package: sample\nDepends: libc6,\n python3.12\n', /runtime\/dependency metadata/],
  ['blob', Buffer.from('\x7fELF\0libpython3.12.so.1.0\0'), /runtime signature/],
  ['bytecode', Buffer.from('cb0d0d0a000000000000000000000000e3', 'hex'), /Python bytecode/],
  ['launch', '#!/usr/bin/env python3\n', /Python shebang/],
  ['payload.bin', zip([['path/thing.pyc', 'fixture']]), /forbidden path/],
]) {
  test('inspects compressed attachments inside an embedded PDF carrying ' + name, () => {
    const outer = attachment(name === 'cache.PYC' ? 'inner.pdf' : 'renamed.dat', attachment(name, content));
    write('study.pdf', outer);
    reject(pattern, '--pdf', 'study.pdf');
    write('release.zip', zip([['study/disguised.txt', outer]]));
    reject(pattern, '--release', 'release.zip');
  });
}

test('checks actions and decoded streams outside the attachment name tree', () => {
  for (const action of [
    '/OpenAction << /S /Launch /F (python.exe) >>',
    '/AA << /WC << /S /JavaScript /JS (python3) >> >>',
    '/OpenAction << /S /GoToR /F <68696464656e2e707963> >>',
    '/OpenAction << /S /URI /URI (file:///usr/bin/%70ython3) >>',
  ]) reject(/launcher|forbidden path/, '--pdf', write('action.pdf', pdf(action)));
  reject(/runtime signature/, '--pdf', write('stream.pdf', pdf('', Buffer.from('libpython3.dll', 'utf16le'))));
  reject(/runtime signature/, '--pdf', write('string.pdf', pdf('/Note <6c6962707974686f6e>')));
  reject(/runtime\/dependency metadata/, '--pdf', write('stream.pdf', pdf('', 'Depends: python3')));
  reject(/forbidden path/, '--pdf', write('nested.pdf', pdf('', attachment('bad.pyc', 'x'))));
});

test('rejects forbidden ZIP paths, metadata, launchers and opaque sidecars', () => {
  for (const [name, data, pattern] of [
    ['assets/__pycache__/cache', '', /forbidden path/],
    ['docs/thing.PyC', '', /forbidden path/],
    ['nested/inventory.json', '{"runtime":["python3-minimal"]}', /runtime\/dependency metadata/],
    ['manifest.json', '{"dependencies":{"\\u0070ython":"3"}}', /runtime\/dependency metadata/],
    ['README.md', '#!/usr/bin/python3\n', /Python shebang/],
    ['readme.txt', Buffer.from('MZ\0python312.dll'), /runtime signature/],
    ['sidecar.txt', Buffer.from([0, 255]), /opaque payload/],
    ['desktop/Linux/evidence/deb-window.png', Buffer.from([0, 255]), /opaque payload/],
    ['../outside', 'x', /unsafe ZIP/],
    ['/absolute', 'x', /unsafe ZIP/],
  ]) reject(pattern, '--release', write('bad.zip', zip([[name, data]])));
});

test('fails closed on malformed inputs, unknown filters, links and missing arguments', () => {
  reject(/qpdf failed/, '--pdf', write('good.pdf', pdf()), '--pdf', write('bad.pdf', '%PDF-not-a-document'));
  execFileSync('qpdf', ['--encrypt', '', 'owner', '256', '--', 'good.pdf', 'encrypted.pdf'], { cwd: work });
  reject(/encrypted PDF|qpdf failed/, '--pdf', 'encrypted.pdf');
  reject(/qpdf failed/, '--release', write('bad.zip', zip([['not.pdf', 'plain text']])));
  reject(/cannot decode|qpdf failed/, '--pdf', write('encoded.pdf', pdf('', 'abc', 'UnknownFilter')));
  symlinkSync('bad.pdf', path.join(work, 'link.pdf'));
  reject(/regular file/, '--pdf', 'link.pdf');
  reject(/argument|value/i, '--pdf');
  reject(/argument|value/i, '--release', 'bad.zip', 'extra');
});

test('bounds recursion and inflated sizes, checks CRC and compares both ZIP filenames', () => {
  let nested = pdf();
  for (let i = 0; i < 10; i++) nested = attachment('inner.pdf', nested);
  reject(/nesting limit/, '--pdf', write('nested.pdf', nested));
  const bytes = zip([['read.txt', 'x']]);
  const central = bytes.readUInt32LE(bytes.length - 6);
  bytes[30] = 65;
  reject(/inconsistent ZIP/, '--release', write('alias.zip', bytes));
  bytes[30] = 114;
  bytes.writeUInt32LE(0, 14);
  bytes.writeUInt32LE(0, central + 16);
  reject(/checksum/, '--release', write('crc.zip', bytes));
  bytes.writeUInt32LE(0x7fffffff, 22);
  bytes.writeUInt32LE(0x7fffffff, central + 24);
  reject(/expansion limit/, '--release', write('large.zip', bytes));
});
