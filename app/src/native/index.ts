// The real bridge to the shell (ADR 0010 section 3.7), and the one module that imports Tauri. It only works inside the
// app: the browser build and the tests use the fakes in `trainer/fakes.ts`.
import { invoke, isTauri } from '@tauri-apps/api/core';
import { NATIVE_ERRORS, type DeviceHost, type NativeFailure, type PrivateStore, type SyncFolder } from './types';

/** A rejection carries `{code, message}` from our commands. Anything else, such as Tauri's own text, is `io`. */
function failure(reason: unknown): NativeFailure {
  const { code, message } = (reason ?? {}) as { code?: unknown; message?: unknown };
  return Object.assign(new Error(typeof message === 'string' ? message : String(reason)), {
    code: NATIVE_ERRORS.find(known => known === code) ?? 'io'
  });
}

async function call<T>(command: string, args?: Record<string, unknown>): Promise<T> {
  try {
    return await invoke<T>(command, args);
  } catch (reason) {
    throw failure(reason);
  }
}

const store = (name: 'private' | 'folder'): PrivateStore => ({
  list: () => call(`trainer_${name}_list`),
  read: (path, offset, max) => call(`trainer_${name}_read`, { path, offset, max }),
  append: (path, text, expectedSize) => call(`trainer_${name}_append`, { path, text, expectedSize }),
  replace: async (path, text, expectedSize) => { await call(`trainer_${name}_replace`, { path, text, expectedSize }); }
});

export const privateStore: PrivateStore = store('private');

export const syncFolder: SyncFolder = {
  ...store('folder'),
  status: () => call('trainer_folder_status'),
  pick: () => call('trainer_folder_pick'),
  forget: async () => { await call('trainer_folder_forget'); }
};

export const deviceHost: DeviceHost = {
  info: () => call('trainer_device_info'),
  keepAwake: async on => { await call('trainer_keep_awake', { on }); }
};

export interface NativeBridge { store: PrivateStore; folder: SyncFolder; device: DeviceHost }
/** The bridge inside the app, on Linux and Android, and null in a browser. */
export const nativeBridge = (): NativeBridge | null => isTauri() ? { store: privateStore, folder: syncFolder, device: deviceHost } : null;
