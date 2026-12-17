import { useEffect, useRef } from 'preact/hooks';
import { Icon, type IconName } from './Icon';
import { focusables, isKey } from './focus';
import { classes, stateClass, type ForcedState } from './state';
import './Menu.css';

export type MenuItem = { id: string; icon: IconName; label: string; onSelect?: () => void; disabled?: boolean; state?: ForcedState };

/**
 * A dropdown menu (UI-MORE-02 to UI-MORE-05): rows 56 px tall, each our icon and a label, under a soft shadow with
 * no border. Up and Down move between rows (wrapping), Home and End reach the ends, Escape and Tab call `onDismiss`
 * (the opener returns focus to itself, DEC-16, DEC-17). `autoFocus` focuses the first row when the menu opens.
 */
export function Menu({ items, label, onDismiss, autoFocus = false, align = 'end' }: { items: MenuItem[]; label: string; onDismiss?: () => void; autoFocus?: boolean; align?: 'start' | 'end' }) {
  const list = useRef<HTMLUListElement>(null);
  useEffect(() => { if (autoFocus && list.current) focusables(list.current)[0]?.focus(); }, [autoFocus]);
  const onKeyDown = (event: KeyboardEvent) => {
    const rows = list.current ? focusables(list.current) : [];
    const at = rows.indexOf(document.activeElement as HTMLElement);
    const go = (index: number) => { event.preventDefault(); rows[(index + rows.length) % rows.length]?.focus(); };
    if (isKey(event, 'ArrowDown')) go(at + 1);
    else if (isKey(event, 'ArrowUp')) go(at < 0 ? -1 : at - 1);
    else if (isKey(event, 'Home')) go(0);
    else if (isKey(event, 'End')) go(-1);
    else if (onDismiss && (isKey(event, 'Escape') || isKey(event, 'Tab'))) { event.preventDefault(); onDismiss(); }
  };
  return <ul ref={list} class={classes('Menu', `Menu--${align}`)} role="menu" aria-label={label} onKeyDown={onKeyDown}>
    {items.map(item => <li key={item.id} role="none">
      <button type="button" role="menuitem" tabIndex={-1} class={classes('Menu__item', stateClass(item.state))}
        aria-disabled={item.disabled ? 'true' : undefined}
        onClick={() => { if (!item.disabled) item.onSelect?.(); }}>
        <Icon icon={item.icon} class="Menu__icon" />
        <span class="Menu__label">{item.label}</span>
      </button>
    </li>)}
  </ul>;
}
