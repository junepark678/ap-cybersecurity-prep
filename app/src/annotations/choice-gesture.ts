// ADR 0005 section 5: a pointer gesture that selects text in an answer choice never changes the answer or its strike.

/**
 * What a choice lends the gesture rule: its state as a press finds it (the answer, and whether this choice is struck),
 * and how to put such a state back. `restore` must leave a state that already equals `before` as it is.
 */
export interface ChoiceBinding<T> {
  state: () => T;
  restore: (before: T) => void;
}

/** The gesture rule for every choice in a document; see `choiceGestures`. */
export interface ChoiceGestures {
  /** Register a choice element, again on every render so `state` and `restore` see the latest answer. Null is ignored. */
  bind<T>(element: Element | null, binding: ChoiceBinding<T>): void;
  /** Whether a click that reached a choice may choose it: false when its gesture selected text in the choice. */
  chooses(event: MouseEvent): boolean;
  /** Listen on a document; returns the detach. `choiceGestures` attaches itself to each document it binds a choice in. */
  attach(document: Document): () => void;
  /** Forget an unfinished press and gesture. */
  reset(): void;
}

/** The two ends of the document selection, as a press finds them. */
interface Ends { anchor: Node | null; anchorOffset: number; focus: Node | null; focusOffset: number }

/**
 * One press: the choice it began on (or none), that choice's state then, the selection then, whether it has selected
 * text, and whether an activation of its own (`detail` 0) came while it was held, which leaves its click without effect.
 */
interface Press { choice: Element | null; before: unknown; ends: Ends | null; selected: boolean; overtaken: boolean }

/** A gesture, one click or several counted together: its first press's choice and state, and whether it has selected. */
interface Gesture { choice: Element | null; before: unknown; selected: boolean }

const endsOf = (selection: Selection | null): Ends | null => (!selection || !selection.rangeCount ? null : {
  anchor: selection.anchorNode, anchorOffset: selection.anchorOffset, focus: selection.focusNode, focusOffset: selection.focusOffset,
});

const sameEnds = (a: Ends | null, b: Ends | null) => a === b || (!!a && !!b && a.anchor === b.anchor &&
  a.anchorOffset === b.anchorOffset && a.focus === b.focus && a.focusOffset === b.focusOffset);

/** True when the selection holds text and reaches into `element`. */
function reaches(selection: Selection | null, element: Element): boolean {
  if (!selection || selection.isCollapsed) return false;
  for (let index = 0; index < selection.rangeCount; index += 1) if (selection.getRangeAt(index).intersectsNode(element)) return true;
  return false;
}

/** Only presses of the primary button select text and end in clicks. */
const primary = (event: PointerEvent) => event.isPrimary !== false && event.button === 0;

/**
 * The gesture rule as a small state machine over document-level capture listeners, so it sees every press, release
 * and click wherever it lands, before any choice does.
 *
 * - `pointerdown` records the press: the choice under it, that choice's state from its binding, and the selection.
 * - `pointerup` judges the press: it selected text if the selection now differs from the press's, holds text and
 *   reaches into the press's choice. Pixel distance plays no part.
 * - `click` judges the press again, with the selection as the release left it, and ends it. Its `detail` counts the
 *   clicks of a double or triple click: the first starts a gesture, later ones on the same choice continue it. Once a
 *   press of a gesture has selected text, the gesture's earlier clicks are undone (the binding puts back the state from
 *   before its first press, once) and none of its clicks choose. The click may land on the choice or, when the
 *   release was elsewhere, on a common ancestor; the rule is the same.
 * - A click with `detail` 0 (assistive technology, a script, a key on a native control) is no pointer gesture: it
 *   always chooses and reads nothing. A press still held then is overtaken: its state from before is out of date, so
 *   the click that ends it neither chooses nor puts anything back.
 * - `pointercancel`, the window's `blur` and `visibilitychange` forget an unfinished press and gesture.
 */
export function createChoiceGestures({ attachOnBind = true }: { attachOnBind?: boolean } = {}): ChoiceGestures {
  const bindings = new WeakMap<Element, ChoiceBinding<unknown>>();
  const refused = new WeakSet<Event>();
  const attached = new WeakSet<Document>();
  let press: Press | null = null;
  let gesture: Gesture | null = null;

  const choiceOf = (target: EventTarget | null) => {
    for (let node = target as Node | null; node; node = node.parentNode) if (bindings.has(node as Element)) return node as Element;
    return null;
  };
  const judge = (current: Press, document: Document) => {
    if (!current.choice || current.selected) return;
    const selection = document.getSelection();
    current.selected = reaches(selection, current.choice) && !sameEnds(endsOf(selection), current.ends);
  };
  const reset = () => { press = null; gesture = null; };
  /** Keep a click from choosing: through `chooses`, and for a native label or radio inside the choice, by cancelling it. */
  const refuse = (event: MouseEvent, choice: Element | null) => {
    refused.add(event);
    if (choice?.contains(event.target as Node | null)) event.preventDefault();
  };

  function attach(document: Document) {
    const view = document.defaultView;
    const down = (event: PointerEvent) => {
      if (!primary(event)) return;
      const choice = choiceOf(event.target);
      press = { choice, before: choice ? bindings.get(choice)!.state() : undefined, ends: endsOf(document.getSelection()), selected: false, overtaken: false };
    };
    const up = (event: PointerEvent) => { if (press && primary(event)) judge(press, document); };
    const click = (event: MouseEvent) => {
      if (event.detail === 0) {
        if (press) press.overtaken = true;
        return;
      }
      if (!press) return;
      const ended = press;
      press = null;
      if (ended.overtaken) {
        refuse(event, ended.choice);
        return;
      }
      judge(ended, document);
      if (event.detail === 1 || !gesture || gesture.choice !== ended.choice) gesture = { choice: ended.choice, before: ended.before, selected: false };
      const current = gesture;
      if (!current.choice) return;
      if (ended.selected && !current.selected) {
        current.selected = true;
        bindings.get(current.choice)?.restore(current.before);
      }
      if (current.selected) refuse(event, current.choice);
    };
    // The window losing focus, not an element in it: a blur that bubbled or was captured from a node is focus moving.
    const blur = (event: Event) => { if (!(event.target as Node | null)?.nodeType) reset(); };
    document.addEventListener('pointerdown', down, true);
    document.addEventListener('pointerup', up, true);
    document.addEventListener('click', click, true);
    document.addEventListener('pointercancel', reset, true);
    document.addEventListener('visibilitychange', reset);
    view?.addEventListener('blur', blur);
    attached.add(document);
    return () => {
      document.removeEventListener('pointerdown', down, true);
      document.removeEventListener('pointerup', up, true);
      document.removeEventListener('click', click, true);
      document.removeEventListener('pointercancel', reset, true);
      document.removeEventListener('visibilitychange', reset);
      view?.removeEventListener('blur', blur);
      attached.delete(document);
      reset();
    };
  }

  return {
    bind(element, binding) {
      if (!element) return;
      bindings.set(element, binding as ChoiceBinding<unknown>);
      if (attachOnBind && !attached.has(element.ownerDocument)) attach(element.ownerDocument);
    },
    chooses: event => !refused.has(event),
    attach,
    reset,
  };
}

/**
 * The one rule every choice shares (ADR 0005 section 5). A choice component binds its element on each render and,
 * in its click handler, chooses only when `choiceGestures.chooses(event)`. Nothing else is needed per screen: a native
 * label or radio's own activation is cancelled for it, and a gesture whose click never reaches the choice is put back
 * through its binding.
 */
export const choiceGestures = createChoiceGestures();
