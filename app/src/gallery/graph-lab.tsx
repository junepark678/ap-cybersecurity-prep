import { render } from 'preact';
import { useState } from 'preact/hooks';
import '../styles/index.css';
import './graph-lab.css';
import { GraphPanel, restorePlotState, defaultPlotState, type PlotFunction, type PlotState, type TableSpec, type Viewport } from '../calculator/plot';
import { graphLabText } from '../text/graph-lab';
import { graphLab } from './graph-lab-data';

/**
 * The graph lab (development builds only, dist/gallery-graph.html): the graph panel mounted the way the calculator
 * workspace (#347) will mount it, on rows the page lets you edit, with its state kept per attempt in the shape of
 * `tools.calculator` (ADR 0004 section 5). It is what the browser tests of #348 drive.
 *
 * `?attempt=<id>` picks the attempt (default `attempt-1`), `?preset=<name>` its starting rows. Closing the calculator
 * unmounts the panel; reopening reads the saved record again, so what returns is what was stored, never what was in memory.
 */
interface Stored {
  readonly v: 1;
  readonly angle: 'radians' | 'degrees';
  readonly mode: 'graph';
  readonly expressions: readonly { readonly id: string; readonly text: string; readonly visible: boolean }[];
  readonly viewport: Viewport;
  readonly tables: readonly TableSpec[];
}

/** Attributes of a field that takes plain text. */
const PLAIN_FIELD = { autoComplete: 'off', spellCheck: false } as const;

const keyOf = (attempt: string): string => `apcy.graphlab.${attempt}`;

function fresh(preset: string): Stored {
  const plot = defaultPlotState();
  const rows = graphLab.presets[preset] ?? graphLab.presets.mixed!;
  return { v: 1, angle: 'radians', mode: 'graph', expressions: rows.map((text, index) => ({ id: `row-${index + 1}`, text, visible: true })), viewport: plot.viewport, tables: [plot.table] };
}

/** Reads an attempt's record. Anything unreadable, or of another version, is replaced by the defaults and reported. */
function load(attempt: string, preset: string): { stored: Stored; reset: boolean } {
  try {
    const raw = localStorage.getItem(keyOf(attempt));
    if (raw === null) return { stored: fresh(preset), reset: false };
    const value = JSON.parse(raw) as Partial<Stored> | null;
    if (!value || value.v !== 1 || !Array.isArray(value.expressions)) return { stored: fresh(preset), reset: true };
    const restored = restorePlotState(value.viewport, value.tables?.[0]);
    const expressions = value.expressions.filter(row => typeof row?.id === 'string' && typeof row.text === 'string')
      .map(row => ({ id: row.id, text: row.text, visible: row.visible !== false }));
    return { stored: { v: 1, angle: 'radians', mode: 'graph', expressions, viewport: restored.state.viewport, tables: [restored.state.table] }, reset: restored.reset };
  } catch {
    return { stored: fresh(preset), reset: true };
  }
}

function save(attempt: string, stored: Stored): void {
  try { localStorage.setItem(keyOf(attempt), JSON.stringify(stored)); } catch { /* storage unavailable: the lab then runs in memory */ }
}

const params = new URLSearchParams(location.search);
const PRESET = params.get('preset') ?? 'mixed';

function Lab() {
  const [attempt, setAttempt] = useState(params.get('attempt') ?? 'attempt-1');
  const [open, setOpen] = useState(true);
  const [session, setSession] = useState(() => load(attempt, PRESET));
  const stored = session.stored;
  const plotState: PlotState = { viewport: stored.viewport, table: stored.tables[0]! };

  const update = (next: Stored): void => {
    save(attempt, next);
    setSession({ stored: next, reset: false });
  };
  const switchTo = (next: string): void => {
    save(attempt, stored);
    setAttempt(next);
    setSession(load(next, PRESET));
    setOpen(true);
  };
  const functions: PlotFunction[] = stored.expressions.map(row => ({ id: row.id, text: row.text, visible: row.visible }));
  const setRow = (id: string, text: string): void => update({ ...stored, expressions: stored.expressions.map(row => (row.id === id ? { ...row, text } : row)) });
  const choose = (name: string): void => {
    const next = fresh(name);
    update({ ...stored, expressions: next.expressions });
  };

  return <main class="GraphLab">
    <header class="GraphLab__masthead">
      <p class="GraphLab__eyebrow">{graphLabText.devNote}</p>
      <h1 class="GraphLab__title">{graphLabText.title}</h1>
      <p class="GraphLab__intro">{graphLabText.intro}</p>
    </header>
    <div class="GraphLab__controls">
      <div class="GraphLab__attempts" role="group" aria-label={graphLabText.attempts}>
        {['attempt-1', 'attempt-2'].map((id, index) => <button
          key={id} type="button" class="GraphLab__button" aria-pressed={attempt === id} onClick={() => switchTo(id)}
        >{graphLabText.attempt.replace('{n}', String(index + 1))}</button>)}
      </div>
      {open
        ? <button type="button" class="GraphLab__button" onClick={() => setOpen(false)}>{graphLabText.closeCalculator}</button>
        : <button type="button" class="GraphLab__button" onClick={() => { setSession(load(attempt, PRESET)); setOpen(true); }}>{graphLabText.reopenCalculator}</button>}
      <label class="GraphLab__preset">
        <span>{graphLabText.preset}</span>
        <select class="GraphLab__select" onChange={event => choose(event.currentTarget.value)} value="">
          <option value="" disabled>{graphLabText.preset}</option>
          {Object.keys(graphLab.presets).map(name => <option key={name} value={name}>{graphLab.names[name]}</option>)}
        </select>
      </label>
    </div>
    {session.reset && <p class="GraphLab__notice" role="status">{graphLabText.resetNotice}</p>}
    {open
      ? <div class="GraphLab__body">
        <fieldset class="GraphLab__rows">
          <legend>{graphLabText.rows}</legend>
          {stored.expressions.map((row, index) => <label class="GraphLab__row" key={row.id}>
            <span>{graphLabText.row.replace('{n}', String(index + 1))}</span>
            <input class="GraphLab__input" type="text" value={row.text} {...PLAIN_FIELD} onInput={event => setRow(row.id, event.currentTarget.value)} />
          </label>)}
          {stored.expressions.length < 8 && <button type="button" class="GraphLab__button" onClick={() => update({ ...stored, expressions: [...stored.expressions, { id: `row-${stored.expressions.length + 1}`, text: '', visible: true }] })}>{graphLabText.addRow}</button>}
        </fieldset>
        <GraphPanel
          key={attempt}
          functions={functions} angle={stored.angle} state={plotState}
          onStateChange={next => update({ ...stored, viewport: next.viewport, tables: [next.table] })}
        />
      </div>
      : <p class="GraphLab__closed">{graphLabText.closed}</p>}
    <section class="GraphLab__stored" aria-labelledby="graph-lab-stored-title">
      <h2 class="GraphLab__subtitle" id="graph-lab-stored-title">{graphLabText.stored}</h2>
      <pre class="GraphLab__pre" id="graph-lab-stored">{JSON.stringify(stored)}</pre>
    </section>
  </main>;
}

document.title = graphLabText.windowTitle;
render(<Lab />, document.getElementById('lab')!);
