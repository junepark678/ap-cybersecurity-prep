import type { Snapshot } from '../engine';
import type { AttemptSummary } from './types';

export function summarize(snapshot: Snapshot, revision: number, savedAt: number): AttemptSummary {
  return {
    id: snapshot.id, examId: snapshot.examId, studentName: snapshot.studentName,
    status: snapshot.phase.kind === 'finished' ? 'finished' : 'inProgress',
    phase: snapshot.phase.kind, savedAt, revision
  };
}

export const newestFirst = (a: AttemptSummary, b: AttemptSummary) => b.savedAt - a.savedAt || a.id.localeCompare(b.id);
