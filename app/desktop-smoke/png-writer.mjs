import { crc32, deflateSync } from 'node:zlib';

const signature = Buffer.from('89504e470d0a1a0a', 'hex');

function pngChunk(tag, payload) {
  const checksumOffset = 8 + payload.length;
  const record = Buffer.alloc(checksumOffset + 4);
  record.writeUInt32BE(payload.length);
  record.write(tag, 4, 'ascii');
  record.set(payload, 8);
  record.writeUInt32BE(crc32(record.subarray(4, checksumOffset)), checksumOffset);
  return record;
}

// Scanlines start with a filter byte, followed by the filtered pixel bytes.
// Tests can supply a compressed IDAT payload directly to exercise bad inputs.
export function pngFromScanlines(width, height, channels, scanlines, { compressed = false } = {}) {
  const imageHeader = Buffer.alloc(13);
  imageHeader.writeUInt32BE(width, 0);
  imageHeader.writeUInt32BE(height, 4);
  imageHeader[8] = 8;
  imageHeader[9] = channels === 3 ? 2 : 6;
  // The remaining IHDR fields are zero: deflate, adaptive filtering, no interlace.
  return Buffer.concat([
    signature,
    pngChunk('IHDR', imageHeader),
    pngChunk('IDAT', compressed ? scanlines : deflateSync(scanlines)),
    pngChunk('IEND', Buffer.alloc(0)),
  ]);
}
