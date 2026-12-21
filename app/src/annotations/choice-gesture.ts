// ADR 0005 section 5: a pointer gesture that selects text in an answer choice never changes the answer or its strike.

/**
 * Where a choice's answer lives and who may change it: the attempt (an id, or the formula lab's attempt number), the
 * item the choice answers, and whether the store refuses changes (a superseded window, a prompt shown to read). A
 * gesture is bound to this as much as to the answer and strikes (ADR 0005 section 5).
 */
export interface ChoiceContext { attempt: string | number | null; item: string; readOnly: boolean }

/**
 * What a choice lends the gesture rule: the question it answers, that question's context, answer and strikes, and how
 * to put the answer and strikes back. `state` reads the store at the moment of the call, never the last render, and
 * returns plain data (strings, numbers, booleans, null, arrays and plain objects) that compares equal when nothing has
 * changed. `restore(before, now)` takes the question from `now` back to `before`; it is called only when the two
 * differ, and only ever in the same context.
 */
export interface ChoiceBinding<T extends ChoiceContext> {
  /** A key for the question the choice answers; `forget` drops an unfinished gesture by it. */
  question: string;
  state: () => T;
  restore: (before: T, now: T) => void;
}

/** The gesture rule for every choice in a document; see `choiceGestures`. */
export interface ChoiceGestures {
  /** Register a choice element, again on every render so `restore` uses the latest handlers. Null is ignored. */
  bind<T extends ChoiceContext>(element: Element | null, binding: ChoiceBinding<T>): void;
  /**
   * A choice's own activation, from its click handler: run `apply`, the choice's change to the answer, unless the
   * click's gesture refuses it. Returns whether `apply` ran. Every activation of a choice goes through here.
   */
  choose(event: MouseEvent, apply: () => void): boolean;
  /**
   * Drop an unfinished press and gesture on a choice of `question`: call it when the question's choices go or change.
   * The click that ends a dropped press chooses nothing.
   */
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
 * One press on a choice: the choice and its question, the question's state then, the selection then, and whether it
 * has selected text. Until its release it also notes whether the pointer moved from where it pressed, by any distance,
 * and whether the document's selection changed (#452): a drag that selects exactly what was already selected leaves
 * the same ends, and still selected text.
 */
interface Press {
  choice: Element; question: string; before: ChoiceContext; ends: Ends | null; selected: boolean;
  at: { x: number; y: number }; moved: boolean; changed: boolean; released: boolean;
}

/**
 * A gesture, one click or several counted together on one choice: the choice and its question, the state before its
 * first press, the state its own clicks left (which the store must still hold, context and all, for it to go on), and
 * whether it is closed, after which none of its clicks choose.
 */
interface Gesture { choice: Element; question: string; before: ChoiceContext; expect: ChoiceContext | undefined; closed: boolean }

const endsOf = (selection: Selection | null): Ends | null => (!selection || !selection.rangeCount ? null : {
  anchor: selection.anchorNode, anchorOffset: selection.anchorOffset, focus: selection.focusNode, focusOffset: selection.focusOffset,
});

const sameEnds = (a: Ends | null, b: Ends | null) => a === b || (!!a && !!b && a.anchor === b.anchor &&
  a.anchorOffset === b.anchorOffset && a.focus === b.focus && a.focusOffset === b.focusOffset);

/** Deep equality of plain data: what two reads of a binding's state are when nothing has changed. */
function same(a: unknown, b: unknown): boolean {
  if (Object.is(a, b)) return true;
  if (Array.isArray(a) || Array.isArray(b)) {
    return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((value, index) => same(value, b[index]));
  }
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object') return false;
  const [left, right] = [a as Record<string, unknown>, b as Record<string, unknown>];
  const keys = Object.keys(left);
  return keys.length === Object.keys(right).length && keys.every(key => Object.prototype.hasOwnProperty.call(right, key) && same(left[key], right[key]));
}

/** True when the selection holds text and reaches into `element`. */
function reaches(selection: Selection | null, element: Element): boolean {
  if (!selection || selection.isCollapsed) return false;
  for (let index = 0; index < selection.rangeCount; index += 1) if (selection.getRangeAt(index).intersectsNode(element)) return true;
  return false;
}

/** Only presses of the primary button select text and end in clicks. */
const primary = (event: PointerEvent) => event.isPrimary !== false && event.button === 0;

/**
 * The radio a label will hand a click to after the click's dispatch, in the same task: a real `<label>` whose
 * control is a native radio, clicked inside itself but not on the radio. WebKit sends that click with `detail` 0,
 * Chromium with the click's own count.
 */
function forwardOf(choice: Element, event: MouseEvent): Element | null {
  if (choice.localName !== 'label') return null;
  const control = (choice as HTMLLabelElement).control;
  const target = event.target as Node | null;
  if (!control || control.localName !== 'input' || (control as HTMLInputElement).type !== 'radio') return null;
  return target !== control && choice.contains(target) ? control : null;
}

/**
 * The gesture rule as a small state machine over document-level capture listeners, so it sees every press, release
 * and click wherever it lands, before any choice does.
 *
 * - `pointerdown` on a choice records the press: the choice, its question's state read from the store (the context,
 *   the answer and the strikes), and the selection. A press anywhere else ends any gesture and keeps nothing.
 * - `pointerup` judges the press: it selected text if the selection now holds text that reaches into the press's
 *   choice, and either differs from the press's selection, or the pointer moved (by any distance) or the selection
 *   changed while it was held. A drag that selects exactly the range already selected is a selection, not a choice
 *   (#452); a stationary click that leaves a selection as it was still chooses.
 * - `click` judges the press again, with the selection as the release left it, and ends it. Its `detail` counts the
 *   clicks of a double or triple click: the first starts a gesture, later ones on the same choice continue it. Each
 *   click first reads the state through the choice's latest binding and compares it with what the gesture expects:
 *   the state before its first press, or the state its own last click left (`choose` reads it the moment that click's
 *   change is applied). If anything else changed since, the gesture is superseded: it closes and puts nothing back.
 *   That is another attempt or item drawn in the same elements, ownership of the attempt lost or regained, or an
 *   answer or strike made by a key, a shortcut, assistive technology, a script or another control. Otherwise a press
 *   that selected text closes it, and the store is put back to the state before its first press. A closed gesture's
 *   clicks choose nothing.
 * - A click with `detail` 0 (assistive technology, a script, a key on a native control) is no pointer gesture: it
 *   always chooses, and the comparison sees its change. The one such click that is the gesture's own is the click a
 *   label hands its radio, in the same task, which is consumed once.
 * - `pointercancel`, the window's `blur` and `visibilitychange` forget an unfinished press and gesture, and `forget`
 *   drops one whose question's choices have gone or show another question. The click that ends a press `forget`
 *   dropped chooses nothing, wherever it lands, since the press began in a context that has gone.
 */
export function createChoiceGestures({ attachOnBind = true }: { attachOnBind?: boolean } = {}): ChoiceGestures {
  const bindings = new WeakMap<Element, ChoiceBinding<ChoiceContext>>();
  const refused = new WeakSet<Event>();
  /** The gesture's own activations: the clicks it let through, and the one its label handed on. */
  const own = new WeakSet<Event>();
  const attached = new WeakSet<Document>();
  let press: Press | null = null;
  let gesture: Gesture | null = null;
  /** The radio a label is about to hand the gesture's click to, until that click comes or the task ends. */
  let forward: Element | null = null;
  /** Whether `forget` dropped the press held now, until its click or the next press. */
  let dropped = false;

  const choiceOf = (target: EventTarget | null) => {
    for (let node = target as Node | null; node; node = node.parentNode) if (bindings.has(node as Element)) return node as Element;
    return null;
  };
  const judge = (current: Press, document: Document) => {
    if (current.selected) return;
    const selection = document.getSelection();
    // Selected text that reaches into the choice is the press's own if the selection changed since the press, or the
    // press moved or changed the selection on the way: a drag over exactly the range already selected (#452).
    current.selected = reaches(selection, current.choice) &&
      (!sameEnds(endsOf(selection), current.ends) || current.moved || current.changed);
  };
  const reset = () => { press = null; gesture = null; forward = null; dropped = false; };
  /** Keep a click from choosing: through `choose`, and for a native label or radio inside the choice, by cancelling it. */
  const refuse = (event: MouseEvent, choice: Element) => {
    refused.add(event);
    if (choice.contains(event.target as Node | null)) event.preventDefault();
  };
  const expectForward = (control: Element) => {
    forward = control;
    setTimeout(() => { if (forward === control) forward = null; });
  };

  function attach(document: Document) {
    const view = document.defaultView;
    const down = (event: PointerEvent) => {
      if (!primary(event)) return;
      dropped = false;
      const choice = choiceOf(event.target);
      if (!choice) {
        press = null;
        gesture = null;
        return;
      }
      const binding = bindings.get(choice)!;
      press = {
        choice, question: binding.question, before: binding.state(), ends: endsOf(document.getSelection()), selected: false,
        at: { x: event.clientX, y: event.clientY }, moved: false, changed: false, released: false,
      };
    };
    // Any movement of the held pointer, however small, and any change of the selection while it is held.
    const move = (event: PointerEvent) => {
      if (press && !press.released && event.isPrimary !== false && (event.clientX !== press.at.x || event.clientY !== press.at.y)) press.moved = true;
    };
    const selectionChange = () => { if (press && !press.released) press.changed = true; };
    const up = (event: PointerEvent) => {
      if (!press || !primary(event)) return;
      judge(press, document);
      press.released = true;
    };
    const click = (event: MouseEvent) => {
      if (forward && event.target === forward) {
        forward = null;
        own.add(event);
        return;
      }
      if (event.detail === 0) return;
      if (!press) {
        // The click of a press whose choices went or changed: it refuses any choice it reaches, now another question's.
        const choice = dropped && choiceOf(event.target);
        dropped = false;
        if (choice) refuse(event, choice);
        return;
      }
      const ended = press;
      press = null;
      judge(ended, document);
      const binding = bindings.get(ended.choice)!;
      if (event.detail === 1 || !gesture || gesture.choice !== ended.choice || gesture.question !== ended.question) {
        gesture = { choice: ended.choice, question: ended.question, before: ended.before, expect: ended.before, closed: false };
      }
      const current = gesture;
      if (!current.closed) {
        const now = binding.state();
        if (!same(now, current.expect)) current.closed = true;
        else if (ended.selected) {
          current.closed = true;
          if (!same(now, current.before)) binding.restore(current.before, now);
        }
      }
      if (current.closed) {
        refuse(event, current.choice);
        return;
      }
      own.add(event);
      const control = forwardOf(current.choice, event);
      if (control) expectForward(control);
    };
    // The window losing focus, not an element in it: a blur that bubbled or was captured from a node is focus moving.
    const blur = (event: Event) => { if (!(event.target as Node | null)?.nodeType) reset(); };
    document.addEventListener('pointerdown', down, true);
    document.addEventListener('pointermove', move, true);
    document.addEventListener('selectionchange', selectionChange);
    document.addEventListener('pointerup', up, true);
    document.addEventListener('click', click, true);
    document.addEventListener('pointercancel', reset, true);
    document.addEventListener('visibilitychange', reset);
    view?.addEventListener('blur', blur);
    attached.add(document);
    return () => {
      document.removeEventListener('pointerdown', down, true);
      document.removeEventListener('pointermove', move, true);
      document.removeEventListener('selectionchange', selectionChange);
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
      bindings.set(element, binding as unknown as ChoiceBinding<ChoiceContext>);
      if (attachOnBind && !attached.has(element.ownerDocument)) attach(element.ownerDocument);
    },
    choose(event, apply) {
      if (refused.has(event)) return false;
      apply();
      const current = gesture;
      if (own.has(event) && current && !current.closed) current.expect = bindings.get(current.choice)?.state();
      return true;
    },
    forget(question) {
      if (press?.question === question) {
        press = null;
        dropped = true;
      }
      if (gesture?.question === question) gesture = null;
    },
    pending: () => press !== null || gesture !== null,
    attach,
    reset,
  };
}

/**
 * The one rule every choice shares (ADR 0005 section 5). A choice component binds its element on each render with a
 * `state` that reads the store and names the context, makes every change to the answer from its click handlers through
 * `choiceGestures.choose`, and calls `forget` when its choices go or show another question. A native label or radio's
 * own activation is cancelled for it, and a gesture whose click never reaches the choice is put back through its binding.
 */
export const choiceGestures = createChoiceGestures();

/** A press `watchSelectingPress` keeps: the selection at the press until its release, then whether it selected. */
interface HeldPress { ends: Ends | null; at: { x: number; y: number }; moved: boolean; changed: boolean; released: boolean; selected: boolean }

/**
 * Whether a click ends a press that selected text, by the rule a choice applies (#452, ADR 0007, ADR 0005 section 5):
 * at its release the selection holds text, and it differs from the selection at the press, or the pointer moved (by
 * any distance), or the document's selection changed, while the press was held. So a drag over exactly the text
 * already selected is a selection, and a click that does not move inside a selection it leaves as it was is a click.
 * Only a press that starts inside an element matching `within` is kept, and it keeps no node past its release, so a
 * press keeps nothing of a question that has gone. A click with no press of its own (`detail` 0: assistive technology,
 * a script, a key) selected nothing, and neither does one whose selection is empty by the click.
 */
export function watchSelectingPress(document: Document, within: string): { selecting(event: MouseEvent): boolean; detach(): void } {
  let press: HeldPress | null = null;
  const down = (event: PointerEvent) => {
    const target = event.target as Element | null;
    press = primary(event) && target?.closest?.(within) ? {
      ends: endsOf(document.getSelection()), at: { x: event.clientX, y: event.clientY },
      moved: false, changed: false, released: false, selected: false,
    } : null;
  };
  const move = (event: PointerEvent) => {
    if (press && !press.released && event.isPrimary !== false && (event.clientX !== press.at.x || event.clientY !== press.at.y)) press.moved = true;
  };
  const selectionChange = () => { if (press && !press.released) press.changed = true; };
  const up = (event: PointerEvent) => {
    if (!press || press.released || !primary(event)) return;
    const selection = document.getSelection();
    press.selected = !!selection && !selection.isCollapsed && (!sameEnds(endsOf(selection), press.ends) || press.moved || press.changed);
    press.released = true;
    press.ends = null;
  };
  const cancel = () => { press = null; };
  document.addEventListener('pointerdown', down, true);
  document.addEventListener('pointermove', move, true);
  document.addEventListener('selectionchange', selectionChange);
  document.addEventListener('pointerup', up, true);
  document.addEventListener('pointercancel', cancel, true);
  return {
    selecting(event: MouseEvent) {
      const selection = document.getSelection();
      return event.detail !== 0 && !!press?.released && press.selected && !!selection && !selection.isCollapsed;
    },
    detach() {
      document.removeEventListener('pointerdown', down, true);
      document.removeEventListener('pointermove', move, true);
      document.removeEventListener('selectionchange', selectionChange);
      document.removeEventListener('pointerup', up, true);
      document.removeEventListener('pointercancel', cancel, true);
    },
  };
}
