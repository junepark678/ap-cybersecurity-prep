// ADR 0005 section 5: a pointer gesture that selects text in an answer choice never changes the answer or its strike.

/**
 * What a choice lends the gesture rule: the question it belongs to, its state as a press finds it (the answer, and
 * whether this choice is struck), and how to put such a state back. `restore` must leave a state that already equals
 * `before` as it is.
 */
export interface ChoiceBinding<T> {
  /** A key for the question the choice answers; `forget` drops an unfinished gesture by it. */
  question: string;
  state: () => T;
  restore: (before: T) => void;
}

/** The gesture rule for every choice in a document; see `choiceGestures`. */
export interface ChoiceGestures {
  /** Register a choice element, again on every render so `state` and `restore` see the latest answer. Null is ignored. */
  bind<T>(element: Element | null, binding: ChoiceBinding<T>): void;
  /** Whether a click that reached a choice may choose it: false when its gesture selected text in the choice. */
  chooses(event: MouseEvent): boolean;
  /**
   * Note an answer or strike change that no pointer gesture's own click made: a key on a choice, or a control beside
   * it. A gesture begun before it puts nothing back. Activations with `detail` 0 are noted by the rule itself.
   */
  noteChange(): void;
  /** Drop an unfinished press and gesture on a choice of `question`: call it when the question goes away or changes. */
  forget(question: string): void;
  /** Whether a press or gesture is held, which keeps its choice's element alive. */
  pending(): boolean;
  /** Listen on a document; returns the detach. `choiceGestures` attaches itself to each document it binds a choice in. */
  attach(document: Document): () => void;
  /** Forget an unfinished press and gesture. */
  reset(): void;
}

/** The two ends of the document selection, as a press finds them. */
interface Ends { anchor: Node | null; anchorOffset: number; focus: Node | null; focusOffset: number }

/**
 * One press: the choice it began on (or none) and that choice's question, the choice's state then, the selection
 * then, the answer epoch then, and whether it has selected text.
 */
interface Press { choice: Element | null; question: string | null; before: unknown; ends: Ends | null; epoch: number; selected: boolean }

/**
 * A gesture, one click or several counted together: its first press's choice, question, state and epoch; whether one
 * of its clicks went through to choose; and whether it is closed, after which none of its clicks choose.
 */
interface Gesture { choice: Element | null; question: string | null; before: unknown; epoch: number; chose: boolean; closed: boolean }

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
 * - `pointerdown` records the press: the choice under it, that choice's state from its binding, the selection and
 *   the answer epoch.
 * - `pointerup` judges the press: it selected text if the selection now differs from the press's, holds text and
 *   reaches into the press's choice. Pixel distance plays no part.
 * - `click` judges the press again, with the selection as the release left it, and ends it. Its `detail` counts the
 *   clicks of a double or triple click: the first starts a gesture, later ones on the same choice continue it. A
 *   gesture closes, and none of its clicks choose from then on, when one of its presses selects text or was held
 *   while the answer epoch moved. When a press selects text after an earlier click of the gesture went through, and
 *   the epoch has not moved since the gesture's first press, the binding puts back the state from before that press.
 *   A gesture whose first press selects has chosen nothing, so nothing is put back. The click may land on the choice
 *   or, when the release was elsewhere, on a common ancestor; the rule is the same.
 * - The answer epoch moves on every change that is not a gesture's own click: `noteChange` (keys, strike controls)
 *   and every click with `detail` 0 (assistive technology, a script, a key on a native control), which always
 *   chooses. The one exception is the click a label hands to its own control when a gesture's click goes through
 *   (WebKit sends it with `detail` 0): it comes in the same task, inside that choice, and is the same activation.
 *   A gesture that began before a move has an out-of-date state to put back, so it puts back nothing.
 * - `pointercancel`, the window's `blur` and `visibilitychange` forget an unfinished press and gesture, and `forget`
 *   drops one whose question has gone.
 */
export function createChoiceGestures({ attachOnBind = true }: { attachOnBind?: boolean } = {}): ChoiceGestures {
  const bindings = new WeakMap<Element, ChoiceBinding<unknown>>();
  const refused = new WeakSet<Event>();
  const attached = new WeakSet<Document>();
  let press: Press | null = null;
  let gesture: Gesture | null = null;
  let epoch = 0;
  /** The choice whose gesture click just went through, until the task ends: its label may hand that click on. */
  let forwarding: Element | null = null;

  const choiceOf = (target: EventTarget | null) => {
    for (let node = target as Node | null; node; node = node.parentNode) if (bindings.has(node as Element)) return node as Element;
    return null;
  };
  const judge = (current: Press, document: Document) => {
    if (!current.choice || current.selected) return;
    const selection = document.getSelection();
    current.selected = reaches(selection, current.choice) && !sameEnds(endsOf(selection), current.ends);
  };
  const reset = () => { press = null; gesture = null; forwarding = null; };
  /** Keep a click from choosing: through `chooses`, and for a native label or radio inside the choice, by cancelling it. */
  const refuse = (event: MouseEvent, choice: Element) => {
    refused.add(event);
    if (choice.contains(event.target as Node | null)) event.preventDefault();
  };
  /** Open the window in which the choice's label may hand the click that just went through to its control. */
  const forward = (choice: Element) => {
    forwarding = choice;
    setTimeout(() => { if (forwarding === choice) forwarding = null; });
  };

  function attach(document: Document) {
    const view = document.defaultView;
    const down = (event: PointerEvent) => {
      if (!primary(event)) return;
      const choice = choiceOf(event.target);
      const binding = choice ? bindings.get(choice)! : null;
      press = {
        choice, question: binding?.question ?? null, before: binding?.state(), ends: endsOf(document.getSelection()), epoch, selected: false,
      };
    };
    const up = (event: PointerEvent) => { if (press && primary(event)) judge(press, document); };
    const click = (event: MouseEvent) => {
      if (event.detail === 0) {
        if (forwarding?.contains(event.target as Node | null)) forwarding = null;
        else epoch += 1;
        return;
      }
      if (!press) return;
      const ended = press;
      press = null;
      judge(ended, document);
      if (event.detail === 1 || !gesture || gesture.choice !== ended.choice) {
        gesture = { choice: ended.choice, question: ended.question, before: ended.before, epoch: ended.epoch, chose: false, closed: false };
      }
      const current = gesture;
      if (!current.choice) return;
      if (!current.closed && (ended.selected || ended.epoch !== epoch)) {
        current.closed = true;
        if (ended.selected && current.chose && current.epoch === epoch) bindings.get(current.choice)?.restore(current.before);
        current.before = undefined;
      }
      if (current.closed) {
        refuse(event, current.choice);
        return;
      }
      current.chose = true;
      forward(current.choice);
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
    noteChange: () => { epoch += 1; },
    forget(question) {
      if (press?.question === question) press = null;
      if (gesture?.question === question) gesture = null;
    },
    pending: () => press !== null || gesture !== null,
    attach,
    reset,
  };
}

/**
 * The one rule every choice shares (ADR 0005 section 5). A choice component binds its element on each render and,
 * in its click handler, chooses only when `choiceGestures.chooses(event)`. It calls `noteChange` before any other
 * change it makes to the answer or a strike, and `forget` when its question goes away or changes. A native label or
 * radio's own activation is cancelled for it, and a gesture whose click never reaches the choice is put back through
 * its binding.
 */
export const choiceGestures = createChoiceGestures();
