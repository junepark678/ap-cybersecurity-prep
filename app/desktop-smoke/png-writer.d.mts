export function pngFromScanlines(
  width: number,
  height: number,
  channels: 3 | 4,
  scanlines: Uint8Array,
  options?: { compressed?: boolean },
): Buffer;
