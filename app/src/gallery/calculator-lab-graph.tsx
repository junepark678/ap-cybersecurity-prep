import { useLayoutEffect, useState } from 'preact/hooks';
import { GraphPanel, restorePlotState } from '../calculator/plot';
import type { CalculatorStore } from '../calculator/ui';

export function CalculatorLabGraph({ store }: { store: CalculatorStore }) {
  const [, setVersion] = useState(0);
  useLayoutEffect(() => store.subscribe(() => setVersion(version => version + 1)), [store]);
  const { viewport, tables, expressions, angle } = store.state;
  return <GraphPanel state={restorePlotState(viewport, tables).state} functions={expressions} angle={angle}
    onStateChange={state => store.setPlotState({ ...state.viewport }, state.tables)} />;
}
