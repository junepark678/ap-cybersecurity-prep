import { render } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import '../styles/index.css';
import './surface-lab.css';
import { fitRows } from '../calculator/fit/fit';
import { curveLook, drawnRows, GraphSurface, type GraphHandle, type GraphPoints, type GraphRow, type GraphTheme, type Viewport } from '../calculator/graph';
import { surfaceLabText as labText } from '../text/surface-lab';
import { surfaceLab } from './surface-lab-data';

/**
 * The surface lab (development builds only, dist/gallery-surface.html): the graph of #716 alone, mounted as the
 * workspace (#717) will mount it, on rows the page lets you edit. It is what the browser tests of the graph drive and
 * what is shown of it before the workspace is there.
 *
 * `?preset=<name>` picks the rows (or `?rows=<row>;<row>` gives them), `?size=<width>x<height>` the box (none: it fills the page and can be dragged larger
 * and smaller), `?theme=dark`, `?look=phone`, `?angle=degrees`, `?chosen=<row number>`, `?view=<xMin>,<xMax>,<yMin>,<yMax>` and `?home=` likewise for where Home goes.
 */
const params = new URLSearchParams(location.search);
const PLAIN_FIELD = { autoComplete: 'off', spellCheck: false, autoCapitalize: 'off' } as const;
const SIZES = ['', '720x420', '412x300', '360x240', '300x520'] as const;
const NUMBER_ROW = /^\s*([a-z])\s*=\s*(-?\d+(?:\.\d+)?)\s*$/;

interface Row { readonly id: string; readonly text: string; readonly visible: boolean }

const rowsOf = (preset: string): Row[] => (params.get('rows')?.split(';') ?? surfaceLab.presets[preset] ?? surfaceLab.presets.start!).map((text, index) => ({ id: `row-${index + 1}`, text, visible: true }));

function viewOf(name: string): Viewport | null {
  const parts = params.get(name)?.split(',').map(Number);
  return parts?.length === 4 && parts.every(Number.isFinite) ? { xMin: parts[0]!, xMax: parts[1]!, yMin: parts[2]!, yMax: parts[3]! } : null;
}
const HOME = viewOf('home');

