// A Web Storage stand-in with switches for the failures ADR 0001 section 5 names: storage that
// throws on access, and writes refused for quota.
export class MemoryStorage implements Storage {
  private data = new Map<string, string>();
  failWrites = false;
  writes = 0;
  get length(): number { return this.data.size; }
  clear(): void { this.data.clear(); }
  getItem(key: string): string | null { return this.data.has(key) ? this.data.get(key)! : null; }
  key(index: number): string | null { return [...this.data.keys()][index] ?? null; }
  removeItem(key: string): void { this.data.delete(key); }
  setItem(key: string, value: string): void {
    if (this.failWrites) {
      const error = new Error('quota');
      error.name = 'QuotaExceededError';
      throw error;
    }
    this.writes++;
    this.data.set(key, String(value));
  }
}
