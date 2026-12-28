import { useRef, useState } from 'preact/hooks';
import { niceStep } from '../plot/numbers';
import { numberText as valueText, parameterProblem, placesOf, type ParameterSpec } from '../plot/parameters';
import { wt } from '../../text/calculator-workspace';
import { Cell, type Typing } from './Cell';
import { cellNumber } from './reading';
import { numberText } from './numbers';

export interface SliderProps {
  readonly name: string;
  readonly value: number;
  readonly spec: ParameterSpec;
  /** The value under the thumb, on the slider's own steps. */
  readonly onValue: (value: number) => void;
  /** New ends, with the step that goes with them. */
  readonly onRange: (spec: ParameterSpec) => void;
  readonly onDragStart: () => void;
  readonly onDragEnd: () => void;
  readonly systemKeyboard: boolean;
  readonly onTyping: (typing: Typing) => void;
}

const clamp = (value: number, low: number, high: number) => Math.min(high, Math.max(low, value));

/** The step that goes with two ends: a hundredth of what lies between them, as 1, 2 or 5 of a power of ten. */
export const stepFor = (min: number, max: number): number => niceStep((max - min) / 100, 'down');

/** `value` on the steps of `spec`, inside its ends. */
export function snapped(value: number, spec: ParameterSpec): number {
  const places = placesOf(spec.step, spec.min);
  const stepped = spec.min + Math.round((clamp(value, spec.min, spec.max) - spec.min) / spec.step) * spec.step;
  return Number(clamp(stepped, spec.min, spec.max).toFixed(Math.min(9, places)));
}

/**
 * The slider of a letter (#717): the thumb follows the finger from wherever it lands on the track, the arrows step,
 * and each end is a number that a tap turns into a cell.
 */
export function Slider({ name, value, spec, onValue, onRange, onDragStart, onDragEnd, systemKeyboard, onTyping }: SliderProps) {
  const track = useRef<HTMLDivElement>(null);
  const canceling = useRef(false);
  const [edit, setEdit] = useState<{ end: 'min' | 'max'; text: string } | null>(null);
  const [dragging, setDragging] = useState(false);
  const share = clamp((value - spec.min) / (spec.max - spec.min), 0, 1);

  const at = (clientX: number): number => {
    const box = track.current!.getBoundingClientRect();
    return snapped(spec.min + clamp((clientX - box.left) / Math.max(1, box.width), 0, 1) * (spec.max - spec.min), spec);
  };

  const begin = (event: PointerEvent) => {
    if (event.button !== 0) return;
    event.preventDefault();
    const target = event.currentTarget as HTMLElement;
    // The arrows go on from where the finger left it.
    target.focus({ preventScroll: true });
    try { target.setPointerCapture(event.pointerId); } catch { /* the pointer is already gone */ }
    setDragging(true);
    onDragStart();
    onValue(at(event.clientX));
    const move = (next: PointerEvent) => { if (next.pointerId === event.pointerId) onValue(at(next.clientX)); };
    const end = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      target.removeEventListener('pointermove', move);
      target.removeEventListener('pointerup', end);
      target.removeEventListener('pointercancel', end);
      setDragging(false);
      onDragEnd();
    };
    target.addEventListener('pointermove', move);
    target.addEventListener('pointerup', end);
    target.addEventListener('pointercancel', end);
  };

  const keys = (event: KeyboardEvent) => {
    const big = (spec.max - spec.min) / 10;
    const by = event.key === 'ArrowLeft' || event.key === 'ArrowDown' ? -spec.step : event.key === 'ArrowRight' || event.key === 'ArrowUp' ? spec.step
      : event.key === 'PageDown' ? -big : event.key === 'PageUp' ? big : null;
    if (event.key === 'Home' || event.key === 'End') { event.preventDefault(); onValue(event.key === 'Home' ? spec.min : spec.max); return; }
    if (by === null) return;
    event.preventDefault();
    onValue(snapped(value + by, spec));
  };

  const commit = () => {
    if (!edit) return;
    const typed = cellNumber(edit.text);
    setEdit(null);
    if (typed === null) return;
    const [min, max] = edit.end === 'min' ? [typed, spec.max] : [spec.min, typed];
    if (!(min < max)) return;
    const next = { name, min, max, step: stepFor(min, max) };
    if (parameterProblem(next)) return;
    onRange(next);
    // The value stays inside the new ends.
    if (value < min || value > max) onValue(snapped(value, next));
  };

  const end = (which: 'min' | 'max') => edit?.end === which
    ? <Cell class="WkSlider__end WkSlider__end--edit" value={edit.text} label={wt(which === 'min' ? 'sliderFrom' : 'sliderTo', { name })}
      systemKeyboard={systemKeyboard} onTyping={onTyping} maxLength={12} onValue={text => setEdit({ end: which, text })} onEnter={commit}
      onEscape={() => { canceling.current = true; setEdit(null); }}
      onBlur={() => { if (canceling.current) canceling.current = false; else commit(); }}
      inputRef={element => { if (element && document.activeElement !== element) { element.focus(); element.select(); } }} />
    : <button type="button" class="WkSlider__end" aria-label={wt(which === 'min' ? 'sliderFrom' : 'sliderTo', { name })}
      onClick={() => setEdit({ end: which, text: valueText(spec[which]) })}>{numberText(spec[which], 6)}</button>;

  return <div class="WkSlider" data-dragging={dragging ? '' : undefined}>
    {end('min')}
    <div class="WkSlider__track" ref={track} role="slider" tabIndex={0} aria-label={wt('slider', { name })} aria-orientation="horizontal"
      aria-valuemin={spec.min} aria-valuemax={spec.max} aria-valuenow={value} aria-valuetext={numberText(value)}
      onPointerDown={begin} onKeyDown={keys} style={{ '--wk-at': `${share * 100}%` }}>
      <span class="WkSlider__rail" />
      <span class="WkSlider__fill" />
      <span class="WkSlider__thumb" />
    </div>
    {end('max')}
  </div>;
}
