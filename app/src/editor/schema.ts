import { Schema, type DOMOutputSpec, type Node as PMNode } from 'prosemirror-model';
import type { Mark } from '../contracts/session';

/**
 * The response schema (ADR 0001 section 7): paragraphs with an indent level, holding text with the five marks
 * bold, italic, underline, superscript and subscript. Nothing else can exist in a response, so whatever is pasted
 * or dropped is parsed down to this and everything else is discarded.
 */

/** Caps from ADR 0001 section 5 and DEC-56: characters per part, counting one per paragraph break. */
export const MAX_LENGTH = 20_000;
/** Indent levels a paragraph can take (own design: the toolbar has no outdent, so the depth is kept small). */
export const MAX_INDENT = 8;
/** Contract order. ProseMirror ranks marks in schema order, so a run's marks always come out in this order. */
export const MARKS: readonly Mark[] = ['bold', 'italic', 'underline', 'superscript', 'subscript'];

const clampIndent = (value: unknown): number => {
  const level = typeof value === 'string' ? Number.parseInt(value, 10) : value;
  if (typeof level !== 'number') return 0;
  return Number.isInteger(level) ? Math.min(MAX_INDENT, Math.max(0, level)) : 0;
};

// The page policy refuses `style` attributes, so the indent is a data attribute that the style sheet draws.
const paragraphDom = (node: PMNode): DOMOutputSpec =>
  node.attrs.indent ? ['p', { 'data-indent': String(node.attrs.indent) }, 0] : ['p', 0];

export const schema = new Schema({
  nodes: {
    doc: { content: 'paragraph+' },
    paragraph: {
      content: 'text*',
      attrs: { indent: { default: 0, validate: 'number' } },
      parseDOM: [
        { tag: 'p', getAttrs: dom => ({ indent: clampIndent((dom as HTMLElement).getAttribute('data-indent')) }) },
        // Every other block of foreign content becomes a plain paragraph.
        ...['div', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'pre', 'dt', 'dd', 'td', 'th', 'figcaption', 'address']
          .map(tag => ({ tag, getAttrs: () => ({ indent: 0 }) }))
      ],
      toDOM: paragraphDom
    },
    text: {}
  },
  marks: {
    bold: {
      // Inline styles that mean a mark are turned into these elements before parsing (clipboard.ts).
      parseDOM: [{ tag: 'strong' }, { tag: 'b' }],
      toDOM: () => ['strong', 0]
    },
    italic: {
      parseDOM: [{ tag: 'em' }, { tag: 'i' }],
      toDOM: () => ['em', 0]
    },
    underline: {
      parseDOM: [{ tag: 'u' }],
      toDOM: () => ['u', 0]
    },
    superscript: {
      group: 'script', excludes: 'script',
      parseDOM: [{ tag: 'sup' }],
      toDOM: () => ['sup', 0]
    },
    subscript: {
      group: 'script', excludes: 'script',
      parseDOM: [{ tag: 'sub' }],
      toDOM: () => ['sub', 0]
    }
  }
});

export { clampIndent };
