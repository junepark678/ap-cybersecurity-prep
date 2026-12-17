import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { findDuplicateKey } from './strict-json';
import { repoRoot } from './test-support';

describe('findDuplicateKey', () => {
  it('finds a repeated key and says where its object is', () => {
    expect(findDuplicateKey('{"a":1,"a":2}')).toEqual({ key: 'a', path: '' });
    expect(findDuplicateKey('{"a":{"b":[{"c":1,"c":2}]}}')).toEqual({ key: 'c', path: 'a.b[0]' });
  });

  it('compares keys after decoding, as a parser would', () => {
    expect(findDuplicateKey('{"a":1,"\\u0061":2}')).toEqual({ key: 'a', path: '' });
  });

  it('accepts the same key in different objects, and braces or quotes inside strings', () => {
    expect(findDuplicateKey('{"a":{"a":1},"b":[{"a":1},{"a":2}],"c":"{\\"a\\":1,\\"a\\":2}","d":"]}"}')).toBeNull();
    expect(findDuplicateKey('{"__proto__":1,"constructor":2}')).toBeNull();
    expect(findDuplicateKey('[1, 2.5e3, true, false, null, "x", {}, []]')).toBeNull();
  });

  it('refuses text that is not JSON at all, including the constants Python refuses too', () => {
    for (const text of ['{"a":1,}', '{"a":NaN}', '{"a":Infinity}', '']) expect(() => findDuplicateKey(text), text).toThrow(SyntaxError);
  });

  it('flags the repository’s duplicate-key samples and passes a clean package', () => {
    const read = (name: string) => readFileSync(`${repoRoot}schemas/samples/${name}`, 'utf8');
    expect(findDuplicateKey(read('invalid/duplicate-key.json'))).not.toBeNull();
    expect(findDuplicateKey(read('invalid/duplicate-key-nested.json'))).not.toBeNull();
    expect(findDuplicateKey(read('valid/full.json'))).toBeNull();
  });
});
