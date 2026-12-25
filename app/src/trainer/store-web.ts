// A `PrivateStore` over `localStorage`, for the browser build and tests. The packaged app keeps its log in files through
// the native bridge and must never end up here: nothing picks this store by itself, and it has no default storage and no
// fallback. Whoever builds the browser host passes `localStorage` in by name.
import { PRIVATE_PATH, type NativeError, type NativeFailure, type PrivateStore } from '../native/types';

const PREFIX = 'apcy:trainer:';

const failure = (code: NativeError): NativeFailure => Object.assign(new Error(code), { code });

export function webPrivateStore(storage: Storage, clock: () => number = Date.now): PrivateStore {
  const check = (path: string): void => {
    if (!PRIVATE_PATH.test(path)) throw failure('bad-path');
  };
  const guard = <T>(run: () => T): T => {
    try { return run(); } catch (error) {
      const { name } = error as Error;
      if (name === 'QuotaExceededError') throw failure('no-space');
      if (name === 'SecurityError') throw failure('no-permission');
      throw failure('io');
    }
  };
  // One value holds the time and the text, `<mtime>:<text>`, so that a write changes both or neither.
  const get = (path: string): { mtime: number; text: string } | null => {
    const value = guard(() => storage.getItem(PREFIX + path));
    if (value === null) return null;
    const colon = value.indexOf(':');
    return { mtime: Number(value.slice(0, colon)), text: value.slice(colon + 1) };
  };
  const set = (path: string, text: string): void => guard(() => storage.setItem(PREFIX + path, `${clock()}:${text}`));

  return {
    async list() {
      const keys = guard(() => Array.from({ length: storage.length }, (_, index) => storage.key(index)));
      return keys.flatMap(key => {
        const path = key?.startsWith(PREFIX) ? key.slice(PREFIX.length) : '';
        const file = PRIVATE_PATH.test(path) ? get(path) : null;
        return file ? [{ path, size: file.text.length, mtime: file.mtime }] : [];
      });
    },
    async read(path, offset, max) {
      check(path);
      const file = get(path);
      if (!file) throw failure('missing');
      return { text: file.text.slice(offset, offset + max), eof: offset + max >= file.text.length };
    },
    async append(path, text, expectedSize) {
      check(path);
      const old = get(path)?.text ?? '';
      if (old.length !== expectedSize) throw failure('size-mismatch');
      set(path, old + text);
      return old.length + text.length;
    },
    async replace(path, text, expectedSize) {
      check(path);
      if (expectedSize !== undefined && (get(path)?.text ?? '').length !== expectedSize) throw failure('size-mismatch');
      set(path, text);
    }
  };
}
