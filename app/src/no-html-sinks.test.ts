import { readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

// Everything the app shows is text. Catalogue strings and exam fields are drawn as text nodes; none
// of the ways of turning a string into markup, script or a URL is used anywhere in what ships.
const root = fileURLToPath(new URL('./', import.meta.url));
const shipped: string[] = [];
(function collect(directory: string): void {
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    const path = `${directory}${entry.name}`;
    if (entry.isDirectory()) { if (entry.name !== 'generated') collect(`${path}/`); }
    else if (/\.(ts|tsx)$/.test(entry.name) && !/\.test\.tsx?$/.test(entry.name) && entry.name !== 'test-support.ts') shipped.push(path);
  }
})(root);

const SINKS = /\b(dangerouslySetInnerHTML|innerHTML|outerHTML|insertAdjacentHTML|document\.write|srcdoc|createContextualFragment|DOMParser|setHTML(?:Unsafe)?)\b|\beval\s*\(|\bnew\s+Function\b/;

/**
 * The file without its comment lines, which may name a sink to say it is forbidden, and without the one import of
 * ProseMirror's schema parser (#93): it reads DOM nodes into the response schema and never parses a string. It must be
 * imported under the alias `SchemaParser`, so any other use of the name, the browser's string parser included, still
 * fails below.
 */
const SCHEMA_PARSER = /\bDOMParser as SchemaParser\b(?=[^\n]*from 'prosemirror-model')/;
const code = (source: string): string => source.split('\n').filter((line) => !/^\s*(\/\/|\/\*|\*)/.test(line))
  .map((line) => line.replace(SCHEMA_PARSER, 'SchemaParser')).join('\n');

describe('no HTML sinks in shipped code', () => {
  it('detects unsafe HTML setters', () => {
    expect('node.setHTMLUnsafe(value)').toMatch(SINKS);
  });
  it('exempts only the aliased import of ProseMirror\'s schema parser', () => {
    expect(code("import { DOMParser as SchemaParser } from 'prosemirror-model';")).not.toMatch(SINKS);
    expect(code("import { DOMParser } from 'prosemirror-model';")).toMatch(SINKS);
    expect(code('new DOMParser().parseFromString(text, "text/html")')).toMatch(SINKS);
  });
  it('finds the source files it is meant to check', () => {
    expect(shipped.map((path) => path.slice(root.length))).toEqual(expect.arrayContaining(['shell/app.tsx', 'main.tsx', 'content/loader.ts', 'content/exam-catalogue.ts', 'text/catalogue.ts', 'components/Dialog.tsx', 'gallery/Gallery.tsx',
      'render/Blocks.tsx', 'render/plan.ts', 'render/dom-contract.ts', 'gallery/BlockGallery.tsx']));
  });
  for (const path of shipped)
    it(`${path.slice(root.length)} uses none`, () => { expect(code(readFileSync(path, 'utf8'))).not.toMatch(SINKS); });
});
