// Contract objects have ASCII member names, including the schema-checked module and item IDs.
// Serialize members directly so ECMAScript's ordering of integer-like names cannot affect the hash.
export function canonical(value: unknown): string {
  if (typeof value === 'string') return JSON.stringify(value.normalize('NFC'));
  if (Array.isArray(value)) return `[${value.map(canonical).join(',')}]`;
  if (value !== null && typeof value === 'object') {
    const normalized = new Map(Object.entries(value).map(([key, item]) => [key.normalize('NFC'), item]));
    return `{${[...normalized.keys()].sort().map(key => `${JSON.stringify(key)}:${canonical(normalized.get(key))}`).join(',')}}`;
  }
  return JSON.stringify(value);
}
