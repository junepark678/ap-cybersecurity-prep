import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { findDuplicateKey } from '../../src/content/strict-json.ts';

/** Read one exam family's identities from a candidate manifest, leaving other families available. */
export function integratedCandidates(path: string | undefined, prefix: string, forms: readonly string[], label: string): Record<string, string> {
  assert(typeof path === 'string' && path.trim() !== '', 'APCY_CANDIDATE_MANIFEST is required in integrated mode');
  const raw = readFileSync(path, 'utf8');
  assert.equal(findDuplicateKey(raw), null, 'candidate manifest contains duplicate JSON keys');
  const manifest: unknown = JSON.parse(raw);
  assert(manifest && typeof manifest === 'object' && Array.isArray((manifest as { plans?: unknown }).plans),
    'candidate manifest must contain a plans array');
  const selected = ((manifest as { plans: unknown[] }).plans).filter((entry): entry is { id: string; exam_hash: string } =>
    !!entry && typeof entry === 'object' && typeof (entry as { id?: unknown }).id === 'string' &&
    (entry as { id: string }).id.startsWith(prefix));
  const ids = forms.map(form => `${prefix}${form}`);
  assert.deepEqual(selected.map(entry => entry.id).sort(), [...ids].sort(), `candidate manifest must contain each ${label} form exactly once`);
  assert(selected.every(entry => typeof entry.exam_hash === 'string' && /^[a-f0-9]{64}$/.test(entry.exam_hash)), `invalid ${label} candidate exam_hash`);
  assert.equal(new Set(selected.map(entry => entry.exam_hash)).size, ids.length, `${label} candidate hashes must be distinct`);
  return Object.fromEntries(selected.map(entry => [entry.id.slice(prefix.length), entry.exam_hash]));
}
