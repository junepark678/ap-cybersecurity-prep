import type { Engine, Snapshot, SnapshotCheck } from '../engine';
import type { Stamp } from './index';

export function portableRevision(stamp: Stamp | null | undefined): number | null {
  return stamp && !stamp.unordered ? stamp.revision : null;
}

// No pre-v1 format shipped. Add conversions here before accepting older versions.
const migrations = new Map<number, (value: unknown) => Snapshot>([
  [1, value => value as Snapshot]
]);

export function migrate(value: unknown): Snapshot | undefined {
  const version = (value as Partial<Snapshot> | null)?.version;
  return typeof version === 'number' ? migrations.get(version)?.(value) : undefined;
}

export function validate(engine: Engine, value: unknown, source?: 'import'): SnapshotCheck {
  try {
    return engine.inspectSnapshot(value, source);
  } catch {
    // Imported data can exceed the runtime's nesting limit.
    return { status: 'unreadable' };
  }
}
