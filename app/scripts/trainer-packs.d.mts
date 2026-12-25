export const RELEASE_PROGRAMS: readonly string[];
export const FIXTURE_BANK: string;
export function bankSizes(bank: { files: Map<string, Uint8Array>; index: { packs: unknown[] } }): Record<'packs' | 'raw' | 'pack' | 'index' | 'embedded', number>;
