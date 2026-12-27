// Settings' list of dropped packs (#539): which are loaded, which are not, and why, and which are still arriving.
import { useLayoutEffect, useState } from 'preact/hooks';
import { fill } from '../../../text/trainer';
import { packsText } from '../../../text/trainer-packs';
import { Button } from '../layout';
import { SubPage } from '../skills/SubPage';
import { folderTrouble } from './messages';
import type { SyncSetup } from './setup';
import { useSync } from './SyncNotice';
import { Words } from './SyncScreen';
import './Sync.css';

/** `ShelfPack` of `sync/packs.ts`, which the screens may not import. */
export type ListedPack = { name: string } & (
  | { pack: { items: readonly unknown[] }; refused?: undefined; arriving?: undefined }
  | { pack?: undefined; refused: 'size' | 'count' | 'unfinished' | 'unreadable' | { reason: string }; arriving?: undefined }
  | { pack?: undefined; refused?: undefined; arriving: true });
export interface PackList {
  readonly list: readonly ListedPack[];
  subscribe(listener: () => void): () => void;
}

const fileName = (name: string): string => `${name}.json`;
const WHY = { size: packsText.tooBig, count: packsText.overCount, unfinished: packsText.cutShort, unreadable: packsText.cannotRead };

/** The packs as they now are, drawn again whenever they change. */
export function usePacks(packs: PackList | null): readonly ListedPack[] {
  const [, redraw] = useState(0);
  useLayoutEffect(() => packs?.subscribe(() => redraw(value => value + 1)), [packs]);
  return packs?.list ?? [];
}

/** What Settings' row says of them. */
export function packsState(list: readonly ListedPack[]): string {
  const refused = list.filter(pack => pack.refused).length, arriving = list.filter(pack => pack.arriving).length;
  return refused ? fill(packsText.rowRefused, { count: refused }) : arriving ? fill(packsText.rowArriving, { count: arriving })
    : list.length ? fill(packsText.rowLoaded, { count: list.length }) : packsText.rowNone;
}

export function PacksScreen({ packs, sync, clock, onBack, onSync }: {
  packs: PackList | null; sync: SyncSetup | null; clock: () => number; onBack: () => void; onSync: () => void;
}) {
  const list = usePacks(packs);
  const view = useSync(sync);
  const trouble = sync && view ? folderTrouble(view, sync.platform, clock()) : undefined;
  const refused = list.filter(pack => pack.refused !== undefined);
  const arriving = list.filter(pack => pack.arriving);
  const loaded = list.filter(pack => pack.pack !== undefined);
  return <SubPage title={packsText.title} class="TrainerSync TrainerPacks" onBack={onBack}>
    <ul class="TrainerList TrainerSync__facts"><li><span>{packsText.folder}</span><span><Words>{packsText.folderName}</Words></span></li></ul>
    {/* The first look at the folder says nothing yet: neither that it is in trouble, nor that it holds no packs. */}
    {trouble?.state === 'checking' ? null : trouble ? <div class="TrainerPacks__off">{trouble.state === 'off' ? null : <p>{trouble.words}</p>}
      <Button onClick={onSync}>{trouble.state === 'off' ? packsText.setUp : packsText.openSync}</Button></div>
      : !list.length ? <p class="TrainerSync__quiet">{packsText.none}</p> : null}
    {refused.length ? <section aria-labelledby="packs-refused">
      <h2 id="packs-refused">{packsText.refused}</h2>
      <ul class="TrainerList">{refused.map(({ name, refused: why }) => <li key={name} class="TrainerPacks__refused">
        <span>{fileName(name)}</span>
        <p><Words>{typeof why === 'object' ? why.reason : WHY[why!]}</Words></p>
      </li>)}</ul>
    </section> : null}
    {arriving.length ? <section aria-labelledby="packs-arriving">
      <h2 id="packs-arriving">{packsText.arriving}</h2>
      <ul class="TrainerList">{arriving.map(({ name }) => <li key={name}><span>{fileName(name)}</span></li>)}</ul>
    </section> : null}
    {loaded.length ? <section aria-labelledby="packs-loaded">
      <h2 id="packs-loaded">{packsText.loaded}</h2>
      <ul class="TrainerList">{loaded.map(({ name, pack }) => <li key={name}>
        <span>{fileName(name)}</span>
        <span class="TrainerList__state">{pack!.items.length === 1 ? packsText.oneQuestion : fill(packsText.questions, { count: pack!.items.length })}</span>
      </li>)}</ul>
    </section> : null}
  </SubPage>;
}
