import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { BLOCK_KINDS, type ContentBlock } from '../content/types';
import { readRepoJson } from '../content/test-support';
import { Blocks, RENDERERS } from './Blocks';
import { BLOCK_ATTRIBUTE, OFFSET_ATTRIBUTE, SCOPE_ATTRIBUTE } from './dom-contract';
import { planRuns, planText, planBlocks } from './plan';
import { allFixtureBlocks, FIXTURES, fixturePackage, fixtureScopes } from './test-scopes';

type Json = Record<string, any>;
type Visit = (node: VNode<Json> | string) => void;

/** Every element and text in a rendered tree, without a DOM: Preact builds the tree before it touches one. */
function walk(node: unknown, visit: Visit): void {
  if (Array.isArray(node)) { node.forEach((child) => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const render = (blocks: ContentBlock[], scope = 'scope', exam = 'fx-full') => Blocks({ blocks, scope, exam }) as VNode<Json>;
const elements = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, (node) => { if (typeof node !== 'string') out.push(node); }); return out; };
/** The text the DOM would hold, joined in document order. */
const textOf = (tree: unknown) => { const out: string[] = []; walk(tree, (node) => { if (typeof node === 'string') out.push(node); }); return out.join(''); };
/** The runs as drawn: each element carrying an offset, with the one string it holds. */
function drawnRuns(tree: unknown): [number, string][] {
  return elements(tree).filter((node) => OFFSET_ATTRIBUTE in (node.props ?? {})).map((node) => {
    const children = [node.props.children].flat();
    expect(children, 'a run holds exactly one string').toHaveLength(1);
    expect(typeof children[0]).toBe('string');
    return [node.props[OFFSET_ATTRIBUTE] as number, children[0] as string];
  });
}

const schemaKinds = readRepoJson('schemas/blocks.schema.json').$defs.block.properties.type.enum as string[];

describe('one renderer per block kind', () => {
  it('has a renderer for every kind of blocks.schema.json and for nothing else', () => {
    expect(Object.keys(RENDERERS).sort()).toEqual([...schemaKinds].sort());
    expect([...BLOCK_KINDS]).toEqual(schemaKinds);
  });

  for (const kind of schemaKinds) {
    it(`renders a ${kind} block from the fixtures`, () => {
      const block = allFixtureBlocks().find((candidate) => candidate.type === kind);
      expect(block, `the fixtures hold a ${kind} block`).toBeDefined();
      const tree = render([block!]);
      const blocks = elements(tree).filter((node) => BLOCK_ATTRIBUTE in (node.props ?? {}));
      expect(blocks[0]?.props[BLOCK_ATTRIBUTE]).toBe('0');
      expect(textOf(tree)).toBe(planText(planBlocks([block!])));
    });
  }
});

describe('rendered text', () => {
  for (const id of FIXTURES) {
    it(`draws every scope of ${id} as exactly its planned runs, nothing more`, () => {
      for (const scope of fixtureScopes(fixturePackage(id))) {
        const tree = render(scope.blocks, 'fixture');
        const runs = planRuns(planBlocks(scope.blocks));
        expect(drawnRuns(tree), scope.path).toEqual(runs.map((run) => [run.start, run.text]));
        // No text outside runs: row numbers, colons and labels are CSS or attributes, never text nodes.
        expect(textOf(tree), scope.path).toBe(runs.map((run) => run.text).join(''));
      }
    });
  }

  it('marks the scope and every block for the annotation contract', () => {
    const tree = render([{ type: 'paragraph', text: 'a' }, { type: 'excerpt', title: 't', body: [{ type: 'paragraph', text: 'b' }] }], 'q5-stem');
    expect(tree.props[SCOPE_ATTRIBUTE]).toBe('q5-stem');
    expect(elements(tree).flatMap((node) => (BLOCK_ATTRIBUTE in (node.props ?? {}) ? [node.props[BLOCK_ATTRIBUTE]] : []))).toEqual(['0', '1', '1.0']);
  });

  it('puts row numbers in data-n only, with no text node', () => {
    const tree = render([
      { type: 'log', rows: [{ n: 41, text: 'x' }, { n: 42, text: 'y' }] },
      { type: 'table', columns: ['c'], rows: [['v'], ['w']], row_numbers: true, first_row: 5 },
    ]);
    const numbers = elements(tree).filter((node) => 'data-n' in (node.props ?? {}));
    expect(numbers.map((node) => node.props['data-n'])).toEqual([41, 42, 5, 6]);
    for (const node of numbers) expect(textOf(node.props.children)).toBe('');
    expect(textOf(tree)).toBe('xycvw');
  });

  it('reserves the widest row number on the scroll region of numbered tables only', () => {
    const tree = render([
      { type: 'table', columns: ['c'], rows: [['a'], ['b']], row_numbers: true, first_row: 99 },
      { type: 'table', columns: ['c'], rows: [['a']] },
    ]);
    const [numbered, plain] = elements(tree).filter(node => node.props.role === 'region');
    expect(numbered.props.class).toContain('Table__scroll--numbered');
    expect(numbered.props.style['--blocks-digits']).toBe('3');
    expect(plain.props.class).not.toContain('Table__scroll--numbered');
    expect(plain.props.style?.['--blocks-digits']).toBeUndefined();
  });
});

it('preserves alignment and line breaks in a text map', () => {
  const text = '  North\n+-------+\n|  Shed |\n+-------+';
  const tree = render([{ type: 'code', variant: 'map', text }]);
  const map = elements(tree).find(node => node.type === 'pre');
  expect(map?.props.class).toContain('Code--map');
  expect(textOf(map)).toBe(text);
});

describe('untrusted content', () => {
  const hostile = [
    '<script>globalThis.__apcySentinel = "ran"</script>',
    '<img src=x onerror="globalThis.__apcySentinel=1">',
    '<a href="javascript:globalThis.__apcySentinel=1">link</a>',
    '<svg onload="globalThis.__apcySentinel=1"></svg> &lt;b&gt; ${x} {{y}} <!-- c -->',
  ];
  const blocks: ContentBlock[] = [
    { type: 'paragraph', text: [hostile[0], { em: hostile[1] }, { code: hostile[2] }] },
    { type: 'list', style: 'unordered', items: [hostile[3]] },
    { type: 'code', variant: 'terminal', lang: 'html', text: hostile.join('\n') },
    { type: 'log', caption: hostile[0], rows: [{ n: 1, text: hostile[1] }] },
    { type: 'table', caption: hostile[2], columns: [hostile[3]], rows: [[hostile[0]]], row_numbers: true },
    { type: 'figure', src: 'figures/fx-flow.svg', alt: hostile[1], caption: hostile[2] },
    { type: 'message', headers: [{ name: hostile[0], value: hostile[1] }], body: [{ type: 'paragraph', text: hostile[2] }] },
    { type: 'excerpt', title: hostile[3], body: [{ type: 'code', text: hostile[0] }] },
  ];

  it('is drawn as child strings, exactly as written', () => {
    const tree = render(blocks);
    expect(textOf(tree)).toBe(planText(planBlocks(blocks)));
    for (const sample of hostile) expect(textOf(tree)).toContain(sample);
  });

  it('never reaches an HTML sink, an event handler or a URL other than a checked figure path', () => {
    const tree = render(blocks);
    const found: string[] = [];
    for (const node of elements(tree)) {
      expect(typeof node.type, 'only plain elements are drawn').toBe('string');
      expect(['script', 'iframe', 'object', 'embed', 'a', 'link', 'style', 'svg', 'foreignObject']).not.toContain(node.type);
      for (const [name, value] of Object.entries(node.props ?? {})) {
        if (/^(dangerouslySetInnerHTML|innerHTML|outerHTML|srcdoc|href|srcset|action|formaction)$/i.test(name) || /^on/i.test(name)) found.push(name);
        if (name === 'src') expect(value).toBe('exams/fx-full/figures/fx-flow.svg');
      }
    }
    expect(found).toEqual([]);
  });

  it('shows a figure whose path the schemas would refuse by its alternative text, with no image', () => {
    const tree = render([{ type: 'figure', src: 'javascript:alert(1)', alt: 'A drawing' }]);
    expect(elements(tree).some((node) => node.type === 'img')).toBe(false);
    expect(textOf(tree)).toBe('Figure: A drawing');
  });

  it('gives every figure image its alternative text', () => {
    for (const block of allFixtureBlocks().filter((candidate) => candidate.type === 'figure')) {
      const images = elements(render([block])).filter((node) => node.type === 'img');
      expect(images).toHaveLength(1);
      expect(images[0].props.alt).toBe(block.type === 'figure' && block.alt);
      expect(String(images[0].props.alt).trim()).not.toBe('');
    }
  });
});
