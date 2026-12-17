import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { App } from './app';
import { CATALOGUE_VERSION } from '../content/exam-catalogue';
import { entryFor, readRepoJson } from '../content/test-support';
import { text } from '../text/catalogue';

type Json = Record<string, any>;

const mini = entryFor(readRepoJson('exams/fixtures/fx-mini/package.json'));
const full = { ...entryFor(readRepoJson('exams/fixtures/fx-full/package.json')), order: 1 };
const { question_count: _count, ...withoutCount } = mini;
const catalogue = (exams: unknown[]): Json => ({ schema_version: CATALOGUE_VERSION, exams });

/** Every element and text in a rendered tree, without a DOM: Preact builds the tree before it touches one. */
function walk(node: unknown, visit: (node: VNode<Json> | string) => void): void {
  if (Array.isArray(node)) { node.forEach((child) => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  // A component is drawn by calling it, as Preact does; an element is visited and its children walked.
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const render = (value: unknown) => App({ catalogue: value }) as VNode<Json>;
const words = (value: unknown): string[] => { const out: string[] = []; walk(render(value), (node) => { if (typeof node === 'string') out.push(node); }); return out; };

describe('the first screen', () => {
  it('lists the fixtures with their question counts, in catalogue order', () => {
    expect(words(catalogue([full, mini]))).toEqual([text.fixtureNote, text.heading, mini.title, '8 questions', full.title, '60 questions']);
  });

  it('shows a plain failure when no catalogue was registered', () => {
    expect(words(undefined)).toEqual([text.heading, text.loadError]);
  });

  // A catalogue that is present but unusable used to throw while rendering (`exams: [null]`) or
  // draw the placeholder `{count} questions`; now the screen says what is wrong with it.
  const unusable: [string, unknown, string][] = [
    ['an exam that is null', catalogue([null]), 'The exam catalogue is invalid at exams[0]: the value must have type object.'],
    ['an exam with no question count', catalogue([withoutCount]), 'The exam catalogue is invalid at exams[0].question_count: the field question_count is missing.'],
    ['a question count that is text', catalogue([{ ...mini, question_count: 'many' }]), 'The exam catalogue is invalid at exams[0].question_count: the value must have type integer.'],
    ['a catalogue that is not an object', 'oops', 'The exam catalogue is invalid at (whole file): the value must have type object.'],
    ['a catalogue of another version', { schema_version: 9, exams: [mini] }, 'The exam catalogue is invalid at schema_version: the catalogue version 9 is not supported; expected 1.'],
    ['an exams field that is not a list', { schema_version: 1, exams: 'none' }, 'The exam catalogue is invalid at exams: the value must have type array.']
  ];
  for (const [name, value, detail] of unusable) {
    it(`refuses ${name} on screen, without throwing and without a placeholder`, () => {
      expect(() => render(value)).not.toThrow();
      const shown = words(value);
      expect(shown).toEqual([text.heading, text.loadError, detail]);
      expect(shown.join(' ')).not.toMatch(/\{count\}|\{|undefined|NaN/);
    });
  }

  it('marks the failure as an alert', () => {
    let alert: string | undefined;
    walk(render(catalogue([null])), (node) => { if (typeof node !== 'string' && node.props?.role === 'alert') alert = String(node.props.children); });
    expect(alert).toBe(text.loadError);
  });

  it('draws exam titles as text, never as markup', () => {
    const hostile = '<img src=x onerror=alert(1)>';
    const tree = render(catalogue([{ ...mini, title: hostile }]));
    const sinks: string[] = [];
    let titled = false;
    walk(tree, (node) => {
      if (typeof node === 'string') { if (node === hostile) titled = true; return; }
      for (const prop of Object.keys(node.props ?? {})) if (/^(dangerouslySetInnerHTML|innerHTML|outerHTML|srcdoc|href|src)$/i.test(prop) || /^on/i.test(prop)) sinks.push(prop);
    });
    expect(titled).toBe(true); // the title is a child string, which Preact draws as a text node
    expect(sinks).toEqual([]);
  });
});
