import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Calculator } from '../calculator/ui/Calculator';
import { CalculatorStore } from '../calculator/ui/store';
import type { CalculatorState } from '../calculator/ui/state';
import { calculatorBenchText as text } from '../text/calculator-lab';
import '../shell/phone/phone.css';
import './calculator-bench.css';

/**
 * The bench of the new calculator (#717), development builds only: `gallery-calculator.html?new`. The calculator alone
 * in a box of any size, in the exam's look or the phone's, light or dark, with our keypad or the system's keyboard,
 * under a rule with a graph or without. What is typed is kept in this browser.
 *
 *   ?new&look=exam|phone&theme=light|dark&keys=own|system&rule=graphing|scientific&type=1|2&w=412&h=560&bare&fresh
 *
 * `bare` shows the calculator and nothing of the bench; `fresh` starts with nothing stored. Without `w` and `h` the box
 * fills the window. `scripts/calculator-demo.mjs` makes one file of it, to show where there is no server.
 */
const KEY = 'apcy-calculator-bench';

/** The phone's own colours where the system gives none (`Theme.kt`), light and dark, by role. */
const MATERIAL = {
  light: {
    primary: '#4c662b', 'on-primary': '#ffffff', 'primary-container': '#cdeda3', 'on-primary-container': '#354e16',
    'secondary-container': '#dce7c8', 'on-secondary-container': '#404a33', tertiary: '#386663', error: '#ba1a1a', 'on-error': '#ffffff',
    'error-container': '#ffdad6', 'on-error-container': '#93000a', surface: '#f9faef', 'on-surface': '#1a1c16', 'on-surface-variant': '#44483d',
    outline: '#75796c', 'outline-variant': '#c5c8ba', 'surface-container-low': '#f3f4e9', 'surface-container': '#eeefe3',
    'surface-container-high': '#e8e9de', 'surface-container-highest': '#e2e3d8', 'inverse-surface': '#2f312a', 'inverse-on-surface': '#f1f2e6'
  },
  dark: {
    primary: '#b1d18a', 'on-primary': '#1f3701', 'primary-container': '#354e16', 'on-primary-container': '#cdeda3',
    'secondary-container': '#404a33', 'on-secondary-container': '#dce7c8', tertiary: '#a0d0cb', error: '#ffb4ab', 'on-error': '#690005',
    'error-container': '#93000a', 'on-error-container': '#ffdad6', surface: '#12140e', 'on-surface': '#e2e3d8', 'on-surface-variant': '#c5c8ba',
    outline: '#8f9285', 'outline-variant': '#44483d', 'surface-container-low': '#1a1c16', 'surface-container': '#1e201a',
    'surface-container-high': '#282b24', 'surface-container-highest': '#33362e', 'inverse-surface': '#e2e3d8', 'inverse-on-surface': '#2f312a'
  }
} as const;

type LookName = 'exam' | 'phone';
type Theme = 'light' | 'dark';
const [PHONE, OWN, SYSTEM] = ['phone', 'own', 'system'] as const;
const LOOKS = [['exam', text.exam], ['phone', text.phone]] as const;
const THEMES = [['light', text.light], ['dark', text.dark]] as const;
const KEYS = [['own', text.own], ['system', text.system]] as const;
const RULES = [['graphing', text.graphing], ['scientific', text.scientific]] as const;
const TYPES = [['1', text.normal], ['2', text.large]] as const;
const SIZES: readonly (readonly [number, number])[] = [[360, 320], [360, 640], [412, 560], [412, 870], [400, 620], [640, 480], [960, 540]];

/** A page that cannot have a query of its own (the one-file demo) gives it, and what to start with, on its root element. */
const given = document.documentElement.dataset;
const params = new URLSearchParams(given.query ?? location.search);
const pick = <T extends string>(name: string, allowed: readonly T[], fallback: T): T => {
  const value = params.get(name);
  return allowed.includes(value as T) ? value as T : fallback;
};
const whole = (name: string): number | null => {
  const value = Number(params.get(name));
  return params.has(name) && Number.isInteger(value) && value >= 200 && value <= 4000 ? value : null;
};

function read(): unknown {
  try {
    const raw = localStorage.getItem(KEY) ?? given.seed ?? null;
    return raw === null ? undefined : JSON.parse(raw);
  } catch {
    try { return given.seed === undefined ? undefined : JSON.parse(given.seed); } catch { return undefined; }
  }
}
function write(state: CalculatorState) {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* the bench runs without storage too */ }
}

