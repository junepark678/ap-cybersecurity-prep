import { useImperativeHandle, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { graphText } from '../../text/graph';
import { compileRows } from './rows';
import { Surface, type Face } from './surface';
import type { GraphSurfaceProps } from './types';
import './GraphSurface.css';

const KEYS = 'ArrowLeft ArrowRight ArrowUp ArrowDown + - 0 N Tab';
const ROLE = 'img';
const HOUSE = 'M12 3.2 2.6 11.4l1.3 1.5L5 12v8h5.4v-5.2h3.2V20H19v-8l1.1.9 1.3-1.5z';

/**
 * The graph of the calculator (#716): one canvas that fills the box it is put in and moves under the hand. One finger
 * or the mouse pans, two fingers pinch, the wheel zooms at the pointer, a double tap zooms in; a touch on a curve
 * follows it with a point and its coordinates; the points of the chosen curve are dots to tap. The keyboard has all of
 * it (arrows, + and -, 0, Tab or n through the points) and a screen reader hears what the eye reads. The only control
 * that is shown is Home, once the view was moved: at the top right, or in another corner when a dot or a number is there.
 */
export function GraphSurface(props: GraphSurfaceProps) {
  const wrap = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const surface = useRef<Surface | null>(null);
  const [face, setFace] = useState<Face>({ moved: false, label: '', live: '', corner: 'top-right' });

  // Compiled once for each distinct input; the compiled rows hold no state.
  const signature = JSON.stringify([props.rows.map(row => [row.id, row.text, row.visible, row.kind, row.kind === 'fit' ? row.fit : 0]), props.angle]);
  const compiled = useMemo(() => compileRows(props.rows, props.angle), [signature]);

  useLayoutEffect(() => {
    const made = new Surface(canvas.current!, wrap.current!, props, setFace);
    surface.current = made;
    return () => { made.close(); surface.current = null; };
  }, []);
  // In a layout effect: a job for rows that are gone never runs another turn after the render that took them away.
  useLayoutEffect(() => { surface.current?.update(props, compiled, signature); });

  useImperativeHandle(props.ref, () => ({
    home: () => surface.current?.home(),
    fit: () => surface.current?.fit(),
    reach: id => surface.current?.reach(id) ?? null,
    focus: () => canvas.current?.focus({ preventScroll: true })
  }), []);

  return <div class="GraphSurface" ref={wrap} data-theme={props.theme}>
    <canvas ref={canvas} class="GraphSurface__canvas" tabIndex={0} role={ROLE} aria-label={face.label} aria-keyshortcuts={KEYS} />
    {face.moved && <button type="button" class="GraphSurface__home" data-corner={face.corner} aria-label={graphText.surfaceHome} onClick={() => { canvas.current?.focus({ preventScroll: true }); surface.current?.home(); }}>
      <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d={HOUSE} /></svg>
    </button>}
    <p class="GraphSurface__live" role="status">{face.live}</p>
  </div>;
}
