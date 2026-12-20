import type { OpenVersionedExam } from '../engine/plan';
import type { inspectPlanSnapshot, PlanSnapshot } from '../engine/plan-snapshot';
import type { PlanState } from '../engine/plan-session';
import { fields } from './files';
import { probeLocalStorage } from './index';

const prefix = 'apcy:v2:attempt:';
const format = 'apcy-attempt';

type Local = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem' | 'removeItem'>;
type Header = Pick<PlanSnapshot, 'id' | 'examId' | 'examHash'>;
type Stored = { owner: string; snapshot: PlanSnapshot };

export function newPlanId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, '0')).join('');
}

export function serializePlanAttempt(snapshot: PlanSnapshot) {
  return JSON.stringify({ format, version: 2, examId: snapshot.examId, examHash: snapshot.examHash, snapshot });
}

export function parsePlanFile(json: string): PlanSnapshot {
  const file = JSON.parse(json);
  if (!fields(file, ['format', 'version', 'examId', 'examHash', 'snapshot']) || file.format !== format || file.version !== 2 ||
      file.snapshot?.version !== 2 || file.examId !== file.snapshot.examId || file.examHash !== file.snapshot.examHash)
    throw new Error('Invalid attempt file');
  return file.snapshot;
}

export function createPlanAttempts(inspect: typeof inspectPlanSnapshot, source: Local | null = probeLocalStorage()) {
  const memory = new Map<string, string>();
  const read = (id: string) => source ? source.getItem(prefix + id) : memory.get(id) ?? null;

  function write(id: string, raw: string, expected: string | null) {
    if (read(id) !== expected) throw new Error('Attempt ownership changed');
    if (source) source.setItem(prefix + id, raw);
    else memory.set(id, raw);
    if (read(id) !== raw) throw new Error('Attempt was not saved');
  }

  function decode(raw: string | null, id: string): Stored {
    const value = JSON.parse(raw ?? 'null');
    if (!fields(value, ['owner', 'snapshot']) || typeof value.owner !== 'string' || value.snapshot?.id !== id)
      throw new Error('Invalid saved attempt');
    return value;
  }

  function bind(header: Header & Pick<PlanSnapshot, 'options'>, expected: string | null,
      initial?: PlanState) {
    const { id, examId, examHash, options } = header;
    const owner = newPlanId();
    return {
      initial,
      snapshot: (state: PlanState): PlanSnapshot => ({ version: 2, id, examId, examHash, options, state: { ...state, error: false } }),
      owns: () => {
        try { return read(id) === expected; } catch { return false; }
      },
      save(state: PlanState) {
        const raw = JSON.stringify({ owner, snapshot: this.snapshot(state) });
        write(id, raw, expected);
        expected = raw;
      }
    };
  }

  return {
    memoryOnly: !source,
    list(): Header[] {
      const ids = source ? Array.from({ length: source.length }, (_, i) => source.key(i))
        .filter(key => key?.startsWith(prefix)).map(key => key!.slice(prefix.length)) : [...memory.keys()];
      return ids.flatMap(id => {
        try {
          const { examId, examHash } = decode(read(id), id).snapshot;
          return typeof examId === 'string' && typeof examHash === 'string' ? [{ id, examId, examHash }] : [];
        } catch { return []; }
      });
    },
    start(header: Header & Pick<PlanSnapshot, 'options'>) {
      return bind(header, null);
    },
    open(exam: OpenVersionedExam, id: string) {
      const raw = read(id);
      const { snapshot, calculatorReset } = inspect(exam, decode(raw, id).snapshot);
      const initial = snapshot.state;
      const binding = bind(snapshot, raw, initial);
      binding.save(initial);
      return { ...binding, calculatorReset, options: snapshot.options, initial };
    },
    import(exam: OpenVersionedExam, value: unknown) {
      const { snapshot } = inspect(exam, value);
      // V2 files have no portable revision. Treat an ID collision as a conflict
      // instead of guessing which copy is newer or reopening locked work.
      write(snapshot.id, JSON.stringify({ owner: newPlanId(), snapshot: value }), null);
    },
    export(exam: OpenVersionedExam, id: string) {
      const { snapshot } = decode(read(id), id);
      inspect(exam, snapshot);
      return serializePlanAttempt(snapshot);
    }
  };
}
