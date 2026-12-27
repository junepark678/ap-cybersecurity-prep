import { render } from 'preact';
import { useRef, useState } from 'preact/hooks';
import { evaluateRows, isFailure, isValue, namesOf, type RowOutput } from '../calculator';
import { MathField, type FieldPlace, type MathFieldHandle } from '../calculator/field';
import '../styles/index.css';
import { fieldLabText as labText } from '../text/field-lab';
import './field-lab.css';

/**
 * The field lab (development builds only, dist/gallery-field.html, #715): rows of the calculator's field with what the
 * engine makes of each, in the exam's look and in the phone's. `?look=exam|phone`, `?theme=light|dark`, `?size=14..28`,
 * `?width=` in px, `?keypad` and any number of `?row=` choose what is shown; `?bare` leaves the lab's own controls out.
 */
const params = new URLSearchParams(location.search);
const EXAMPLES = [
  'y = x^2 - 4x + 1', 'f(x) = (x^2 + 1)/(2x - 3)', 'y = sqrt(x + 3)', 'integral(x^2 sin(x), 0, pi)', 'sum(1/k^2, k, 1, 10)', 'derivative(x^3 - 2x, 2)',
  'g(x) = {x < 0 : -x, 0 <= x < 2 : x^2, 4}', 'y < e^(-x^2/2)', 'nthroot(8, 3) + abs(-3/4)', 'r = 1 + cos(theta)', 'a_1 = log(1000)', ''
];
const KEYS = ['7', '8', '9', '/', 'x', '^2', '^', 'sqrt', '4', '5', '6', '*', 'y', '(', ')', 'pi', '1', '2', '3', '-', 'a', 'sin', 'ln', 'e^', '0', '.', '=', '+', 'ArrowLeft', 'ArrowRight', 'Backspace', 'Enter'];
const FACES: Readonly<Record<string, string>> = { '/': '÷', '*': '×', '-': '−', '^2': 'x²', '^': 'xʸ', sqrt: '√', pi: 'π', 'e^': 'eˣ', ArrowLeft: '←', ArrowRight: '→', Backspace: '⌫', Enter: '↵' };

const LOOKS = { phone: 'phone', exam: 'exam', dark: 'dark', light: 'light' } as const;

interface LabRow { readonly id: number; readonly text: string }

const shown = ({ result }: RowOutput): string => (isValue(result) ? `= ${Number(result.value.toPrecision(10))}` : '');

function Lab() {
  const given = params.getAll('row');
  const [rows, setRows] = useState<readonly LabRow[]>(() => (given.length ? given : EXAMPLES).map((text, id) => ({ id, text })));
  const [look, setLook] = useState<string>(params.get('look') === LOOKS.phone ? LOOKS.phone : LOOKS.exam);
  const [dark, setDark] = useState(params.get('theme') === 'dark');
  const [size, setSize] = useState(Number(params.get('size')) || 20);
  const [keypad, setKeypad] = useState(params.has('keypad'));
  const [active, setActive] = useState<number | null>(null);
  const handles = useRef(new Map<number, MathFieldHandle>());
  const next = useRef(1000);
  const names = namesOf(rows.map(({ text }) => text));
  const results = evaluateRows(rows.map(({ id, text }) => ({ id: String(id), text })));

  const focus = (index: number, place: FieldPlace) => { const row = rows[index]; if (row) handles.current.get(row.id)?.focus(place); };
  const add = (index: number) => {
    const id = next.current++;
    setRows([...rows.slice(0, index + 1), { id, text: '' }, ...rows.slice(index + 1)]);
    setTimeout(() => handles.current.get(id)?.focus('end'));
  };
  const width = params.get('width');
  return <main class="FieldLab" data-look={look} data-theme={dark ? LOOKS.dark : LOOKS.light}>
    {!params.has('bare') && <div class="FieldLab__controls">
      <label><input type="checkbox" checked={look === LOOKS.phone} onChange={event => setLook(event.currentTarget.checked ? LOOKS.phone : LOOKS.exam)} />{labText.phone}</label>
      <label><input type="checkbox" checked={dark} onChange={event => setDark(event.currentTarget.checked)} />{labText.dark}</label>
      <label><input type="checkbox" checked={keypad} onChange={event => setKeypad(event.currentTarget.checked)} />{labText.keypad}</label>
      <label>{labText.size}<input type="range" min={14} max={28} value={size} onInput={event => setSize(Number(event.currentTarget.value))} /></label>
    </div>}
    <div class="FieldLab__rows" style={{ fontSize: `${size}px`, ...(width ? { width: `${width}px` } : {}) }}>
      {rows.map((row, index) => {
        const { result } = results[index]!;
        return <div key={row.id} class="FieldLab__row" data-active={active === row.id || undefined}>
          <MathField ref={handle => { if (handle) handles.current.set(row.id, handle); else handles.current.delete(row.id); }}
            text={row.text} names={names} label={labText.row.replace('{number}', String(index + 1))} systemKeyboard={!keypad}
            problem={active !== row.id && isFailure(result) && results[index]!.kind === 'invalid' ? result.span : null}
            onText={text => setRows(current => current.map(other => (other.id === row.id ? { ...other, text } : other)))}
            onEnter={() => add(index)}
            onLines={lines => setRows(current => current.flatMap(other => (other.id === row.id ? [other, ...lines.map(text => ({ id: next.current++, text }))] : [other])))}
            onMove={(direction, x) => focus(index + (direction === 'up' ? -1 : 1), { x })}
            onEmptyBackspace={() => { if (rows.length > 1) { focus(index ? index - 1 : 1, 'end'); setRows(rows.filter(other => other !== row)); } }}
            onFocus={() => setActive(row.id)} onBlur={() => setActive(current => (current === row.id ? null : current))} />
          <output class="FieldLab__value">{shown(results[index]!)}</output>
          <code class="FieldLab__text" aria-label={labText.text}>{row.text}</code>
        </div>;
      })}
    </div>
    {keypad && <div class="FieldLab__keys">
      {KEYS.map(key => <button key={key} type="button" data-key={key} onMouseDown={event => event.preventDefault()}
        onClick={() => { if (active !== null) handles.current.get(active)?.press(key); }}>{FACES[key] ?? key}</button>)}
    </div>}
  </main>;
}

document.title = labText.windowTitle;
render(<Lab />, document.getElementById('lab')!);
