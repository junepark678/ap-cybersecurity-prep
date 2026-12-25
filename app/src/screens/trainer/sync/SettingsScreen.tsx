import { Icon } from '../../../components';
import { trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { syncText } from '../../../text/trainer-sync';
import type { EventLog, Program } from '../../../trainer/types';
import type { GoalsPlace } from '../goals/places';
import { usePrefs } from '../goals/prefs';
import { Programs } from '../goals/Programs';
import { Notice, Page } from '../layout';
import { messages } from './messages';
import type { SyncSetup } from './setup';
import { useSync } from './SyncNotice';
import './Sync.css';

/** Settings: the programs with their exam dates, and the ways to the other goals and to Sync. Each change is saved as it is made. */
export function SettingsScreen({ log, sync, clock, programs, mocks, onOpen }: {
  log: EventLog; sync: SyncSetup | null; clock: () => number;
  /** The programs this copy of the app has questions for. */
  programs: readonly Program[];
  /** Whether this copy of the app also holds mock exams. */
  mocks: boolean;
  onOpen: (place: GoalsPlace | 'sync') => void;
}) {
  const view = useSync(sync);
  const { prefs, change, retry } = usePrefs(log);
  const now = clock();
  const row = (place: GoalsPlace | 'sync', name: string, state: string | number | null = null) => <li class="SettingsRow"><button type="button" onClick={() => onOpen(place)}>
    <span>{name}</span>
    <span class="TrainerList__state">{state}</span>
    <Icon icon="chevron-right" />
  </button></li>;
  return <Page title={trainerText.settings} class="TrainerSettings"
    notice={retry ? <Notice action={trainerText.tryAgain} onAction={retry}>{syncText.unsavedChange}</Notice> : null}>
    {programs.length ? <Programs programs={programs} prefs={prefs} now={now} onChange={change} /> : null}
    <ul class="TrainerList">
      {programs.length ? <>
        {row('stars', goalsText.stars, prefs.stars.length || goalsText.starsNone)}
        {row('placement', goalsText.placement)}
        {mocks ? row('mocks', goalsText.mocks) : null}
      </> : null}
      {row('sync', syncText.title, sync && view ? messages(view, sync.platform, now)[0].short : null)}
      {programs.length ? row('reset', goalsText.reset) : null}
    </ul>
  </Page>;
}
