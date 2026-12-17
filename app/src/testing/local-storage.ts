import { vi } from 'vitest';

export function local() {
  const raw = new Map<string, string>([['other', 'untouched']]);
  return {
    raw, get length() { return raw.size; },
    key: (i: number) => Array.from(raw.keys())[i] ?? null,
    getItem: (k: string) => raw.get(k) ?? null,
    removeItem: (key: string) => { raw.delete(key); },
    setItem: vi.fn((k: string, value: string) => { raw.set(k, value); })
  };
}
