import { Icon } from '../../../components';
import { trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { licencesText } from '../../../text/trainer-licences';
import { packsText } from '../../../text/trainer-packs';
import { syncText } from '../../../text/trainer-sync';
import type { EventLog, Program } from '../../../trainer/types';
import type { GoalsPlace } from '../goals/places';
import { usePrefs } from '../goals/prefs';
import { Programs } from '../goals/Programs';
import { Notice, Page } from '../layout';
import { folderTrouble, messages } from './messages';
import { packsState, usePacks, type PackList } from './packs';
import type { SyncSetup } from './setup';
import { useSync } from './SyncNotice';
import './Sync.css';

/** Settings: the programs with their exam dates, and the ways to the other goals, to Sync, to the dropped packs and to the licences, and the version. Each change is saved as it is made. */
export function SettingsScreen({ log, sync, packs, clock, programs, mocks, version, onOpen }: {
  log: EventLog; sync: SyncSetup | null; clock: () => number;
  /** The packs of the sync folder. None where there is no such folder, as in a browser. */
  packs: PackList | null;
  /** The programs this copy of the app has questions for. */
  programs: readonly Program[];
  /** Whether this copy of the app also holds mock exams. */
  mocks: boolean;
  version: string;
  onOpen: (place: GoalsPlace | 'sync' | 'packs' | 'licences') => void;
}) {
  const view = useSync(sync);
  const list = usePacks(packs);
  const { prefs, change, retry } = usePrefs(log);
  const now = clock();
  const trouble = sync && view ? folderTrouble(view, sync.platform, now) : undefined;
  const row = (place: GoalsPlace | 'sync' | 'packs' | 'licences', name: string, state: string | number | null = null) => <li class="SettingsRow"><button type="button" onClick={() => onOpen(place)}>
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
      {packs ? row('packs', packsText.title, !trouble || list.length ? packsState(list) : trouble.state === 'checking' ? null : trouble.short) : null}
      {programs.length ? row('reset', goalsText.reset) : null}
      {row('licences', licencesText.title)}
      <li class="SettingsVersion"><span>{licencesText.version}</span><span class="TrainerList__state">{version}</span></li>
    </ul>
  </Page>;
}
