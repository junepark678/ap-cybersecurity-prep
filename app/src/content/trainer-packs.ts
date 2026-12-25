// Loads the Trainer's compiled bank (ADR 0010 section 3.5): the index at start, one group pack when it is wanted.
// Each file is a classic script that registers on APCY_DATA, so it loads under the unchanged policy over http,
// file:// and the Tauri origin. The `trainer` module takes only types from here: the host passes it what was loaded.
import type { ErrorObject } from 'ajv';
import type { TrainerIndex, TrainerPack } from './generated/trainer';
import { validateTrainerIndexShape, validateTrainerPackShape } from './generated/validators';
import { browserScriptEnvironment, type ScriptEnvironment } from './script-env';
import { trainerScript } from './trainer-script';

/**
 * `missing`: the script could not be fetched. `broken`: it ran without registering, as a file cut short does, or as the
 * desktop host's answer for a missing file does. `wrong-hash`: not the bytes the index names. `invalid`: the index is
 * not its schema.
 */
export type TrainerPackErrorCode = 'missing' | 'broken' | 'wrong-hash' | 'invalid';

export class TrainerPackError extends Error {
  /** `group` is null when it is the index that failed. */
  constructor(readonly code: TrainerPackErrorCode, readonly group: string | null, readonly problems: readonly string[] = []) {
    super(`Trainer ${group === null ? 'index' : `pack ${group}`}: ${code}${problems.length ? ` (${problems[0]})` : ''}`);
    this.name = 'TrainerPackError';
  }
}

const problemsOf = (errors: ErrorObject[] | null | undefined): string[] =>
  (errors ?? []).map(error => `${error.instancePath || '/'} ${error.message}`);

/** Every way a value is not a `TrainerPack`; empty when it is one. For a pack from outside the build, a dropped one (#539). */
export function trainerPackProblems(value: unknown): string[] {
  return validateTrainerPackShape(value) ? [] : problemsOf(validateTrainerPackShape.errors);
}

async function sha256(text: string): Promise<string> {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, '0')).join('');
}

export interface TrainerPackLoader {
  index(): Promise<TrainerIndex>;
  /** A group the index does not list is `missing`. */
  pack(group: string): Promise<TrainerPack>;
}

/** What loads is kept; what fails is not, so asking again reads the file again and other packs are not touched. */
export function createTrainerPackLoader(env: ScriptEnvironment = browserScriptEnvironment(), base = 'trainer/'): TrainerPackLoader {
  const kept = new Map<string, Promise<unknown>>();

  function once<T>(key: string, load: () => Promise<T>): Promise<T> {
    let promise = kept.get(key) as Promise<T> | undefined;
    if (!promise) {
      promise = load();
      kept.set(key, promise);
      promise.catch(() => kept.delete(key));
    }
    return promise;
  }

  async function registered(path: string, key: string, group: string | null): Promise<unknown> {
    delete env.registry[key];
    try {
      await env.inject(base + path);
    } catch {
      throw new TrainerPackError('missing', group);
    }
    if (!Object.prototype.hasOwnProperty.call(env.registry, key)) throw new TrainerPackError('broken', group);
    const value = env.registry[key];
    delete env.registry[key];
    return value;
  }

  const index = () => once('trainer/index', async () => {
    const value = await registered('index.js', 'trainer/index', null);
    if (!validateTrainerIndexShape(value)) throw new TrainerPackError('invalid', null, problemsOf(validateTrainerIndexShape.errors));
    return value;
  });

  return {
    index,
    async pack(group) {
      const entry = (await index()).packs.find(pack => pack.id === group);
      if (!entry) throw new TrainerPackError('missing', group);
      const key = `trainer/pack/${group}`;
      return once(key, async () => {
        const value = await registered(entry.file, key, group);
        // These are the bytes the build validated (scripts/trainer-packs.mjs): checking the schema again would cost
        // about half of the load.
        if (await sha256(trainerScript(key, value)) !== entry.hash) throw new TrainerPackError('wrong-hash', group);
        return value as TrainerPack;
      });
    },
  };
}
