// Loads the data of the Licences page (#606), which `scripts/licences.mjs` writes: the list first, the texts when one is
// wanted. Two classic scripts on APCY_DATA, as the question packs are, so they load without a network anywhere.
import { browserScriptEnvironment, type ScriptEnvironment } from './script-env';

export interface LicencePackage {
  name: string; version: string; licence: string;
  /** Where the unmodified source is, for a licence that asks for it. */
  source?: string;
  /** Places in the list of texts. */
  texts: number[];
}
export interface LicenceGroup { id: 'web' | 'fonts' | 'rust' | 'java'; packages: LicencePackage[] }
export interface Licences {
  list(): Promise<readonly LicenceGroup[]>;
  texts(): Promise<readonly string[]>;
}

/** What loads is kept; what fails is not, so asking again reads the file again. */
export function createLicences(env: ScriptEnvironment = browserScriptEnvironment()): Licences {
  const kept = new Map<string, Promise<unknown>>();
  function read<T>(name: 'index' | 'texts'): Promise<T[]> {
    const key = `licences/${name}`;
    let found = kept.get(key) as Promise<T[]> | undefined;
    if (!found) {
      found = env.inject(`${key}.js`).then(() => {
        const value = env.registry[key];
        // The desktop host answers with a page for a file that is missing, so nothing registers.
        if (!Array.isArray(value)) throw new Error(key);
        return value as T[];
      });
      kept.set(key, found);
      found.catch(() => kept.delete(key));
    }
    return found;
  }
  return { list: () => read<LicenceGroup>('index'), texts: () => read<string>('texts') };
}
