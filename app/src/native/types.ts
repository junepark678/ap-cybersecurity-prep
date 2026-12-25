// The native bridge the Trainer uses (ADR 0010 section 3.7). Types and path rules only: `native/index.ts` will hold the
// calls and is the one module that may import `@tauri-apps/api/core`. The browser build and the tests use the fakes in
// `trainer/fakes.ts`.

export const NATIVE_ERRORS = ['size-mismatch', 'missing', 'no-permission', 'read-only', 'no-space', 'bad-path', 'io'] as const;
export type NativeError = (typeof NATIVE_ERRORS)[number];
/** What a call rejects with. `code` is the contract; `message` is for the Details view and never parsed. */
export interface NativeFailure extends Error { readonly code: NativeError }

/** `size` is in bytes, `mtime` in epoch milliseconds. */
export interface Entry { path: string; size: number; mtime: number }

/**
 * Text files under fixed paths. Everything we write is ASCII, so one byte is one character and `offset`, `max` and
 * `expectedSize` count both. `read` gives U+FFFD for each byte that is not ASCII, which keeps that true for any file.
 */
export interface PrivateStore {
  /** Every file whose path the rules below allow; other names are left out. */
  list(): Promise<Entry[]>;
  /** One call reads from one version of the file. Two calls may not, so a folder file is always read whole in one. */
  read(path: string, offset: number, max: number): Promise<{ text: string; eof: boolean }>;
  /**
   * Adds `text`, waits for fsync and resolves to the new size. Creates the file when `expectedSize` is 0 and there is
   * none. Rejects with `size-mismatch`, writing nothing, when the file has another size. After any other rejection the
   * file may end in part of `text`, so read its tail before writing again.
   */
  append(path: string, text: string, expectedSize: number): Promise<number>;
  /**
   * Puts `text` in place of the whole file: a temporary file, fsync, then rename (Android's folder: rewritten in place).
   * With `expectedSize` it rejects with `size-mismatch`, writing nothing, when the file has another size; 0 also
   * stands for no file.
   */
  replace(path: string, text: string, expectedSize?: number): Promise<void>;
}

export type FolderState = 'off' | 'ready' | 'missing' | 'no-permission' | 'read-only';
export interface SyncFolder extends PrivateStore {
  /**
   * `label` names the folder for the learner and ends in the folder's own name, as `Documents/apcy-sync` does: that is
   * how a choice of `v1` itself, or of a device's directory in it, is noticed. `nested` is the name of a folder directly
   * inside this one that holds `v1/`, when this one does not, or, with neither, one that Syncthing keeps. Where a bridge
   * leaves it out, a folder one level too high looks like an empty one. `marker` is whether Syncthing keeps this folder:
   * it holds a `.stfolder`, or on Linux lies inside a folder that does.
   */
  status(): Promise<{ state: FolderState; label: string | null; nested?: string | null; marker?: boolean }>;
  pick(): Promise<'picked' | 'cancelled'>;
  forget(): Promise<void>;
}

/** `trainer_device_info` and `trainer_keep_awake`. `webview` is the engine's version, checked at start on Android. */
export interface DeviceInfo { name: string; platform: 'linux' | 'android'; app: string; webview: string }
export interface DeviceHost {
  info(): Promise<DeviceInfo>;
  keepAwake(on: boolean): Promise<void>;
}

// The path rules. The Rust and Kotlin sides hold the same patterns and refuse anything else with `bad-path` before
// touching the disk.
const MONTH = '[0-9]{4}-(?:0[1-9]|1[0-2])';
const DEVICE = '[0-9a-f]{16}';
const CONFLICT = '(?:\\.sync-conflict-[0-9]{8}-[0-9]{6}-[A-Z0-9]{7})*';
export const PRIVATE_PATH = new RegExp(`^trainer/(?:own/${MONTH}\\.jsonl|seen/${DEVICE}\\.jsonl|(?:device|sync|draft)\\.json)$`);
export const FOLDER_READ_PATH = new RegExp(
  `^(?:v1/${DEVICE}/(?:${MONTH}|carry-${DEVICE})${CONFLICT}\\.jsonl|packs/[a-z0-9]{1,24}\\.json|reports/${DEVICE}\\.json)$`);
/** What the installation whose id is `dev` may write in the folder. The native side reads that id at each write. */
export const folderWritePath = (dev: string): RegExp =>
  new RegExp(`^(?:v1/${dev}/(?:${MONTH}|carry-${DEVICE})\\.jsonl|reports/${dev}\\.json)$`);
