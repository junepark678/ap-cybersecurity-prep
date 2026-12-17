// Test helper (#77): every list of blocks in a fixture package, wherever it sits. Imported by tests only.
import { BLOCK_KINDS, type ContentBlock } from '../content/types';
import { readRepoJson } from '../content/test-support';

type Json = Record<string, unknown>;
export interface FixtureScope { path: string; blocks: ContentBlock[] }

const isBlock = (value: unknown): value is ContentBlock =>
  !!value && typeof value === 'object' && (BLOCK_KINDS as readonly string[]).includes(String((value as Json).type));

/** Each block list of a package (stems, options, stimuli, directions, sources, prompts, explanations, model responses). */
export function fixtureScopes(pack: unknown, path = ''): FixtureScope[] {
  if (Array.isArray(pack)) {
    if (pack.length && pack.every(isBlock) && !/\.body$/.test(path)) return [{ path, blocks: pack }];
    return pack.flatMap((item, index) => fixtureScopes(item, `${path}[${index}]`));
  }
  if (!pack || typeof pack !== 'object') return [];
  return Object.entries(pack as Json).flatMap(([key, value]) => fixtureScopes(value, path ? `${path}.${key}` : key));
}

export const FIXTURES = ['fx-mini', 'fx-full'] as const;
export const fixturePackage = (id: (typeof FIXTURES)[number]) => readRepoJson(`exams/fixtures/${id}/package.json`);

/** Every block of every fixture, nested message and excerpt bodies included. */
export function allFixtureBlocks(): ContentBlock[] {
  const out: ContentBlock[] = [];
  const visit = (block: ContentBlock) => {
    out.push(block);
    if (block.type === 'message' || block.type === 'excerpt') block.body.forEach(visit);
  };
  for (const id of FIXTURES) for (const scope of fixtureScopes(fixturePackage(id))) scope.blocks.forEach(visit);
  return out;
}
