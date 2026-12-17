// Duplicate-key detection for JSON text.
//
// `JSON.parse` keeps the last of two equal keys and says nothing, so once a package has been parsed
// the repetition cannot be seen any more. `apcy validate` refuses such a file (yamlio.py), and the
// app has to as well, but it can only do so while it still holds the text: at build time, when the
// package file is read and before it is wrapped into the data scripts. The browser never sees the
// text, only the already-parsed registration, so the loader cannot make this check.
//
// This file imports nothing and uses only syntax that Node strips by itself, so a build script can
// import it directly (`./src/content/strict-json.ts`) as well as the bundler and tests.

export interface DuplicateKey {
  /** The repeated key, with escapes decoded (`"a"` and `"a"` are the same key). */
  key: string;
  /** Where the repeated key's object sits, as `a.b[0]`; empty for the top level. */
  path: string;
}

/**
 * The first repeated key in `text`, or null. Throws a SyntaxError when `text` is not JSON at all
 * (NaN, Infinity and trailing commas included), as `apcy validate` also refuses those.
 */
export function findDuplicateKey(text: string): DuplicateKey | null {
  JSON.parse(text); // from here on the text is known to be well formed
  let offset = 0;
  const skipSpace = (): void => {
    while (offset < text.length && ' \t\n\r'.includes(text[offset])) offset += 1;
  };
  const readString = (): string => {
    const start = offset;
    offset += 1;
    while (text[offset] !== '"') offset += text[offset] === '\\' ? 2 : 1;
    offset += 1;
    return JSON.parse(text.slice(start, offset)) as string;
  };
  const visit = (path: string): DuplicateKey | null => {
    skipSpace();
    const first = text[offset];
    if (first === '{') {
      offset += 1;
      const seen = new Set<string>();
      skipSpace();
      while (text[offset] !== '}') {
        skipSpace();
        const key = readString();
        if (seen.has(key)) return { key, path };
        seen.add(key);
        skipSpace();
        offset += 1; // the colon
        const found = visit(path ? `${path}.${key}` : key);
        if (found) return found;
        skipSpace();
        if (text[offset] === ',') offset += 1;
      }
      offset += 1;
      return null;
    }
    if (first === '[') {
      offset += 1;
      skipSpace();
      for (let index = 0; text[offset] !== ']'; index += 1) {
        const found = visit(`${path}[${index}]`);
        if (found) return found;
        skipSpace();
        if (text[offset] === ',') offset += 1;
        skipSpace();
      }
      offset += 1;
      return null;
    }
    if (first === '"') readString();
    else while (offset < text.length && !',]} \t\n\r'.includes(text[offset])) offset += 1;
    return null;
  };
  return visit('');
}
