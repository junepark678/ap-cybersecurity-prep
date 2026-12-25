import { describe, expect, it } from 'vitest';
import { openEventLog } from './log';
import { webPrivateStore } from './store-web';

const PATH = 'trainer/own/2026-12.jsonl';

function memoryStorage(): Storage {
  const values = new Map<string, string>();
  return {
    get length() { return values.size; },
    key: index => [...values.keys()][index] ?? null,
    getItem: key => values.get(key) ?? null,
    setItem: (key, value) => { values.set(key, value); },
    removeItem: key => { values.delete(key); },
    clear: () => values.clear()
  };
}

describe('the browser store', () => {
  it('keeps the promises of a private store', async () => {
    const storage = memoryStorage(), store = webPrivateStore(storage, () => 7);
    storage.setItem('apcy:v1:index', 'the exams');
    await expect(store.read(PATH, 0, 9)).rejects.toMatchObject({ code: 'missing' });
    expect(await store.append(PATH, 'one:1\n', 0)).toBe(6);
    await expect(store.append(PATH, 'two\n', 0)).rejects.toMatchObject({ code: 'size-mismatch' });
    expect(await store.append(PATH, 'two\n', 6)).toBe(10);
    expect(await store.read(PATH, 0, 4)).toEqual({ text: 'one:', eof: false });
    expect(await store.read(PATH, 4, 99)).toEqual({ text: '1\ntwo\n', eof: true });
    await expect(store.replace(PATH, '', 3)).rejects.toMatchObject({ code: 'size-mismatch' });
    await store.replace(PATH, 'new\n', 10);
    expect(await store.list()).toEqual([{ path: PATH, size: 4, mtime: 7 }]);
    await expect(store.append('trainer/other', 'x', 0)).rejects.toMatchObject({ code: 'bad-path' });
    expect(storage.getItem('apcy:v1:index')).toBe('the exams');
  });

  it('reports a full or refused storage', async () => {
    const throwing = (name: string): Storage => ({ ...memoryStorage(), setItem() { throw Object.assign(new Error(), { name }); } });
    await expect(webPrivateStore(throwing('QuotaExceededError')).append(PATH, 'x\n', 0)).rejects.toMatchObject({ code: 'no-space' });
    await expect(webPrivateStore(throwing('SecurityError')).replace(PATH, 'x\n')).rejects.toMatchObject({ code: 'no-permission' });
  });

  it('holds a log across a reload', async () => {
    const storage = memoryStorage();
    let ids = 0;
    const open = () => openEventLog(webPrivateStore(storage), () => 1798163441379, bytes => (++ids).toString(16).padStart(bytes * 2, '0'),
      async () => ({ name: 'Browser', platform: 'web', app: '0', tz: 'UTC' }));
    const line = await (await open()).append({ type: 'sheet', skill: 'cy-3-4', rev: 1, ms: 1 });
    expect((await open()).lines().map(each => each.raw)).toContain(line.raw);
  });
});
