/**
 * The line reader's geometry (DEC-53, UI-LNR-03, UI-LNR-04), free of the DOM so it can be tested on its own. Every
 * value is in CSS pixels of the reading pane's visible box: `top` is the distance from the pane's top edge to the top
 * of the clear band. Page zoom (DEC-02) scales CSS pixels with everything else, so nothing here knows about zoom.
 */
export type ReaderMetrics = {
  /** Height of the pane's visible box. */
  paneHeight: number;
  /** Height of the clear band: `--line-reader-band`, 66 px (DEC-53). */
  band: number;
};

export type ScrollRange = {
  /** The pane's current scroll offset and the most it can scroll. */
  scrollTop: number;
  scrollMax: number;
};

/** The band kept wholly inside the pane; a pane shorter than the band pins it to the top. */
export function clampTop(top: number, { paneHeight, band }: ReaderMetrics): number {
  return Math.max(0, Math.min(top, paneHeight - band));
}

/** Where the band starts when the reader is switched on: centred in the pane (DEC-53). */
export function centredTop(metrics: ReaderMetrics): number {
  return clampTop((metrics.paneHeight - metrics.band) / 2, metrics);
}

/** The band centred on the pointer, `y` measured from the pane's top edge (DEC-53: follow the pointer). */
export function pointerTop(y: number, metrics: ReaderMetrics): number {
  return clampTop(y - metrics.band / 2, metrics);
}

/**
 * One Up (-1) or Down (+1) press: the band moves `step` px (22 px, DEC-53). At a pane edge the band stays at the edge
 * and the pane scrolls by what is left of the step, as far as it can, so the band keeps reaching new lines (the note
 * under DEC-53: scroll to follow the band at a pane edge).
 */
export function stepBand(top: number, direction: -1 | 1, step: number, metrics: ReaderMetrics, scroll: ScrollRange): { top: number; scrollBy: number } {
  const wanted = top + direction * step;
  const next = clampTop(wanted, metrics);
  const rest = wanted - next;
  const scrollBy = rest < 0 ? Math.max(rest, -scroll.scrollTop) : rest > 0 ? Math.min(rest, Math.max(0, scroll.scrollMax - scroll.scrollTop)) : 0;
  return { top: next, scrollBy: scrollBy || 0 };
}

/**
 * Roles whose widgets use the arrow keys themselves: radio groups, tabs, dividers, menus, lists, grids, sliders and
 * typing fields. DEC-53 leaves Up and Down to these; anywhere else in a reading pane they move the band.
 */
export const ARROW_ROLES: ReadonlySet<string> = new Set([
  'radio', 'radiogroup', 'tab', 'tablist', 'slider', 'separator', 'scrollbar', 'spinbutton', 'menu', 'menubar', 'menuitem',
  'menuitemcheckbox', 'menuitemradio', 'listbox', 'option', 'combobox', 'textbox', 'searchbox', 'grid', 'gridcell',
  'tree', 'treegrid', 'treeitem', 'toolbar',
]);
