// A DOM selection to a serializable anchor and back (#84). An anchor names one scope of rendered content (a stem, an
// option, a stimulus, a source or a prompt) and a range of that scope's text by offsets, as the DOM contract of #77
// defines them. Offsets depend only on the content, so an anchor holds through any re-render, re-wrap, zoom, pane
// resize or navigation. This module reads the DOM and never changes it; it has no Preact (ADR 0001 sections 2 and 12).
import { MARK_ATTRIBUTE, rangeFor, rangeOffsets, scopeOf, scopeText, SCOPE_ATTRIBUTE } from '../render/dom-contract';

/** Plain data: a scope id and the half-open range [start, end) of its text, in UTF-16 code units. */
export interface TextAnchor { scope: string; start: number; end: number }

export interface AnchorOptions {
  /** Which scopes may hold an anchor. Default: every scope. The exam screens pass `isAnnotatableScope` (scopes.ts). */
  accept?: (scope: string) => boolean;
}

const ELEMENT_NODE = 1;
/** Marks an element whose text is never annotated, wherever it sits. */
export const NO_ANNOTATE_ATTRIBUTE = 'data-apcy-no-annotate';

/**
 * Whether a node sits in something the student types into: a text field (the annotation note), an editing host such as
 * the response editor, or an element marked with `data-apcy-no-annotate`.
 */
export function insideEditable(node: Node | null): boolean {
  for (let at: Node | null = node; at; at = at.parentNode) {
    if (at.nodeType !== ELEMENT_NODE) continue;
    const element = at as Element;
    const tag = element.tagName.toLowerCase();
    if (tag === 'textarea' || tag === 'input' || tag === 'select') return true;
    if (element.hasAttribute(NO_ANNOTATE_ATTRIBUTE)) return true;
    const editable = element.getAttribute('contenteditable');
    if (editable !== null) return editable.toLowerCase() !== 'false'; // the nearest setting decides
  }
  return false;
}

const accepted = (scope: Element | null, options: AnchorOptions): Element | null => {
  if (!scope) return null;
  const id = scope.getAttribute(SCOPE_ATTRIBUTE);
  return id && (options.accept ?? (() => true))(id) ? scope : null;
};

/**
 * The anchor of a DOM range, or null when it holds no annotatable text. The rule for a range that is not inside one
 * scope (DEC-47 asks for text within one stem, choice, stimulus, source or prompt):
 *
 * 1. A range with either end in a text field, an editing host or a `data-apcy-no-annotate` element gives no anchor.
 * 2. The range is clipped to the accepted scope that holds its start (in document order). If the start lies in no
 *    accepted scope, or the clipped text is empty or only white space, it is clipped instead to the accepted scope
 *    that holds its end. Otherwise there is no anchor.
 * 3. So a selection from the stem into an option keeps only its stem part; one that begins after the last character
 *    of the stem (or outside every scope) and ends in an option keeps only its option part. Text of any other scope
 *    it crossed is dropped. Row numbers, header colons and other text drawn by CSS are never part of an anchor.
 */
export function anchorFromRange(range: AbstractRange, options: AnchorOptions = {}): TextAnchor | null {
  if (range.collapsed) return null;
  if (insideEditable(range.startContainer) || insideEditable(range.endContainer)) return null;
  const first = accepted(scopeOf(range.startContainer), options);
  const last = accepted(scopeOf(range.endContainer), options);
  for (const scope of first === last ? [first] : [first, last]) {
    if (!scope) continue;
    const offsets = rangeOffsets(scope, range);
    if (offsets && /\S/.test(scopeText(scope).slice(offsets.start, offsets.end)))
      return { scope: scope.getAttribute(SCOPE_ATTRIBUTE)!, start: offsets.start, end: offsets.end };
  }
  return null;
}

/** True when the focused element is a text field or an editing host: the visible selection is then the field's. */
function typingInField(document: Document | null): boolean {
  const active = document?.activeElement ?? null;
  return !!active && active !== document?.body && insideEditable(active);
}

/**
 * The anchor of a selection's first range, or null. A selection made while a text field or editor has focus (the
 * note box, a response) gives no anchor, whatever the document's range says.
 */
export function anchorFromSelection(selection: Selection | null, options: AnchorOptions = {}): TextAnchor | null {
  if (!selection || selection.rangeCount === 0 || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0);
  if (typingInField(range.startContainer.ownerDocument)) return null;
  return anchorFromRange(range, options);
}

/** The element of a scope under `root`, compared by attribute value so an id needs no CSS escaping. */
export function findScope(root: ParentNode, scope: string): Element | null {
  for (const element of Array.from(root.querySelectorAll(`[${SCOPE_ATTRIBUTE}]`)))
    if (element.getAttribute(SCOPE_ATTRIBUTE) === scope) return element;
  return null;
}

/** A live DOM range over an anchor in the content under `root` (to scroll to it or to select it), or null. */
export function rangeForAnchor(anchor: TextAnchor, root: ParentNode): Range | null {
  const scope = findScope(root, anchor.scope);
  return scope ? rangeFor(scope, anchor.start, anchor.end) : null;
}

/** The text an anchor covers in the content under `root`, or null when its scope is not drawn or is too short. */
export function anchorText(anchor: TextAnchor, root: ParentNode): string | null {
  const scope = findScope(root, anchor.scope);
  if (!scope) return null;
  const text = scopeText(scope);
  return anchor.end <= text.length ? text.slice(anchor.start, anchor.end) : null;
}

/** The text painted for one mark id in a scope: its pieces joined in document order. */
export function paintedText(scope: Element, id: string): string {
  return Array.from(scope.querySelectorAll(`[${MARK_ATTRIBUTE}]`))
    .filter((element) => element.getAttribute(MARK_ATTRIBUTE) === id && scopeOf(element) === scope)
    .map((element) => element.textContent ?? '').join('');
}
