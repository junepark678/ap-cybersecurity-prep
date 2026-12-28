// What a held key holds, in the place of the question's line (#721, #718): one letter, sign or name each, wide enough
// for a thumb. A tap takes one, and the line is back.
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { MathNode } from '../../../content/math';
import { mathElement } from '../../../render/math';
import { fill } from '../../../text/trainer';
import { paperText } from '../../../text/trainer-paper';

export interface More<Act> { readonly id: string; readonly node: MathNode; readonly name: string; readonly act: Act }

export function Strip<Act>({ items, capitals, label, end, onTake }: {
  items: readonly More<Act>[];
  /** The same letters as capitals, behind a key of the strip's own. */
  capitals?: readonly More<Act>[];
  label: string;
  /** It stands at the side of the key that was held, the right one, and ends there. */
  end?: boolean;
  onTake: (act: Act) => void;
}) {
  const [large, setLarge] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => { if (end && box.current) box.current.scrollLeft = box.current.scrollWidth; }, []);
  return <div ref={box} class={`PaperGiven PaperGiven--more${end ? ' PaperGiven--signs' : ''}`} role="group" aria-label={label} onPointerDown={event => event.preventDefault()} onMouseDown={event => event.preventDefault()}>
    {capitals ? <button type="button" class="PaperGiven__case" aria-label={paperText.capitals} aria-pressed={large} onClick={() => setLarge(on => !on)}>{large ? paperText.lower : paperText.upper}</button> : null}
    {(large && capitals ? capitals : items).map(({ id, node, name, act }) => <button key={id} type="button" class="PaperGiven__chip PaperGiven__chip--one" aria-label={fill(paperText.repeat, { piece: name })} onClick={() => onTake(act)}>
      <span class="Math Math--inline" aria-hidden="true">{mathElement(node, { display: false, label: '' })}</span>
    </button>)}
  </div>;
}
