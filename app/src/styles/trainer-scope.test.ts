import { globSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

const src = resolve(import.meta.dirname, '..');
const classesOf = (text: string) => [...text.matchAll(/\.([A-Za-z][\w-]*)/g)].map(([, name]) => name);

/** The selectors of a stylesheet, one by one: a comma inside `:is(…)` does not part two of them. */
function selectorsOf(file: string): string[] {
  const css = readFileSync(resolve(src, file), 'utf8').replace(/\/\*[^]*?\*\//g, '');
  return [...css.matchAll(/([^{};]+)\{/g)].map(([, head]) => head.trim()).filter(head => !head.startsWith('@')).flatMap(head => {
    const parts = [''];
    let deep = 0;
    for (const char of head) {
      if (char === '(') deep += 1;
      if (char === ')') deep -= 1;
      if (char === ',' && !deep) parts.push(''); else parts[parts.length - 1] += char;
    }
    return parts.map(part => part.trim());
  });
}

describe('the stylesheets of the Trainer', () => {
  // The phone's stylesheet is the Trainer's as well: it dresses the Trainer's pages for the phone, under classes of its own.
  const files = globSync('**/*.css', { cwd: src }).sort(), own = files.filter(file => /^(screens\/trainer|shell\/phone)\//.test(file));
  const taken = new Set(files.filter(file => !own.includes(file)).flatMap(selectorsOf).flatMap(classesOf));

  it('leave the exam alone: both are in one desktop app, so a rule on a class of the exam names one of the Trainer as well', () => {
    expect(own.length).toBeGreaterThan(5);
    expect(taken).toContain('TextButton');
    const reaching = own.flatMap(file => selectorsOf(file)
      .filter(selector => { const names = classesOf(selector); return names.length > 0 && names.every(name => taken.has(name)); })
      .map(selector => `${file}: ${selector}`));
    expect(reaching).toEqual([]);
  });
});
