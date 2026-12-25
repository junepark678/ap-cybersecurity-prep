import { beforeEach, describe, expect, it, vi } from 'vitest';
import { invoke, isTauri } from '@tauri-apps/api/core';
import { deviceHost, nativeBridge, privateStore, syncFolder } from './index';

vi.mock('@tauri-apps/api/core', () => ({ invoke: vi.fn(), isTauri: vi.fn() }));
const sent = vi.mocked(invoke);

beforeEach(() => { sent.mockReset(); });

describe('the native bridge', () => {
  it('calls exactly the commands of the shell, with the arguments they name', async () => {
    await privateStore.list();
    await privateStore.read('p', 1, 2);
    await privateStore.append('p', 't', 3);
    await privateStore.replace('p', 't');
    await syncFolder.status();
    await syncFolder.pick();
    await syncFolder.forget();
    await syncFolder.list();
    await syncFolder.read('f', 0, 9);
    await syncFolder.append('f', 't', 0);
    await syncFolder.replace('f', 't', 4);
    await deviceHost.info();
    await deviceHost.keepAwake(true);
    // The list check-desktop-config.mjs pins on the Rust side.
    expect(sent.mock.calls.map(([command]) => command)).toEqual([
      'trainer_private_list', 'trainer_private_read', 'trainer_private_append', 'trainer_private_replace',
      'trainer_folder_status', 'trainer_folder_pick', 'trainer_folder_forget', 'trainer_folder_list', 'trainer_folder_read',
      'trainer_folder_append', 'trainer_folder_replace', 'trainer_device_info', 'trainer_keep_awake'
    ]);
    expect(sent.mock.calls.map(([, args]) => args).filter(Boolean)).toEqual([
      { path: 'p', offset: 1, max: 2 }, { path: 'p', text: 't', expectedSize: 3 }, { path: 'p', text: 't', expectedSize: undefined },
      { path: 'f', offset: 0, max: 9 }, { path: 'f', text: 't', expectedSize: 0 }, { path: 'f', text: 't', expectedSize: 4 },
      { on: true }
    ]);
  });

  it('rejects with the code of the command, and with io for anything else', async () => {
    sent.mockRejectedValueOnce({ code: 'size-mismatch', message: 'the file has another size' });
    await expect(privateStore.append('p', 't', 1)).rejects.toMatchObject({ code: 'size-mismatch', message: 'the file has another size' });
    sent.mockRejectedValueOnce('Command trainer_folder_list not allowed by ACL');
    await expect(syncFolder.list()).rejects.toMatchObject({ code: 'io', message: 'Command trainer_folder_list not allowed by ACL' });
  });

  it('is there inside the app only', () => {
    vi.mocked(isTauri).mockReturnValue(false);
    expect(nativeBridge()).toBeNull();
    vi.mocked(isTauri).mockReturnValue(true);
    expect(nativeBridge()).toEqual({ store: privateStore, folder: syncFolder, device: deviceHost });
  });
});
