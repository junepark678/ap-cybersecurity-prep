import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { runId } from './paths.ts';

export function integratedRun() {
  if (process.env.APCY_INTEGRATED !== '1') return undefined;
  const revision = process.env.APCY_INTEGRATED_REVISION;
  const path = process.env.APCY_CANDIDATE_MANIFEST;
  if (!revision || !/^[a-f0-9]{40}$/.test(revision) || !path)
    throw new Error('Integrated runs require a candidate manifest and revision');
  const bytes = readFileSync(path);
  const manifestSha256 = createHash('sha256').update(bytes).digest('hex');
  return {
    metadata: { integrated: true, runId: runId(), revision, manifestSha256 },
    files: JSON.parse(bytes.toString('utf8')).files as Record<string, string>,
  };
}
