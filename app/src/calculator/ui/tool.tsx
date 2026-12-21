import type { ComponentChildren, Ref } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { IconButton } from '../../components';
import { calculatorText } from '../../text/calculator';
import { policyModes, type CalculatorMode, type CalculatorPolicy, type CalculatorState } from './state';
import { CalculatorStore } from './store';
import { CalculatorWorkspace } from './Workspace';

/**
 * Where a host keeps each attempt's calculator state between windows: the attempt's `tools.calculator` value in the
 * ADR 0004 shape. Reading returns whatever was stored (or undefined); the store validates it.
 */
export interface CalculatorPersistence {
  read(attempt: string): unknown;
  write(attempt: string, state: CalculatorState): void;
}

/**
 * One store per attempt, created on first use from what the host persisted. A store never serves another attempt, so
 * nothing typed in one attempt can appear in another. A change of the allowed modes for the same attempt starts a new
 * store from the current state (the expressions are kept; a mode no longer allowed falls back).
 */
export class CalculatorStores {
  private readonly stores = new Map<string, CalculatorStore>();

  constructor(private readonly persistence?: CalculatorPersistence) {}

  get(attempt: string, modes: readonly CalculatorMode[]): CalculatorStore {
    const existing = this.stores.get(attempt);
    if (existing && existing.modes.join() === modes.join()) return existing;
    const store = new CalculatorStore({
      stored: existing ? existing.state : this.persistence?.read(attempt),
      modes,
      onChange: state => this.persistence?.write(attempt, state)
    });
    this.stores.set(attempt, store);
    return store;
  }
}

export interface CalculatorTool {
  /** The active module's policy allows a calculator here, and nothing blocks it: the frame draws the Calculator tool. */
  readonly available: boolean;
  readonly open: boolean;
  readonly toggle: () => void;
  readonly close: () => void;
  readonly buttonRef: Ref<HTMLButtonElement>;
  /** The panel to mount in the frame while open; null otherwise. */
  readonly panel: ComponentChildren;
}

export interface CalculatorToolOptions {
  /** The active module's calculator policy (ADR 0003 section 5). `off` hides the tool. */
  readonly policy: CalculatorPolicy;
  /** The open attempt's id; null when no attempt is open. */
  readonly attempt: string | null;
  /** Access is lost for now (time up, a read-only window, an open modal): the panel closes and its work stops. */
  readonly blocked?: boolean;
  readonly stores: CalculatorStores;
  /** Replaces the workspace's own graph in graphing mode (a gallery lab's stand-in); by default the store's graph is drawn. */
  readonly graphPanel?: ComponentChildren;
}

/**
 * The calculator tool of the exam frame: whether it is offered, whether its panel is open, and the panel itself.
 * When the policy turns off or access is blocked, the panel unmounts at once, which cancels any evaluation still
 * running (ADR 0004 section 5), and it stays closed until the student opens it again. Closing returns focus to the
 * Calculator button.
 */
export function useCalculatorTool({ policy, attempt, blocked = false, stores, graphPanel }: CalculatorToolOptions): CalculatorTool {
  const modes = useMemo(() => policyModes(policy), [policy]);
  const available = modes.length > 0 && attempt !== null && !blocked;
  const [open, setOpen] = useState(false);
  const buttonRef = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => { if (!available) setOpen(false); }, [available]);
  const store = available ? stores.get(attempt!, modes) : null;
  const close = () => {
    setOpen(false);
    buttonRef.current?.focus();
  };
  const shown = available && open && store !== null;
  return {
    available, open: shown, close, buttonRef,
    toggle: () => { if (available) setOpen(value => !value); },
    panel: shown ? <CalculatorPanel key={attempt} store={store} onClose={close} graphPanel={graphPanel} /> : null
  };
}

/**
 * The frame's calculator panel: a non-modal dialog with a title bar and Close over the workspace. Opening puts focus
 * in the expression the keypad types into; Escape anywhere in the panel closes it.
 */
export function CalculatorPanel({ store, onClose, graphPanel }: { store: CalculatorStore; onClose: () => void; graphPanel?: ComponentChildren }) {
  const titleId = 'calculator-panel-title';
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    panel.current?.querySelector<HTMLInputElement>('.CalcRow--target .CalcRow__input, .CalcRow__input')?.focus();
  }, []);
  return <div class="CalcPanel" ref={panel} role="dialog" aria-modal="false" aria-labelledby={titleId}
    onKeyDown={event => {
      if (event.key !== 'Escape' || event.defaultPrevented) return;
      event.preventDefault();
      event.stopPropagation();
      onClose();
    }}>
    <div class="CalcPanel__bar">
      <h2 class="CalcPanel__title" id={titleId}>{calculatorText.calculator}</h2>
      <IconButton icon="close" label={calculatorText.closeCalculator} onClick={onClose} />
    </div>
    <div class="CalcPanel__body">
      <CalculatorWorkspace store={store} id="calculator-panel" graphPanel={graphPanel} />
    </div>
  </div>;
}
