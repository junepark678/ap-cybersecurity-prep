import { createContext } from 'preact';
import { commitResponseInput } from './hooks/response-editor';
import { useContext, useLayoutEffect, useReducer, useRef } from 'preact/hooks';
import type { AnnotationStore } from '../annotations';
import type { Command, Engine, EngineState, Phase, Result } from '../engine';

/**
 * The working screen an unscheduled break covers (DEC-27): its question or review page, so the shell keeps that screen
 * mounted under the break, with its scroll positions, and returns to it unchanged. Any other state is
 * returned as it is.
 */
export function beneathBreak(state: Readonly<EngineState>): Readonly<EngineState> {
  const { phase, attempt } = state;
  if (phase.kind !== 'unscheduledBreak' || !attempt) return state;
  const under: Phase = phase.returnTo === 'review' ? { kind: 'review', section: phase.section } :
    { kind: 'question', section: phase.section, index: attempt.sections[phase.section].index };
  return { ...state, phase: under };
}

/** The sitting's engine, provided by the shell to every screen under it (ADR 0001 section 2). */
export const EngineContext = createContext<Engine | null>(null);

export function useEngine(): Engine {
  const engine = useContext(EngineContext);
  if (!engine) throw new Error('useEngine needs an EngineContext provider');
  return engine;
}

/** Equal when both are the same value, or plain objects with the same keys and equal values one level down. */
export function shallowEqual(a: unknown, b: unknown): boolean {
  if (Object.is(a, b)) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object') return false;
  const left = a as Record<string, unknown>, right = b as Record<string, unknown>;
  const keys = Object.keys(left);
  if (keys.length !== Object.keys(right).length) return false;
  return keys.every(key => Object.prototype.hasOwnProperty.call(right, key) &&
    (Object.is(left[key], right[key]) || (isPlain(left[key]) && isPlain(right[key]) && shallowEqual(left[key], right[key]))));
}
const isPlain = (value: unknown) => !!value && typeof value === 'object' && !Array.isArray(value);

/**
 * The one way a screen reads the sitting: a selector over the engine state. The component renders again only when
 * the selected value changes (by `equal`), so the 250 ms ticker redraws the timer and nothing that did not change.
 */
export function useEngineState<T>(selector: (state: Readonly<EngineState>) => T, equal: (a: T, b: T) => boolean = shallowEqual): T {
  const engine = useEngine();
  const [, redraw] = useReducer((count: number) => count + 1, 0);
  const latest = useRef({ selector, equal, value: selector(engine.getState()) });
  latest.current.selector = selector;
  latest.current.equal = equal;
  latest.current.value = selector(engine.getState());
  useLayoutEffect(() => {
    const reconcile = () => {
      const { selector: select, equal: same, value } = latest.current;
      if (!same(value, select(engine.getState()))) redraw(0);
    };
    const unsubscribe = engine.subscribe(reconcile);
    reconcile();
    return unsubscribe;
  }, [engine]);
  return latest.current.value;
}

/**
 * What reading views draw for annotations (#85): the attempt's records with an open sheet's draft applied, and the
 * record the sheet is editing (DEC-48). The annotate tool provides it; without a provider a view draws the engine's
 * records as they are.
 */
export interface AnnotationView { store: AnnotationStore; editing?: number }
export const AnnotationViewContext = createContext<AnnotationView | null>(null);

export function useAnnotationView(store: AnnotationStore): AnnotationView {
  return useContext(AnnotationViewContext) ?? { store };
}

/** Sends a command to the sitting's engine. Refusals come back as results and as `commandRejected` events. */
export function useDispatch(): (command: Command) => Result {
  const engine = useEngine();
  return command => {
    commitResponseInput();
    return engine.dispatch(command);
  };
}
