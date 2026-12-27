import { useEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../components';
import { wt } from '../../text/calculator-workspace';
import { HOLD_MS, padOf, REPEAT_MS, type PadKey, type PadPage } from './pad-keys';

export interface PadProps {
  readonly page: PadPage;
  readonly onPage: (page: PadPage) => void;
  /** One key for whatever is typed into: a command of the field, or what is typed. */
  readonly onPress: (press: string, held?: boolean) => void;
  /** A tick under the finger: `key` as a key goes down, `hold` as a held key gives its relative. The phone's haptics. */
  readonly onTick?: (kind: 'key' | 'hold') => void;
  /** The keys have a desktop's room: the numbers have a ninth key to a row. */
  readonly wide?: boolean;
}

/** A face as drawn: `^` raises the letters and digits after it. */
function Face({ face }: { face: string }) {
  const parts = face.split(/(\^[A-Za-z0-9−]+)/).filter(Boolean);
  return <span class="WkKey__text">{parts.map((part, index) => part.startsWith('^') ? <sup key={index} class="WkKey__raised">{part.slice(1)}</sup> : part)}</span>;
}

/** A word of four letters is set smaller where the keys are a phone's. */
const LONG = /^[a-z]{4,}$/;
const nameOf = (key: { name: PadKey['name']; nameValues?: Record<string, string> }): string => wt(key.name, key.nameValues);

/** What one press of a pointer on a key is doing. */
interface Press {
  readonly key: PadKey;
  readonly pointer: number;
  timer: ReturnType<typeof setTimeout> | null;
  /** The key already did its work: a relative was given, or it repeats. */
  done: boolean;
}

/**
 * The keypad (#717): keys of one height, a page of numbers, one of functions, one of letters. A key acts as the finger
 * leaves it; one that deletes or moves acts as it goes down and goes on while held; a long press gives the near
 * relative, shown over the key. The keys never take the focus, so the caret stays where it is typed.
 */
export function Pad({ page, onPage, onPress, onTick, wide = false }: PadProps) {
  const press = useRef<Press | null>(null);
  const [down, setDown] = useState<string | null>(null);
  const [held, setHeld] = useState<string | null>(null);
  // The newest handlers, for timers that outlive a render.
  const live = useRef({ onPress, onTick });
  live.current = { onPress, onTick };

  const stop = () => {
    const current = press.current;
    if (current?.timer) clearTimeout(current.timer);
    press.current = null;
    setDown(null);
    setHeld(null);
  };
  useEffect(() => stop, []);

  const act = (key: PadKey, held = false) => {
    if (key.page) onPage(key.page);
    else if (key.press !== undefined) live.current.onPress(key.press, held);
  };

  const begin = (key: PadKey, event: PointerEvent) => {
    if (event.button !== 0 || press.current) return;
    // The caret stays in what is typed into.
    event.preventDefault();
    // A mouse that leaves the key still ends its press here.
    try { (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId); } catch { /* the pointer is already gone */ }
    const current: Press = { key, pointer: event.pointerId, timer: null, done: false };
    press.current = current;
    setDown(key.id);
    live.current.onTick?.('key');
    if (key.repeats) {
      current.done = true;
      act(key);
      const again = () => {
        if (press.current !== current) return;
        act(key, true);
        current.timer = setTimeout(again, REPEAT_MS);
      };
      current.timer = setTimeout(again, HOLD_MS);
    } else if (key.held) {
      current.timer = setTimeout(() => {
        if (press.current !== current) return;
        current.done = true;
        setHeld(key.id);
        live.current.onTick?.('hold');
        live.current.onPress(key.held!.press);
      }, HOLD_MS);
    }
  };

  const end = (key: PadKey, event: PointerEvent, inside: boolean) => {
    const current = press.current;
    if (!current || current.pointer !== event.pointerId || current.key !== key) return;
    const act_ = inside && !current.done;
    stop();
    if (act_) act(key);
  };

  return <div class="WkPad" data-page={page} role="group" aria-label={wt('keypad')} onMouseDown={event => event.preventDefault()}>
    {padOf(page, wide).map((row, index) => <div key={index} class="WkPad__row">
      {row.map(key => <button key={key.id} type="button" tabIndex={-1} class={`WkKey WkKey--${key.tone}`} data-key={key.id} data-long={LONG.test(key.face ?? '') ? '' : undefined}
        data-down={down === key.id ? '' : undefined} aria-label={nameOf(key)} aria-pressed={key.page ? key.page === page : undefined}
        onPointerDown={event => begin(key, event)}
        onPointerUp={event => {
          const box = (event.currentTarget as HTMLElement).getBoundingClientRect();
          end(key, event, event.clientX >= box.left && event.clientX <= box.right && event.clientY >= box.top - 12 && event.clientY <= box.bottom + 12);
        }}
        onPointerCancel={event => end(key, event, false)}
        onLostPointerCapture={event => end(key, event, false)}
        onContextMenu={event => event.preventDefault()}
        // A screen reader's press has no pointer.
        onClick={event => { if (event.detail === 0) act(key); }}>
        <span class="WkKey__face">
          {key.icon ? <Icon icon={key.icon} class="WkKey__icon" /> : <Face face={key.face ?? ''} />}
          {key.held && !key.held.plain ? <span class="WkKey__more" aria-hidden="true"><Face face={key.held.mark ?? key.held.face} /></span> : null}
        </span>
        {held === key.id && key.held ? <span class="WkKey__held" aria-hidden="true"><Face face={key.held.face} /></span> : null}
      </button>)}
    </div>)}
  </div>;
}
