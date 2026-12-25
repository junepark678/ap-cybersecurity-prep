import type { ComponentChildren, Ref } from 'preact';
import { Icon, type IconName } from '../../../components';
import { classes } from '../../../components/state';
import { trainerText } from '../../../text/trainer';
import './Layout.css';

export type Destination = 'start' | 'skills' | 'sheets' | 'settings';

const DESTINATIONS: { id: Destination; icon: IconName }[] = [
  { id: 'start', icon: 'start' }, { id: 'skills', icon: 'skills' }, { id: 'sheets', icon: 'sheets' }, { id: 'settings', icon: 'settings' },
];

/**
 * The Trainer's frame: tabs at the bottom of a narrow window with Settings in the top corner, and one side column on a
 * wide or short one. It is one list in one order for every width. `at` is null in a set, which has no navigation.
 * `onHome` leads back to the exam Home, where there is one.
 */
export function TrainerLayout({ at, onGo, onHome, rootRef, children }: {
  at: Destination | null;
  onGo: (destination: Destination) => void;
  onHome?: () => void;
  rootRef?: Ref<HTMLDivElement>;
  children: ComponentChildren;
}) {
  return <div ref={rootRef} class={classes('Trainer', !at && 'Trainer--bare', !!at && !!onHome && 'Trainer--home')}>
    {at ? <nav class="TrainerNav" aria-label={trainerText.sections}>
      {onHome ? <button type="button" class="TrainerNav__item TrainerNav__item--home" onClick={onHome}>
        <Icon icon="chevron-left" /><span>{trainerText.home}</span>
      </button> : null}
      {DESTINATIONS.map(({ id, icon }) => <button key={id} type="button" class={`TrainerNav__item TrainerNav__item--${id}`}
        aria-current={id === at ? 'page' : undefined} onClick={() => onGo(id)}>
        <Icon icon={icon} filled={id === at} /><span>{trainerText[id]}</span>
      </button>)}
    </nav> : null}
    {children}
  </div>;
}
