// ProseMirror's schema parser reads DOM nodes into the schema; it is not the browser's string-to-markup parser.
import { DOMParser as SchemaParser, DOMSerializer, Fragment, Slice, type Node as PMNode, type ParseOptions, type ResolvedPos } from 'prosemirror-model';
import { cleanText } from './convert';
import { schema } from './schema';

/**
 * Paste and drop reduce foreign content to the response schema (ADR 0001 section 7, DEC-63): only paragraphs, the
 * five marks and indent levels of our own copies survive. Two details the schema alone cannot express:
 *
 * - A line break inside a block (`<br>`) would otherwise be dropped and join two lines. It is turned into a
 *   separator character before parsing and into a paragraph break afterwards (`splitLines`).
 * - Plain text keeps every line, blank ones included, as its own paragraph.
 */
const SEPARATOR = '\u2028';

// WebKitGTK collapses spaces when preparing the HTML for asynchronous clipboard reads. Give the detached
// clipboard paragraphs the same whitespace handling as the editor. Paste still strips all style attributes.
const serializer = DOMSerializer.fromSchema(schema);
export const clipboardSerializer = new DOMSerializer({
  ...serializer.nodes,
  paragraph: node => ['p', { 'data-indent': node.attrs.indent || null, style: 'white-space: pre-wrap' }, 0]
}, serializer.marks);

/**
 * ProseMirror reads data-pm-slice before calling the schema parser. Foreign open depths, wrappers and JSON
 * context can bypass sibling normalization or throw there. Encode the first hyphen: HTML decodes it in
 * literal text and values, but not in attribute names. No clipboard data can supply a structural context.
 */
export function ignoreSliceMetadata(html: string): string {
  return html.replace(/data-pm-slice/gi, name => name.replace('-', '&#45;'));
}

const INLINE = /^(?:A|ABBR|B|BDI|BDO|BIG|CITE|CODE|DATA|DFN|EM|FONT|I|KBD|MARK|Q|S|SAMP|SMALL|SPAN|STRIKE|STRONG|SUB|SUP|TIME|TT|U|VAR)$/;

/** A break that ends its block (ProseMirror's own copies end blocks this way) stands for nothing. */
function endsBlock(br: Element): boolean {
  for (let node: globalThis.Node | null = br; node; node = node.parentNode) {
    if (node.nextSibling) return false;
    if (!node.parentNode || !INLINE.test(node.parentNode.nodeName)) return true;
  }
  return true;
}

/** `style` attribute text to lower-case property and value pairs. */
function declarations(style: string): Map<string, string> {
  const found = new Map<string, string>();
  for (const part of style.split(';')) {
    const colon = part.indexOf(':');
    if (colon > 0) found.set(part.slice(0, colon).trim().toLowerCase(), part.slice(colon + 1).trim().toLowerCase());
  }
  return found;
}

/**
 * Inline styles that mean one of our marks become the matching element; every `style` attribute is then dropped. The
 * attribute text is read directly: under the page policy (no inline styles) the browser leaves `element.style` empty
 * even in the detached document ProseMirror parses into, so its style rules would never match.
 */
function stylesToElements(root: Element): void {
  for (const element of Array.from(root.querySelectorAll('[style]'))) {
    const style = declarations(element.getAttribute('style') ?? '');
    element.removeAttribute('style');
    const weight = style.get('font-weight') ?? '';
    const tags: string[] = [];
    if (/^(bold|bolder|[6-9]00)$/.test(weight)) tags.push('strong');
    else if (/^(normal|lighter|[1-5]00)$/.test(weight) && /^(B|STRONG)$/.test(element.nodeName)) {
      // Some editors wrap a whole document in <b style="font-weight: normal">: that is not bold.
      const span = element.ownerDocument.createElement('span');
      span.append(...Array.from(element.childNodes));
      element.replaceWith(span);
      continue;
    }
    if (/^(italic|oblique)/.test(style.get('font-style') ?? '')) tags.push('em');
    if (/\bunderline\b/.test(`${style.get('text-decoration') ?? ''} ${style.get('text-decoration-line') ?? ''}`)) tags.push('u');
    const align = style.get('vertical-align') ?? '';
    if (align === 'super') tags.push('sup');
    else if (align === 'sub') tags.push('sub');
    if (!tags.length) continue;
    let inner: Element = element;
    const children = Array.from(element.childNodes);
    for (const tag of tags) inner = inner.appendChild(element.ownerDocument.createElement(tag));
    inner.append(...children);
  }
}

class ResponseParser extends SchemaParser {
  parseSlice(dom: globalThis.Node, options?: ParseOptions): Slice {
    if ('querySelectorAll' in dom) {
      // Preserve repeated spaces and tabs in our copies without trusting their structural metadata.
      if ((dom as Element).firstElementChild?.hasAttribute('data&#45;pm-slice')) {
        options = { ...options, preserveWhitespace: true };
      }
      stylesToElements(dom as Element);
      for (const br of Array.from((dom as Element).querySelectorAll('br'))) {
        if (!endsBlock(br)) br.replaceWith(br.ownerDocument.createTextNode(SEPARATOR));
      }
    }
    return super.parseSlice(dom, options);
  }
}

export const clipboardParser = new ResponseParser(schema, SchemaParser.fromSchema(schema).rules);

/** Paragraph-level copy of `paragraph`, split wherever a separator occurs, keeping marks and indent. */
function splitParagraph(paragraph: PMNode): PMNode[] {
  const lines: PMNode[][] = [[]];
  paragraph.forEach(child => {
    const parts = (child.text ?? '').split(SEPARATOR);
    parts.forEach((part, index) => {
      if (index) lines.push([]);
      const text = cleanText(part);
      if (text) lines[lines.length - 1].push(schema.text(text, child.marks));
    });
  });
  return lines.map(content => schema.node('paragraph', { indent: paragraph.attrs.indent }, content));
}

/** Every pasted slice as paragraphs, with separators turned into paragraph breaks and stray controls removed. */
export function splitLines(slice: Slice): Slice {
  const first = slice.content.firstChild;
  if (!first) return slice;
  if (first.isInline) {
    const paragraph = schema.node('paragraph', { indent: 0 }, slice.content);
    return new Slice(Fragment.from(splitParagraph(paragraph)), 1, 1);
  }
  const paragraphs: PMNode[] = [];
  slice.content.forEach(node => { paragraphs.push(...(node.type === schema.nodes.paragraph ? splitParagraph(node) : [])); });
  if (!paragraphs.length) return Slice.empty;
  return new Slice(Fragment.from(paragraphs), Math.min(slice.openStart, 1), Math.min(slice.openEnd, 1));
}

/** Plain text: one paragraph per line, in the marks at the caret (as ProseMirror's default does). */
export function parsePlainText(text: string, $context: ResolvedPos): Slice {
  const marks = $context.marks();
  const paragraphs = text.split(/\r\n?|\n/).map(line => {
    const clean = cleanText(line);
    return schema.node('paragraph', { indent: 0 }, clean ? [schema.text(clean, marks)] : []);
  });
  return new Slice(Fragment.from(paragraphs), 1, 1);
}
