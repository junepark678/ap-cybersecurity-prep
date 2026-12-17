import type { ComponentChildren } from 'preact';
import { useRef } from 'preact/hooks';
import { isKey } from './focus';
import { classes } from './state';
import './Tabs.css';

export interface TabItem { id: string; label: ComponentChildren; /** A fuller accessible name than the visible label. */ name?: string }

/** The ids that tie a tab to its panel: `<prefix>-tab-<id>` and `<prefix>-panel-<id>`. */
export const tabIds = (prefix: string, id: string) => ({ tab: `${prefix}-tab-${id}`, panel: `${prefix}-panel-${id}` });

/** Props for a tab panel, hidden while another tab is selected. */
export function tabPanel(prefix: string, id: string, selected: string) {
  const ids = tabIds(prefix, id);
  return { id: ids.panel, role: 'tabpanel', 'aria-labelledby': ids.tab, hidden: id !== selected, tabIndex: -1 } as const;
}

/**
 * A row of tabs (own design, #95): one Tab stop on the selected tab; Left, Right, Home and End select and focus
 * another (automatic activation). The selected tab has a bold label over a 3 px accent rule; the DEC-10 ring shows
 * keyboard focus. Panels come from `tabPanel`.
 */
export function Tabs({ tabs, selected, onSelect, label, prefix, size = 'regular' }: {
  tabs: readonly TabItem[]; selected: string; onSelect: (id: string) => void; label: string; prefix: string; size?: 'regular' | 'compact';
}) {
  const strip = useRef<HTMLDivElement>(null);
  const onKeyDown = (event: KeyboardEvent) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const at = tabs.findIndex(tab => tab.id === selected);
    const next = isKey(event, 'ArrowRight') ? (at + 1) % tabs.length : isKey(event, 'ArrowLeft') ? (at - 1 + tabs.length) % tabs.length
      : isKey(event, 'Home') ? 0 : isKey(event, 'End') ? tabs.length - 1 : null;
    if (next === null) return;
    event.preventDefault();
    onSelect(tabs[next].id);
    strip.current?.querySelector<HTMLElement>(`#${tabIds(prefix, tabs[next].id).tab}`)?.focus();
  };
  return <div class={classes('Tabs', `Tabs--${size}`)} role="tablist" aria-label={label} ref={strip} onKeyDown={onKeyDown}>
    {tabs.map(tab => {
      const ids = tabIds(prefix, tab.id);
      return <button type="button" role="tab" class="Tabs__tab" key={tab.id} id={ids.tab} aria-controls={ids.panel}
        aria-selected={tab.id === selected} tabIndex={tab.id === selected ? 0 : -1} aria-label={tab.name}
        onClick={() => onSelect(tab.id)}>{tab.label}</button>;
    })}
  </div>;
}
