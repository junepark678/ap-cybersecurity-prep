import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../../src/trainer/fakes';
import type { NativeError, FolderState } from '../../src/native/types';

/*
 * The app's shell for a page in a plain browser, put in place before the page's own scripts: what `@tauri-apps/api`
 * calls, over the fakes of the native bridge. The page then runs its real bridge (`src/native`). The two disks are kept
 * for the tab, so that a reload is the app opened again.
 */
export interface NativeControl {
  /** This device's own files, and the folder that is shared with the others. */
  files: Map<string, string>;
  shared: Map<string, string>;
  awake(): boolean;
  /** Every private call of that kind fails while `code` is set. */
  fail(call: 'list' | 'append', code: NativeError | null): void;
}
declare global {
  interface Window { native?: NativeControl }
}

const KEPT = 'e2e:native';
const kept = JSON.parse(sessionStorage.getItem(KEPT) ?? 'null') as { files: [string, string][]; shared: [string, string][]; state: FolderState } | null;

// The phone app has Next up on (#674). The specs of Start and of timed sets are about the other way, as if the learner
// had switched it off. `next=default` in the address leaves the switch as the app finds it.
if (!/[?&]next=default/.test(location.search) && localStorage.getItem('apcy:next-up') === null) localStorage.setItem('apcy:next-up', 'off');

const store = fakePrivateStore(Date.now);
for (const [path, text] of kept?.files ?? []) store.files.set(path, text);
const shared = new Map(kept?.shared);
// The native side reads the id at each write, as this does.
const folder = fakeSyncFolder(() => (JSON.parse(store.files.get('trainer/device.json') ?? '{}') as { dev?: string }).dev ?? '', shared, Date.now);
folder.setState(kept?.state ?? 'off');
const platform = /[?&]platform=android/.test(location.search) ? 'android' : 'linux';
const device = fakeDeviceHost({ name: platform === 'android' ? 'Pixel' : 'Laptop', platform, app: '0.1.0', webview: '140.0' });

const commands: Record<string, (args: never) => Promise<unknown>> = {
  trainer_folder_status: () => folder.status(), trainer_folder_pick: () => folder.pick(), trainer_folder_forget: () => folder.forget(),
  trainer_device_info: () => device.info(), trainer_keep_awake: ({ on }: { on: boolean }) => device.keepAwake(on),
};
for (const [name, files] of [['private', store], ['folder', folder]] as const) Object.assign(commands, {
  [`trainer_${name}_list`]: () => files.list(),
  [`trainer_${name}_read`]: ({ path, offset, max }: { path: string; offset: number; max: number }) => files.read(path, offset, max),
  [`trainer_${name}_append`]: ({ path, text, expectedSize }: { path: string; text: string; expectedSize: number }) => files.append(path, text, expectedSize),
  [`trainer_${name}_replace`]: ({ path, text, expectedSize }: { path: string; text: string; expectedSize?: number }) => files.replace(path, text, expectedSize),
});

Object.assign(window, {
  isTauri: true,
  __TAURI_INTERNALS__: {
    async invoke(command: string, args: never) {
      try {
        if (!commands[command]) throw new Error(`Command ${command} not found`);
        return await commands[command](args);
      } catch (error) {
        // A command rejects with a plain object.
        const { code, message } = error as { code?: string; message: string };
        throw code ? { code, message } : message;
      } finally {
        sessionStorage.setItem(KEPT, JSON.stringify({ files: [...store.files], shared: [...shared], state: (await folder.status()).state }));
      }
    },
  },
});
window.native = { files: store.files, shared, awake: () => device.awake, fail: (call, code) => store.fail(call, code) };
