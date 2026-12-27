import { useImperativeHandle, useRef } from 'preact/hooks';
import type { GraphSurfaceProps } from './types';

/** The graph (#716). This first commit is its props and handle for the workspace's author; the drawing follows. */
export function GraphSurface(props: GraphSurfaceProps) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useImperativeHandle(props.ref, () => ({
    home: () => props.onView(props.home ?? null),
    fit: () => {},
    focus: () => canvas.current?.focus()
  }), [props.onView, props.home]);
  return <div class="GraphSurface" data-theme={props.theme}><canvas ref={canvas} class="GraphSurface__canvas" tabIndex={0} /></div>;
}
