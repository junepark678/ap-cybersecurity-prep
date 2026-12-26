import type { ComponentChildren, Ref } from 'preact';
import { Icon, type IconName } from '../../../components';
import { classes } from '../../../components/state';
import { trainerText } from '../../../text/trainer';
import { Corners } from './corners';
import './Layout.css';

export type Destination = 'start' | 'skills' | 'sheets' | 'progress' | 'settings';

const DESTINATIONS: { id: Destination; icon: IconName }[] = [
  { id: 'start', icon: 'start' }, { id: 'skills', icon: 'skills' }, { id: 'sheets', icon: 'sheets' }, { id: 'progress', icon: 'progress' }, { id: 'settings', icon: 'settings' },
];

/**
 * The Trainer's frame: tabs at the bottom of a narrow window with Settings and Home in the page's heading row, and one
 * side column with all of them on a wide or short one. The stylesheet shows each button in one place only. `at` is null in a set, which has no navigation.
 * `onHome` leads back to the exam Home, where there is one.
 */
export function TrainerLayout({ at, onGo, onHome, rootRef, children }: {
  at: Destination | null;
  onGo: (destination: Destination) => void;
  onHome?: () => void;
  rootRef?: Ref<HTMLDivElement>;
  children: ComponentChildren;
}) {
  const corner = (name: string, icon: IconName, current: boolean, onClick: () => void) => <button type="button" class="TrainerCorner"
    aria-label={name} aria-current={current ? 'page' : undefined} onClick={onClick}><Icon icon={icon} filled={current} /></button>;
  const corners = at ? {
    home: onHome && corner(trainerText.home, 'chevron-left', false, onHome),
    settings: corner(trainerText.settings, 'settings', at === 'settings', () => onGo('settings')),
  } : {};
  return <div ref={rootRef} class={classes('Trainer', !at && 'Trainer--bare')}>
    {at ? <nav class="TrainerNav" aria-label={trainerText.sections}>
      {onHome ? <button type="button" class="TrainerNav__item TrainerNav__item--home" onClick={onHome}>
        <Icon icon="chevron-left" /><span>{trainerText.home}</span>
      </button> : null}
      {DESTINATIONS.map(({ id, icon }) => <button key={id} type="button" class={`TrainerNav__item TrainerNav__item--${id}`}
        aria-current={id === at ? 'page' : undefined} onClick={() => onGo(id)}>
        <Icon icon={icon} filled={id === at} /><span>{trainerText[id]}</span>
      </button>)}
    </nav> : null}
    <Corners.Provider value={corners}>{children}</Corners.Provider>
  </div>;
}