function Lab() {
  const [preset, setPreset] = useState(params.get('preset') ?? 'start');
  const [rows, setRows] = useState(() => rowsOf(preset));
  const [size, setSize] = useState(params.get('size') ?? '');
  const [theme, setTheme] = useState<GraphTheme>(params.get('theme') === 'dark' ? 'dark' : 'light');
  const [phone, setPhone] = useState(params.get('look') === 'phone');
  const [degrees, setDegrees] = useState(params.get('angle') === 'degrees');
  const [view, setView] = useState<Viewport | null>(() => viewOf('view') ?? HOME);
  const [chosen, setChosen] = useState<string | null>(params.has('chosen') ? `row-${params.get('chosen')}` : null);
  const handle = useRef<GraphHandle>(null);
  const box = useRef<HTMLDivElement>(null);

  const [width, height] = size.split('x').map(Number);
  useLayoutEffect(() => {
    if (!box.current) return;
    box.current.style.width = width ? `${width}px` : '';
    box.current.style.height = height ? `${height}px` : '';
  }, [size]);

  const angle = degrees ? 'degrees' : 'radians';
  const withTable = preset === 'table';
  const fitted = withTable ? fitRows(surfaceLab.table.map(point => [String(point.x), String(point.y)] as const), 'linear') : null;
  const graphRows: GraphRow[] = rows.map((row, index) => ({ kind: 'expression', id: row.id, text: row.text, colour: index, visible: row.visible }));
  if (fitted?.status === 'fit') graphRows.push({ kind: 'fit', id: 'fit-1', text: labText.fit, colour: rows.length + 1, visible: true, fit: fitted.fit });
  const points: GraphPoints[] = withTable ? [{ id: 'table-1', colour: rows.length, visible: true, points: surfaceLab.table }] : [];
  const drawn = drawnRows(graphRows, angle);
  const choose = (name: string): void => {
    setPreset(name);
    setRows(rowsOf(name));
    setChosen(null);
  };
  const edit = (id: string, text: string): void => setRows(list => list.map(row => (row.id === id ? { ...row, text } : row)));

  return <main class={`SurfaceLab${theme === 'dark' ? ' SurfaceLab--dark' : ''}${phone ? ' SurfaceLab--phone' : ''}`}>
    <div class="SurfaceLab__bar">
      <label>{labText.preset}
        <select class="SurfaceLab__select" id="lab-preset" value={preset} onChange={event => choose(event.currentTarget.value)}>
          {Object.keys(surfaceLab.presets).map(name => <option key={name} value={name}>{labText.presets[name as keyof typeof labText.presets]}</option>)}
        </select>
      </label>
      <label>{labText.size}
        <select class="SurfaceLab__select" id="lab-size" value={size} onChange={event => setSize(event.currentTarget.value)}>
          {SIZES.map(option => <option key={option} value={option}>{option || labText.free}</option>)}
        </select>
      </label>
      <label><input type="checkbox" id="lab-phone" checked={phone} onChange={event => setPhone(event.currentTarget.checked)} />{labText.phone}</label>
      <label><input type="checkbox" id="lab-dark" checked={theme === 'dark'} onChange={event => setTheme(event.currentTarget.checked ? 'dark' : 'light')} />{labText.dark}</label>
      <label><input type="checkbox" id="lab-degrees" checked={degrees} onChange={event => setDegrees(event.currentTarget.checked)} />{labText.degrees}</label>
      <button type="button" class="SurfaceLab__button" id="lab-home" onClick={() => handle.current?.home()}>{labText.home}</button>
      <button type="button" class="SurfaceLab__button" id="lab-fit" onClick={() => handle.current?.fit()}>{labText.fit}</button>
    </div>
    <div class="SurfaceLab__body">
      <ul class="SurfaceLab__rows">
        {rows.map((row, index) => {
          const number = NUMBER_ROW.exec(row.text);
          return <li key={row.id} class={`SurfaceLab__row${chosen === row.id ? ' SurfaceLab__row--chosen' : ''}`}>
            <Dot colour={curveLook(index, theme).colour} on={row.visible} label={labText.show.replace('{n}', String(index + 1))}
              onToggle={() => setRows(list => list.map(other => (other.id === row.id ? { ...other, visible: !other.visible } : other)))} />
            <input class="SurfaceLab__input" type="text" value={row.text} aria-label={labText.row.replace('{n}', String(index + 1))} {...PLAIN_FIELD}
              onFocus={() => setChosen(row.id)} onInput={event => edit(row.id, event.currentTarget.value)} />
            {number && <input class="SurfaceLab__slider" type="range" min={-10} max={10} step={0.1} value={Number(number[2])} aria-label={number[1]}
              onInput={event => edit(row.id, `${number[1]} = ${event.currentTarget.value}`)} />}
          </li>;
        })}
        <li><button type="button" class="SurfaceLab__button" id="lab-add" onClick={() => setRows(list => [...list, { id: `row-${list.length + 1}`, text: '', visible: true }])}>{labText.add}</button></li>
      </ul>
      <div class={`SurfaceLab__box${size ? '' : ' SurfaceLab__box--free'}`} ref={box} id="lab-box">
        {(drawn.size > 0 || points.length > 0 || params.has('always')) && <GraphSurface ref={handle} rows={graphRows} points={points} angle={angle} view={view} onView={setView} home={HOME}
          chosen={chosen} onChoose={setChosen} theme={theme} />}
      </div>
    </div>
    <p class="SurfaceLab__state" id="lab-state">{`${labText.view}: ${view ? JSON.stringify(view) : labText.none} · ${labText.chosen}: ${chosen ?? labText.none}`}</p>
  </main>;
}

/** The dot at the start of a row, in the row's colour: it shows and hides the curve. */
function Dot({ colour, on, label, onToggle }: { readonly colour: string; readonly on: boolean; readonly label: string; readonly onToggle: () => void }) {
  const dot = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => { dot.current?.style.setProperty('--dot', colour); }, [colour]);
  return <button type="button" class="SurfaceLab__dot" ref={dot} aria-pressed={on} aria-label={label} onClick={onToggle} />;
}

document.title = labText.windowTitle;
render(<Lab />, document.getElementById('lab')!);
