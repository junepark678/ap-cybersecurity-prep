// A minimal PNG reader: enough to tell a rendered page from a blank window.
// 8-bit grey, RGB, grey+alpha and RGBA, no interlacing (what the drivers produce).

import { inflateSync } from 'node:zlib';

const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const CHANNELS = { 0: 1, 2: 3, 4: 2, 6: 4 };

function paeth(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  return pb <= pc ? b : c;
}

/** Decode to `{ width, height, channels, data }` (raw samples, row after row). */
export function decodePng(buffer) {
  if (!Buffer.isBuffer(buffer) || buffer.length < 33 || !buffer.subarray(0, 8).equals(SIGNATURE)) {
    throw new Error('not a PNG file');
  }
  let offset = 8;
  let header = null;
  const parts = [];
  while (offset + 8 <= buffer.length) {
    const length = buffer.readUInt32BE(offset);
    const type = buffer.toString('latin1', offset + 4, offset + 8);
    const body = buffer.subarray(offset + 8, offset + 8 + length);
    if (type === 'IHDR') {
      header = { width: body.readUInt32BE(0), height: body.readUInt32BE(4), depth: body[8], color: body[9], interlace: body[12] };
    } else if (type === 'IDAT') {
      parts.push(body);
    } else if (type === 'IEND') {
      break;
    }
    offset += 12 + length;
  }
  if (!header) throw new Error('PNG has no IHDR');
  if (header.depth !== 8 || header.interlace !== 0 || !(header.color in CHANNELS)) {
    throw new Error(`unsupported PNG (depth ${header.depth}, colour ${header.color}, interlace ${header.interlace})`);
  }
  const channels = CHANNELS[header.color];
  const stride = header.width * channels;
  const raw = inflateSync(Buffer.concat(parts));
  if (raw.length !== (stride + 1) * header.height) throw new Error('PNG data has the wrong length');
  const data = Buffer.alloc(stride * header.height);
  for (let y = 0; y < header.height; y += 1) {
    const filter = raw[y * (stride + 1)];
    const src = y * (stride + 1) + 1;
    const dst = y * stride;
    for (let x = 0; x < stride; x += 1) {
      const left = x >= channels ? data[dst + x - channels] : 0;
      const up = y > 0 ? data[dst - stride + x] : 0;
      const upLeft = y > 0 && x >= channels ? data[dst - stride + x - channels] : 0;
      let predictor = 0;
      if (filter === 1) predictor = left;
      else if (filter === 2) predictor = up;
      else if (filter === 3) predictor = (left + up) >> 1;
      else if (filter === 4) predictor = paeth(left, up, upLeft);
      else if (filter !== 0) throw new Error(`unknown PNG filter ${filter}`);
      data[dst + x] = (raw[src + x] + predictor) & 0xff;
    }
  }
  return { width: header.width, height: header.height, channels, data };
}

/**
 * How much of the picture is not its most common colour, and how many colours it has.
 * A blank window has one colour; a rendered page has the background plus text.
 */
export function contentStats(image) {
  const { width, height, channels, data } = image;
  const counts = new Map();
  for (let index = 0; index < width * height; index += 1) {
    const base = index * channels;
    const key = channels >= 3 ? (data[base] << 16) | (data[base + 1] << 8) | data[base + 2] : data[base];
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  let top = 0;
  for (const count of counts.values()) top = Math.max(top, count);
  return { width, height, colours: counts.size, foregroundRatio: 1 - top / (width * height) };
}
