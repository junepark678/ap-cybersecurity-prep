// R18 release inputs only. The native gate separately unpacks and verifies each
// installer. Neither a ZIP path nor a PDF filename is ever used for extraction.
import { spawnSync } from 'node:child_process';
import { lstatSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { crc32, inflateRawSync } from 'node:zlib';
import { checkDependency, checkName, checkText, decodeText } from './check-no-python-files.mjs';

const MiB = 1024 * 1024;
const installer = /\.(?:appimage|deb|dmg|exe|nsis|app\.zip)$/i;

function requireScan(ok, message) {
  if (!ok) throw new Error(message);
}

function checkZipExtra(extra) {
  // A Unicode Path field can substitute a different name in another reader.
  for (let pos = 0; pos < extra.length;) {
    const id = extra.readUInt16LE(pos);
    pos += 4 + extra.readUInt16LE(pos + 2);
    requireScan(pos <= extra.length && id !== 0x7075 && id !== 0x0001, 'unsupported ZIP extra field');
  }
}

// Accept the release writer's single-disk ZIP32 format. Use the central
// directory for sizes, verify local headers too, and bound inflation before
// reading a member. Never ask an extraction tool to match an untrusted name.
function scanZip(zip, state, visit) {
  const end = zip.length - 22;
  const u16 = offset => zip.readUInt16LE(offset);
  const u32 = offset => zip.readUInt32LE(offset);
  requireScan(end >= 0 && u32(end) === 0x06054b50 && !u32(end + 4) && !u16(end + 20),
    'invalid, split or commented ZIP');
  const count = u16(end + 10);
  const directory = u32(end + 16);
  let cursor = directory;
  state.members += count;
  requireScan(count && count === u16(end + 8) && cursor + u32(end + 12) === end &&
    state.members <= 10000, 'invalid ZIP directory or member count limit exceeded');
  const names = new Set();
  let local = 0;
  for (let i = 0; i < count; i++) {
    requireScan(u32(cursor) === 0x02014b50 && u32(cursor + 42) === local &&
      u32(local) === 0x04034b50, 'invalid ZIP header or overlapping entries');
    const flags = u16(cursor + 8);
    const method = u16(cursor + 10);
    const checksum = u32(cursor + 16);
    const packed = u32(cursor + 20);
    const size = u32(cursor + 24);
    const filename = zip.subarray(cursor + 46, cursor + 46 + u16(cursor + 28));
    const name = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(filename);
    const type = u32(cursor + 38) >>> 28;
    requireScan(name && !/[\\:\x00-\x1f]/.test(name) && !name.startsWith('/') &&
      !name.split('/').includes('..') && [0, 4, 8].includes(type), 'unsafe ZIP entry: ' + name);
    checkName(name);
    const key = path.posix.normalize(name).toLowerCase();
    requireScan(!names.has(key), 'duplicate ZIP entry: ' + name);
    names.add(key);
    requireScan(!(flags & ~0x0806) && [0, 8].includes(method) && !u16(cursor + 34) &&
      flags === u16(local + 6) && method === u16(local + 8) &&
      filename.equals(zip.subarray(local + 30, local + 30 + u16(local + 26))) &&
      zip.subarray(cursor + 16, cursor + 28).equals(zip.subarray(local + 14, local + 26)),
      'unsupported or inconsistent ZIP entry: ' + name);
    const start = local + 30 + filename.length + u16(local + 28);
    const extra = cursor + 46 + filename.length;
    checkZipExtra(zip.subarray(local + 30 + filename.length, start));
    checkZipExtra(zip.subarray(extra, extra + u16(cursor + 30)));
    local = start + packed;
    cursor = extra + u16(cursor + 30) + u16(cursor + 32);
    state.remaining -= size;
    requireScan(size <= (installer.test(name) ? 256 : 32) * MiB && state.remaining >= 0 && local <= directory,
      'ZIP expansion limit exceeded: ' + name);
    const data = zip.subarray(start, local);
    let bytes = data;
    if (method === 8) {
      const { buffer, engine } = inflateRawSync(data, { maxOutputLength: size || 1, info: true });
      requireScan(engine.bytesWritten === packed, 'unexpected data after deflated ZIP entry: ' + name);
      bytes = buffer;
    }
    requireScan(bytes.length === size && crc32(bytes) === checksum, 'bad ZIP checksum: ' + name);
    if (name.endsWith('/')) requireScan(!size, 'nonempty ZIP directory: ' + name);
    else visit(name, bytes);
  }
  requireScan(cursor === end && local === directory, 'unexpected data in ZIP');
}

// A bare mention of Python in a title, lesson or licence is fine. Interpret
// JSON strings as package names only in dependency fields.
function inspectJson(value, dependencies = false) {
  if (typeof value === 'string' && dependencies && value.trim()) checkDependency(value);
  if (!value || typeof value !== 'object') return;
  for (const [key, child] of Object.entries(value)) {
    if (dependencies || /^(?:requires-python|python[\w.-]*|pyo3|cpython|pip\d*)$/i.test(key)) {
      checkDependency(key);
    }
    inspectJson(child, dependencies ||
      /^(?:runtime|dependencies|requires(?:-dist)?|imports|binaries|(?:pre-)?depends|recommends|suggests)$/i.test(key));
  }
}

const runtime = /libpython|libpypy|pythonw?[\d.]*t?\.(?:dll|exe)|python\.framework|_frozen_importlib|PyInit_\w+|Py_(?:BytesMain|Main|Initialize|RunMain|FrozenMain)|PyInstaller|_MEIPASS|PyOxidizer|__nuitka/i;
function inspectData(name, bytes, opaqueAllowed) {
  for (let start = 0; start < bytes.length; start += MiB) {
    const block = bytes.subarray(start, start + MiB + 128);
    requireScan(!runtime.test(block.toString('latin1')) && !runtime.test(block.toString('utf16le')) &&
      !runtime.test(block.toString('utf16le', 1)), name + ': Python runtime signature');
  }
  // CPython bytecode has a two-byte magic followed by CR LF and a marshalled code object.
  requireScan(!([12, 13, 14, 242, 243].includes(bytes[1]) && bytes[2] === 13 && bytes[3] === 10 &&
    [8, 12, 16].some(i => (bytes[i] & 127) === 99)),
    name + ': Python bytecode');
  const text = decodeText(bytes);
  if (text === null) {
    if (bytes[0] === 35 && bytes[1] === 33) checkText(name, bytes.toString('latin1', 0, 4096));
    requireScan(opaqueAllowed, name + ': unreadable or unknown opaque payload');
    return;
  }
  if (/\.json$/i.test(name) || /^\s*[\[{]/.test(text)) {
    let parsed;
    try {
      parsed = JSON.parse(text);
    } catch {
      requireScan(!/\.json$/i.test(name), name + ': unreadable JSON');
    }
    if (parsed !== undefined) return inspectJson(parsed);
  }
  checkText(name, text);
  // A stream or attachment can carry package metadata without a useful filename.
  requireScan(!/^[ \t]*(?:(?:requires-python|python-?version)\s*[:=]|python[\d.]*\s*(?:[<>=!~]=?|:)\s*[\d.'"])/im.test(text),
    name + ': Python dependency');
  for (const line of text.replace(/\r?\n[ \t]+/g, ' ').split(/\r?\n/)) {
    if (/^(?:(?:pre-)?depends|requires(?:-dist)?|recommends|suggests|dependencies|runtime)\s*[:=]/i.test(line)) {
      checkDependency(line);
    }
  }
}

function parsePdf(bytes, state) {
  requireScan(++state.pdfs <= 1024 && bytes.length <= 32 * MiB && state.remaining > 0,
    'PDF count or size limit exceeded');
  // qpdf needs a seekable input. Reuse one private scratch file and consume
  // inline data, including compressed objects and streams outside the name tree.
  writeFileSync(state.input, bytes, { mode: 0o600 });
  const tools = process.platform === 'linux'
    ? ['prlimit', '--as=536870912', '--cpu=20', '--', 'qpdf'] : ['qpdf'];
  const args = [...tools.slice(1), '--suppress-recovery', '--json=2', '--json-key=qpdf',
    '--json-key=attachments', '--json-stream-data=inline', '--decode-level=all', state.input];
  const result = spawnSync(tools[0], args, {
    timeout: 30000, killSignal: 'SIGKILL', maxBuffer: Math.min(state.remaining, 64 * MiB),
  });
  if (result.error) throw result.error;
  requireScan(result.status === 0, 'qpdf failed: ' + (result.stderr.toString().trim() || result.signal));
  state.remaining -= result.stdout.length;
  const { qpdf: [info, objects], attachments } = JSON.parse(result.stdout);
  requireScan(info.jsonversion === 2 && objects.trailer.value['/Root'] && !objects.trailer.value['/Encrypt'],
    'invalid or encrypted PDF');
  for (const [name, attachment] of Object.entries(attachments)) {
    checkName(name);
    requireScan(objects['obj:' + attachment.preferredcontents]?.stream, 'unreadable PDF attachment: ' + name);
  }
  return objects;
}

function pdfString(value) {
  if (typeof value !== 'string') return null;
  if (value.startsWith('u:')) return value.slice(2);
  if (value.startsWith('b:')) {
    const bytes = Buffer.from(value.slice(2), 'hex');
    return decodeText(bytes) ?? bytes.toString('latin1');
  }
  return null;
}

// Walk direct dictionaries once. Indirect objects are visited separately, so
// page-parent links, action chains and cyclic references cannot loop here.
function pdfFiles(objects) {
  const files = new Map();
  const resolve = value => typeof value === 'string' ? objects['obj:' + value]?.value ?? value : value;
  function visit(value) {
    if (typeof value === 'string' && /^[ub]:/.test(value)) {
      const bytes = value.startsWith('b:') ? Buffer.from(value.slice(2), 'hex') : Buffer.from(value.slice(2));
      inspectData('PDF string', bytes, true);
      return;
    }
    if (!value || typeof value !== 'object') return;
    const action = resolve(value['/S']);
    // Launch and script actions can synthesize arbitrary commands.
    requireScan(action !== '/Launch' && action !== '/JavaScript' && !('/JS' in value),
      'unverifiable PDF launcher or JavaScript action');
    const uri = pdfString(resolve(value['/URI']));
    if (uri && !/^https?:\/\//i.test(uri)) checkName(decodeURIComponent(uri).split(/[?#]/, 1)[0]);
    const embedded = resolve(value['/EF']);
    for (const key of ['/F', '/UF', '/DOS', '/Mac', '/Unix']) {
      const name = pdfString(resolve(value[key]));
      if (name) checkName(name);
    }
    if (embedded) {
      for (const [key, ref] of Object.entries(embedded)) {
        const name = pdfString(resolve(value[key] ?? value['/UF'] ?? value['/F']));
        requireScan(name && objects['obj:' + ref]?.stream, 'unreadable PDF attachment');
        files.set('obj:' + ref, name);
      }
    }
    for (const child of Object.values(value)) visit(child);
  }
  for (const { stream, value } of Object.values(objects)) visit(stream?.dict ?? value);
  return files;
}

function scanPdf(bytes, state, depth) {
  const objects = parsePdf(bytes, state);
  const files = pdfFiles(objects);
  for (const [id, { stream }] of Object.entries(objects)) {
    if (!stream) continue;
    state.streams++;
    const { dict, data } = stream;
    requireScan(typeof data === 'string' && !dict['/Filter'] && !dict['/F'], id + ': cannot decode PDF stream');
    const attached = files.has(id) || dict['/Type'] === '/EmbeddedFile';
    if (attached) state.attachments++;
    let name = files.get(id) ?? id;
    if (/^\/application(?:#2f|\/)pdf$/i.test(dict['/Subtype']) && !/\.pdf$/i.test(name)) name += '.pdf';
    scanPayload(name, Buffer.from(data, 'base64'), state, depth + 1, !attached);
  }
}

function scanPayload(name, bytes, state, depth, pdfStream = false) {
  try {
    requireScan(depth <= 8, 'container nesting limit exceeded');
    // A stored ZIP member can itself have a PDF header near the start of the ZIP.
    const zip = bytes.toString('hex', 0, 4) === '504b0304';
    if (/\.pdf$/i.test(name) || (!zip && bytes.subarray(0, 1024).includes('%PDF-'))) {
      scanPdf(bytes, state, depth);
    } else if (depth === 0 && (installer.test(name) ||
      (/^desktop\/[^/]+\/evidence\/[^/]+\.png$/.test(name) && bytes.toString('hex', 0, 8) === '89504e470d0a1a0a'))) {
      // Desktop intake also verifies the packages and their launch captures.
      inspectData(name, bytes, true);
    } else if (zip || /\.zip$/i.test(name)) {
      scanZip(bytes, state, (entry, data) => scanPayload(entry, data, state, depth + 1));
    } else {
      inspectData(name, bytes, pdfStream);
    }
  } catch (error) {
    if (error.message.startsWith(name + ':')) throw error;
    throw new Error(name + ': ' + error.message);
  }
}

export function scanRelease(args) {
  const { values } = parseArgs({ args, options: {
    release: { type: 'string', multiple: true }, pdf: { type: 'string', multiple: true },
  } });
  const scratch = mkdtempSync(path.join(tmpdir(), 'release-scan-'));
  const state = {
    input: path.join(scratch, 'input.pdf'), remaining: 1024 * MiB,
    pdfs: 0, attachments: 0, streams: 0, members: 0,
  };
  try {
    for (const [option, paths] of Object.entries(values)) {
      for (const file of paths) {
        const info = lstatSync(file);
        requireScan(info.isFile() && (info.mode & 0o444) && info.size <= (option === 'pdf' ? 32 : 512) * MiB,
          'expected a readable regular file within the size limit: ' + file);
        checkName(path.basename(file));
        const bytes = readFileSync(file);
        try {
          if (option === 'pdf') scanPdf(bytes, state, 0);
          else scanZip(bytes, state, (name, data) => scanPayload(name, data, state, 0));
        } catch (error) {
          throw new Error(file + ': ' + error.message);
        }
      }
    }
    return state.members + ' ZIP members, ' + state.pdfs + ' PDFs, ' + state.attachments +
      ' attachments and ' + state.streams + ' decoded streams checked';
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}