function Choice<T extends string>({ label, value, options, onChange }: { label: string; value: T; options: readonly (readonly [T, string])[]; onChange: (value: T) => void }) {
  return <span class="Bench__choice" role="radiogroup" aria-label={label}>
    {options.map(([option, word]) => <button key={option} type="button" role="radio" aria-checked={value === option} class="Bench__option"
      onClick={() => onChange(option)}>{word}</button>)}
  </span>;
}

export function CalculatorBench() {
  const [look, setLook] = useState<LookName>(pick('look', ['exam', 'phone'] as const, 'exam'));
  const [theme, setTheme] = useState<Theme>(pick('theme', ['light', 'dark'] as const, 'light'));
  const [keys, setKeys] = useState(pick('keys', ['own', 'system'] as const, look === 'phone' ? 'own' : 'system'));
  const [rule, setRule] = useState(pick('rule', ['graphing', 'scientific'] as const, 'graphing'));
  const [type, setType] = useState(pick('type', ['1', '2'] as const, '1'));
  const [size, setSize] = useState<readonly [number, number] | null>(() => {
    const [w, h] = [whole('w'), whole('h')];
    return w && h ? [w, h] : null;
  });
  const [round, setRound] = useState(0);
  const bare = params.has('bare');
  const stage = useRef<HTMLDivElement>(null);
  // The exam's look has no dark: its tokens are light only.
  const dark = look === 'phone' && theme === 'dark';

  const store = useMemo(() => {
    if (params.has('fresh') && round === 0) { try { localStorage.removeItem(KEY); } catch { /* no storage */ } }
    return new CalculatorStore({ stored: read(), modes: rule === 'graphing' ? ['graphing'] : ['scientific'], onChange: write });
  }, [rule, round]);

  // The phone's look is the page's, as in the app: `html.Phone` and the `--md-*` roles.
  useLayoutEffect(() => {
    const root = document.documentElement;
    root.classList.toggle('Phone', look === 'phone');
    root.classList.toggle('Phone--dark', dark);
    const colours = MATERIAL[dark ? 'dark' : 'light'];
    for (const [role, colour] of Object.entries(colours)) {
      if (look === 'phone') root.style.setProperty(`--md-${role}`, colour);
      else root.style.removeProperty(`--md-${role}`);
    }
  }, [look, dark]);

  useEffect(() => {
    if (given.query !== undefined) return;
    const next = new URLSearchParams(location.search);
    for (const [name, value] of [['look', look], ['theme', theme], ['keys', keys], ['rule', rule], ['type', type]] as const) next.set(name, value);
    if (size) { next.set('w', String(size[0])); next.set('h', String(size[1])); } else { next.delete('w'); next.delete('h'); }
    next.delete('fresh');
    history.replaceState(null, '', `?${next.toString().replace(/=(?=&|$)/g, '')}`);
  }, [look, theme, keys, rule, type, size]);

  const shade: Theme = dark ? 'dark' : 'light';
  const box = size ? { width: `${size[0]}px`, height: `${size[1]}px` } : undefined;
  return <main class="Bench" data-bare={bare ? '' : undefined} data-fill={size ? undefined : ''}>
    {bare ? null : <header class="Bench__bar">
      <Choice label={text.look} value={look} options={LOOKS} onChange={next => { setLook(next); setKeys(next === PHONE ? OWN : SYSTEM); }} />
      <Choice label={text.theme} value={shade} options={THEMES} onChange={setTheme} />
      <Choice label={text.keys} value={keys} options={KEYS} onChange={setKeys} />
      <Choice label={text.rule} value={rule} options={RULES} onChange={setRule} />
      <Choice label={text.type} value={type} options={TYPES} onChange={setType} />
      <span class="Bench__choice" role="group" aria-label={text.sizes}>
        <button type="button" class="Bench__option" aria-pressed={size === null} onClick={() => setSize(null)}>{text.size}</button>
        {SIZES.map(([w, h]) => <button key={w * 10000 + h} type="button" class="Bench__option" aria-pressed={size?.[0] === w && size[1] === h}
          onClick={() => setSize([w, h])}>{w}{'×'}{h}</button>)}
      </span>
      <button type="button" class="Bench__option Bench__option--alone" onClick={() => { try { localStorage.removeItem(KEY); } catch { /* no storage */ } setRound(count => count + 1); }}>{text.start}</button>
    </header>}
    <div class="Bench__stage" ref={stage} style={box} data-look={look}>
      <div class="Bench__card" style={{ '--wk-text': type }}>
        <Calculator key={`${rule}:${round}`} store={store} look={look} dark={dark} ownKeyboard={keys === 'own'} id="calc" autoFocus />
      </div>
    </div>
  </main>;
}
