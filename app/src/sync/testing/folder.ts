// The private store and the sync folder of ADR 0010 section 3.7, over in-memory disks, for the sync tests. Every call
// goes through a gate, so that a test can put it off, tear its write, make it fail or let the process die in it.
//
// A disk holds bytes, one per character. A replica of the folder is one device's copy of it: a synchroniser moves files
// between replicas by writing to them directly.
import {
  FOLDER_READ_PATH, PRIVATE_PATH, folderWritePath,
  type FolderState, type NativeError, type NativeFailure, type PrivateStore, type SyncFolder
} from '../../native/types';

export interface File { text: string; mtime: number }
export type Disk = Map<string, File>;

/** `fsync` is the end of a private append: its text can be read already and is taken back if this fails. */
export type Call = 'list' | 'read' | 'append' | 'fsync' | 'replace' | 'status' | 'pick' | 'forget';
export interface Op {
  call: Call;
  /** `private/…` or `folder/…` for a call on a file, else the store's name. */
  path: string;
  /** How much a write would put on the disk. */
  length: number;
}
/** Runs `effect`, or not. `tear(cut)` leaves what a write interrupted after `cut` bytes of its text leaves. */
export type Gate = <T>(op: Op, effect: () => T, tear: (cut: number) => void) => Promise<T>;
export const direct: Gate = async (_op, effect) => effect();

export const failure = (code: NativeError): NativeFailure => Object.assign(new Error(code), { code });

interface Rules {
  name: 'private' | 'folder';
  disk: Disk;
  readable(path: string): boolean;
  writable(path: string): boolean;
  /** Throws what the folder as a whole would, for a call that reads or writes. */
  reach(write: boolean): void;
  /** Android rewrites a folder file in place; elsewhere `replace` goes through a temporary file. */
  inPlace: boolean;
  clock: () => number;
  gate: Gate;
  /** The time `list` gives for a file last written at `mtime`. */
  listed?(mtime: number): number;
}

function store({ name, disk, readable, writable, reach, inPlace, clock, gate, listed = mtime => mtime }: Rules): PrivateStore {
  const put = (path: string, text: string): void => {
    disk.set(path, { text, mtime: clock() });
  };
  const textOf = (path: string): string => disk.get(path)?.text ?? '';
  const op = (call: Call, path: string, length = 0): Op => ({ call, path: path ? `${name}/${path}` : name, length });
  const call = <T>(which: Call, path: string, effect: () => T, length = 0, tear: (cut: number) => void = () => {}): Promise<T> =>
    gate(op(which, path, length), () => {
      const write = which === 'append' || which === 'replace';
      reach(write);
      if (path && !(write ? writable : readable)(path)) throw failure('bad-path');
      return effect();
    }, tear);
  /** A torn write happens only where the whole one would have. */
  const allowed = (path: string, expectedSize: number | undefined): boolean => {
    try { reach(true); } catch { return false; }
    return writable(path) && (expectedSize === undefined || textOf(path).length === expectedSize);
  };

  const append = (path: string, text: string, expectedSize: number): Promise<number> => call('append', path, () => {
    const old = textOf(path);
    if (old.length !== expectedSize) throw failure('size-mismatch');
    put(path, old + text);
    return old.length + text.length;
  }, text.length, cut => {
    if (allowed(path, expectedSize) && cut > 0) put(path, textOf(path) + text.slice(0, cut));
  });

  return {
    list: () => call('list', '', () => [...disk].filter(([path]) => readable(path))
      .map(([path, { text, mtime }]) => ({ path, size: text.length, mtime: listed(mtime) }))),
    read: (path, offset, max) => call('read', path, () => {
      const file = disk.get(path);
      if (!file) throw failure('missing');
      return { text: file.text.slice(offset, offset + max).replace(/[\u0080-￿]/g, '�'), eof: offset + max >= file.text.length };
    }),
    append: name === 'folder' ? append : async (path, text, expectedSize) => {
      const size = await append(path, text, expectedSize);
      return gate(op('fsync', path), () => size, () => {}).catch((error: unknown) => {
        put(path, textOf(path).slice(0, expectedSize));
        throw error;
      });
    },
    replace: (path, text, expectedSize) => call('replace', path, () => {
      if (expectedSize !== undefined && textOf(path).length !== expectedSize) throw failure('size-mismatch');
      put(path, text);
    }, text.length, cut => {
      if (inPlace && allowed(path, expectedSize)) put(path, text.slice(0, cut));
    })
  };
}

export const privateStore = (disk: Disk, clock: () => number, gate: Gate = direct): PrivateStore => {
  const rule = (path: string) => PRIVATE_PATH.test(path);
  return store({ name: 'private', disk, readable: rule, writable: rule, reach: () => {}, inPlace: false, clock, gate });
};

export interface FolderOptions {
  disk: Disk;
  /** The private disk of the installation: the native side reads its own id there at each write. */
  own: Disk;
  clock: () => number;
  platform?: 'linux' | 'android';
  gate?: Gate;
  /** Told of every write refused as outside this device's own names. */
  refused?: (path: string) => void;
  /** Some providers give whole seconds, or one time for every file. */
  listed?: (mtime: number) => number;
}

export type FakeFolder = SyncFolder & { state: FolderState };

export function syncFolder({ disk, own, clock, platform = 'linux', gate = direct, refused = () => {}, listed }: FolderOptions): FakeFolder {
  const ownId = (): string | null => {
    try {
      const { dev } = JSON.parse(own.get('trainer/device.json')!.text) as { dev: string };
      return /^[0-9a-f]{16}$/.test(dev) ? dev : null;
    } catch {
      return null;
    }
  };
  const files = store({
    name: 'folder', disk, clock, gate, listed, inPlace: platform === 'android',
    readable: path => FOLDER_READ_PATH.test(path),
    writable: path => {
      const dev = ownId();
      const fine = dev !== null && folderWritePath(dev).test(path);
      if (!fine) refused(path);
      return fine;
    },
    reach: write => {
      if (folder.state === 'off' || folder.state === 'missing') throw failure('missing');
      if (folder.state === 'no-permission' || (write && folder.state === 'read-only')) throw failure(folder.state);
    }
  });
  const whole = <T>(call: Call, effect: () => T): Promise<T> => gate({ call, path: 'folder', length: 0 }, effect, () => {});
  const folder: FakeFolder = {
    ...files,
    state: 'ready',
    status: () => whole('status', () => ({ state: folder.state, label: folder.state === 'off' ? null : 'Trainer folder' })),
    pick: () => whole('pick', () => { folder.state = 'ready'; return 'picked' as const; }),
    forget: () => whole('forget', () => { folder.state = 'off'; })
  };
  return folder;
}
