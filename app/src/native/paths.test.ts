import { describe, expect, it } from 'vitest';
import cases from './path-cases.json';
import { FOLDER_READ_PATH, PRIVATE_PATH, folderWritePath } from './types';

// path-cases.json is the one list of accepted and refused paths. The Rust side (and Android's later) reads it too.
describe.each([
  ['private', PRIVATE_PATH, cases.private],
  ['folder reads', FOLDER_READ_PATH, cases.folderRead],
  ['folder writes', folderWritePath(cases.folderWrite.device), cases.folderWrite]
] as const)('%s', (_name, pattern, { accept, refuse }) => {
  it.each(accept)('accepts %j', path => expect(pattern.test(path)).toBe(true));
  it.each(refuse)('refuses %j', path => expect(pattern.test(path)).toBe(false));
});
