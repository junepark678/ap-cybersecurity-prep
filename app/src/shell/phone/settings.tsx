// The engine's side of the phone's Settings and of the pages under it (#710): what they are told, what their taps do,
// and the two things they show as a document. Nothing about the sync folder is decided here: the states are those of
// `screens/trainer/sync/messages.ts` over the view of `openSyncSetup`, and the phone only words them.
import type { ComponentChild, ComponentChildren } from 'preact';
import { useLayoutEffect } from 'preact/hooks';
import { createLicences, type LicenceGroup, type Licences } from '../../content/licences';
import {
  holdings, isoDay, listed, messages, placementLength, readHistory, resetEvent, standing, total,
  type ListedPack, type SyncSetup, type SyncView,
} from '../../screens/trainer';
import { fill, programNames } from '../../text/trainer';
import { licencesText } from '../../text/trainer-licences';
import { packsText } from '../../text/trainer-packs';
import { syncText } from '../../text/trainer-sync';
import type { Line, NewEvent, Program, TrainerEvent } from '../../trainer/types';
import type {
  FLAG_REASONS, Intent, PackRow, PhonePage, ProgramRef, SettingsPart, Standing, SyncDevice, SyncLine, SyncPart, SyncState,
} from './contract';
import { programsHere, programsInUse, type Learner } from './parts';

/** Settings and the pages under it: the part is theirs. */
export const SETTINGS_PAGES: readonly PhonePage[] = ['settings', 'sync', 'packs', 'stars', 'flags', 'reset', 'licences', 'read'];

type FlagEvent = Extract<TrainerEvent, { type: 'flag' }>;
type Reason = typeof FLAG_REASONS[number];

const programRef = (id: Program): ProgramRef => ({ id, title: programNames[id] });

/** The states as the phone knows them: one of each kind, the number says how many. */
const STATES: Partial<Record<ReturnType<typeof messages>[number]['state'], SyncState>> = { gapOne: 'gap', lacksMany: 'lacks' };

/** What only this visit to the Sync page knows. */
export interface SyncVisit { wrote: boolean | null; renameFailed: boolean }

/** The part of a copy of the app that has no sync folder, as in a browser. */
const NO_FOLDER: SyncPart = {
  state: 'off', at: null, lines: [{ state: 'off', attention: false }], busy: null, failed: null, review: null, label: null, answers: 0, devices: [], wrote: null,
};

/** What the Sync page shows of `view`. `own` is this device's id, and `lines` its log as merged. */
export function syncPart(
  view: SyncView, platform: SyncSetup['platform'], own: string, lines: readonly Line[], now: number, { wrote, renameFailed }: SyncVisit = { wrote: null, renameFailed: false },
): SyncPart {
  const { pass, review } = view;
  const code = pass?.folder === 'read-only' ? 'read-only' : pass?.error;
  const said: SyncLine[] = messages(view, platform, now).map(({ state, attention, action, about }) => ({
    state: STATES[state] ?? state as SyncState, attention,
    // Details are said with the fault, and the way to this page is not shown on it.
    ...(action?.act === 'retry' || action?.act === 'choose' ? { act: action.act } : {}),
    ...(about ? { ...(about.name === null ? {} : { name: about.name }), ...(about.count === undefined ? {} : { count: about.count }), ...(about.at === undefined ? {} : { at: about.at }) } : {}),
    ...(state === 'unwritten' || state === 'ownStorage' ? { cause: code === 'read-only' || code === 'no-space' ? code : 'io' as const } : {}),
  }));
  const device = ({ name, lastAnswer }: { name: string | null; lastAnswer: number | null }, mine: boolean): SyncDevice => ({ name, own: mine, lastAnswer });
  const [mine] = holdings(lines.filter(({ dev }) => dev === own));
  const others = pass?.devices ?? [];
  return {
    state: review ? 'review' : pass?.folder === 'off' ? 'off' : said.some(({ attention }) => attention) ? 'fault' : 'on',
    at: pass?.passedAt ?? null,
    lines: said,
    busy: view.busy,
    failed: view.failed ?? (renameFailed ? 'rename' : null),
    review: review && {
      kind: review.kind, label: review.label,
      instead: review.kind === 'above' ? review.nested : review.kind === 'own' ? review.shared : null,
      devices: review.kind === 'holds' ? listed(review.devices, own).map(found => ({ ...device(found, found.dev === own), answers: found.answers })) : [],
    },
    label: pass?.label ?? null,
    answers: lines.filter(({ type, v }) => type === 'answer' && v === 1).length,
    devices: [
      device(mine ?? { name: null, lastAnswer: null }, true),
      ...listed(mine ? [mine, ...others] : others, own).filter(({ dev }) => dev !== own).map(found => device(found, false)),
    ],
    wrote,
  };
}

export function packRows(list: readonly ListedPack[]): PackRow[] {
  return list.map(({ name, pack, refused, arriving }) => ({
    name, questions: pack ? pack.items.length : null,
    refused: typeof refused === 'string' ? refused : null, reason: typeof refused === 'object' ? refused.reason : null, arriving: !!arriving,
  }));
}

/** The latest flag of each question that is flagged now, the latest first. */
function flags({ lines, state }: Learner): FlagEvent[] {
  const latest = new Map<string, FlagEvent>();
  for (const { type, v, raw } of lines) {
    if (type !== 'flag' || v !== 1) continue;
    const record = JSON.parse(raw) as FlagEvent;
    latest.set(record.item, record);
  }
  return [...latest.values()].filter(({ item, on }) => on && state.flagged.has(item)).sort((a, b) => b.t - a.t);
}

/** The skills that have a star and are of this copy of the app. */
const starred = ({ index, state }: Learner): string[] => state.prefs.stars.filter(star => index.skills.some(({ id }) => id === star));

export function starsOf(learner: Learner): NonNullable<SettingsPart['starred']> {
  const { index, state } = learner, units = new Map<string, NonNullable<SettingsPart['starred']>[number]>();
  for (const program of programsInUse(learner)) {
    for (const { id, title, group, group_title: name } of index.skills.filter(skill => skill.program === program).sort((a, b) => a.order - b.order)) {
      const unit = units.get(group) ?? { id: group, title: name, program: programRef(program), skills: [] };
      units.set(group, unit);
      unit.skills.push({ id, title, on: state.prefs.stars.includes(id) });
    }
  }
  return [...units.values()];
}

export function flaggedOf(learner: Learner): NonNullable<SettingsPart['flagged']> {
  const { index } = learner;
  const asked = new Map(Object.entries(index.pools).flatMap(([skill, pool]) => pool.map(({ id, n }) => [id, { skill, made: n !== undefined }] as const)));
  // A question that is made from a template has the template's id and its own number after it (`picker.ts`).
  const skillOf = (item: string): string | undefined => {
    const own = asked.get(item), from = asked.get(item.replace(/-\d{3}$/, ''));
    return own && !own.made ? own.skill : from?.made ? from.skill : undefined;
  };
  const title = (item: string): string => index.skills.find(({ id }) => id === skillOf(item))?.title ?? item;
  return flags(learner).map(({ item, reason, t }) => ({ item, skill: title(item), reason: reason as Reason, at: t }));
}

export function resetOf({ index, lines }: Learner): NonNullable<SettingsPart['reset']> {
  const parts = standing(readHistory(lines, index));
  return {
    all: total(parts.values()),
    skills: index.skills.filter(({ id }) => parts.has(id)).map(({ id, title, program }) => ({ id, title, program: programRef(program), ...parts.get(id) as Standing })),
  };
}

const licencesOf = (groups: readonly LicenceGroup[] | null): NonNullable<SettingsPart['licences']> => ({
  failed: !groups,
  groups: (groups ?? []).map(({ id, packages }) => ({ id, packages: packages.map(({ name, version, licence }, at) => ({ key: `${id}/${at}`, name, version, licence })) })),
});

/** What Settings is told on every one of its pages. `dev` is this device. */
export function settingsBase(learner: Learner, dev: string, sync: SyncPart, packs: readonly ListedPack[], version: string): SettingsPart {
  const { index, state, now } = learner, open = state.openSets.get(dev);
  return {
    programs: programsHere(index).map(id => ({ ...programRef(id), ...state.prefs.programs[id] })),
    today: isoDay(now),
    placement: programsInUse(learner).map(id => ({
      ...programRef(id), questions: placementLength(index, id),
      done: open?.plan.mode === 'placement' && open.plan.program === id ? open.done.length : null,
    })),
    sync, packs: packRows(packs), stars: starred(learner).length, flags: flags(learner).length, version,
  };
}

/** What the engine gives Settings to work with. */
export interface SettingsHost {
  sync: SyncSetup | null;
  packs: { readonly list: readonly ListedPack[]; subscribe(listener: () => void): () => void } | null;
  /** This device, whose id a copied installation changes. */
  dev(): string;
  /** Every line this device holds: a reset covers all of them. */
  stored(): readonly Line[];
  version: string;
  /** Sends the parts that changed. */
  publish(): void;
  /** Writes a record. What could not be saved is said by the phone, with "Try again". It is done when the write is, saved or not. */
  save(event: NewEvent): Promise<unknown>;
  /** For a test: the licences of the build are read from its files. */
  licences?: Licences;
}

export interface Settings {
  part(learner: Learner, page: PhonePage): SettingsPart;
  /** Does what a tap in Settings asks for. False for an intent of another page. */
  act(intent: Intent, learner: Learner): boolean;
  /** The learner has come to `page`: what only the last visit knew is forgotten, and what this one shows is read. */
  arrive(page: PhonePage): void;
  /** What the `read` page shows. */
  document(): ComponentChild;
  /** Whether that is all there. */
  settled(): boolean;
}

export function createSettings({ sync, packs, dev, stored, version, publish, save, licences = createLicences() }: SettingsHost): Settings {
  let visit: SyncVisit = { wrote: null, renameFailed: false };
  /** Undefined until the list is read, null when that failed. */
  let list: readonly LicenceGroup[] | null | undefined;
  let texts: readonly string[] | null | undefined;
  /** What the `read` page shows: `sync`, or the key of a licence. */
  let reading = 'sync';
  let listing = false;
  /** The stars that were asked for and are still being written: a tap that follows is held against them, not against the record. */
  const starring = new Map<string, boolean>();
  packs?.subscribe(publish);

  function readList() {
    if (listing || list) return;
    listing = true;
    list = undefined;
    licences.list().then(found => { list = found; }, () => { list = null; }).finally(() => { listing = false; publish(); });
  }
  function readTexts() {
    if (texts) return;
    texts = undefined;
    readList();
    licences.texts().then(found => { texts = found; }, () => { texts = null; }).finally(publish);
  }

  const done = (work: Promise<unknown> | undefined) => { work?.catch(() => {}); };
  function syncAct(act: Extract<Intent, { type: 'sync' }>['act']) {
    if (!sync) return;
    if (act === 'choose') done(sync.choose());
    else if (act === 'accept') done(sync.accept());
    else if (act === 'stop') done(sync.stop());
    else if (act === 'retry') done(sync.retry());
    else {
      visit = { ...visit, wrote: null };
      publish();
      sync.writeEverything().then(wrote => { visit = { ...visit, wrote }; }, () => { visit = { ...visit, wrote: false }; }).finally(publish);
    }
  }

  return {
    part(learner, page) {
      const part = settingsBase(
        learner, dev(), sync ? syncPart(sync.view(), sync.platform, dev(), learner.lines, learner.now, visit) : NO_FOLDER, packs?.list ?? [], version,
      );
      if (page === 'stars') part.starred = starsOf(learner);
      if (page === 'flags') part.flagged = flaggedOf(learner);
      if (page === 'reset') part.reset = resetOf(learner);
      if (page === 'licences' && list !== undefined) part.licences = licencesOf(list);
      return part;
    },
    act(intent, learner) {
      switch (intent.type) {
        case 'sync': syncAct(intent.act); return true;
        case 'rename': {
          visit = { ...visit, renameFailed: false };
          const name = intent.name.trim();
          if (sync && name) sync.log.rename(name).catch(() => { visit = { ...visit, renameFailed: true }; }).finally(publish);
          return true;
        }
        case 'star': {
          const { skill, on } = intent;
          if (learner.index.skills.some(({ id }) => id === skill) && (starring.get(skill) ?? learner.state.prefs.stars.includes(skill)) !== on) {
            starring.set(skill, on);
            // Written or not, the record speaks for itself again once the last tap has had its turn.
            void save({ type: 'prefs', stars: { [skill]: on } }).finally(() => { if (starring.get(skill) === on) starring.delete(skill); });
          }
          return true;
        }
        case 'unflag': {
          const flag = flags(learner).find(({ item }) => item === intent.item);
          if (flag) void save({ type: 'flag', item: flag.item, rev: flag.rev, reason: flag.reason, on: false });
          return true;
        }
        case 'reset':
          // It covers all that this device holds now, from every device.
          if (intent.scope === 'all' || learner.index.skills.some(({ id }) => id === intent.scope)) void save(resetEvent(intent.scope, stored()));
          return true;
        case 'read':
          if (intent.what === 'licences') readList();
          else {
            reading = intent.what;
            if (reading !== 'sync') readTexts();
          }
          publish();
          return true;
        default: return false;
      }
    },
    arrive(page) {
      if (page === 'licences') readList();
      // What a tap led to is said once, on the visit it was made on.
      if (page !== 'sync' && (visit.wrote !== null || visit.renameFailed)) visit = { wrote: null, renameFailed: false };
    },
    document() {
      if (reading === 'sync') return <SyncGuide />;
      const [group, at] = reading.split('/'), found = list?.find(({ id }) => id === group)?.packages[Number(at)];
      if (list === null || texts === null) return <div class="PhoneDoc PhoneRead"><p class="PhoneDoc__note">{licencesText.failed}</p></div>;
      if (!found || !texts) return <div class="PhoneDoc PhoneRead" />;
      return <Read key={reading}>
        <p class="PhoneRead__lead">{found.name} {found.version} · {found.licence}</p>
        {found.source ? <p class="PhoneRead__lead">{fill(licencesText.source, { url: found.source })}</p> : null}
        {found.texts.map(n => <pre key={n}>{texts![n]}</pre>)}
      </Read>;
    },
    settled: () => reading === 'sync' || list === null || texts !== undefined,
  };
}

/**
 * What is read with the steps. The Sync page explains nothing, so these stand here, and the desktop's pages no longer
 * say them (#712): `docs/trainer.md` has them for a computer.
 */
const GUIDE = [
  { title: 'Folders that Android refuses', text: 'Android does not let an app open the top level of the storage, `Download`, `Android/data` or `Android/obb`. A folder inside `Documents` works.' },
  { title: 'What is shared', text: 'Your answers, results and settings, as plain text. Anyone who can open the folder can read them.' },
  { title: 'What this app does not do', text: 'It sends nothing. Syncthing is a separate app, and it does the copying. This app cannot see whether Syncthing is running.' },
  {
    title: 'If nothing arrives',
    text: 'Check that you chose the same folder on both devices, not one above or inside it. If you deleted the folder and made it again, remove it in Syncthing, restart Syncthing and accept it again.',
  },
  { title: packsText.title, text: 'A pack adds questions written for you. Put its file in the folder named `packs`, inside your sync folder.' },
];

/** Draws what stands between backticks as a name to look for. */
const Words = ({ children }: { children: string }) => <>{children.split('`').map((part, k) => k % 2 ? <code key={k}>{part}</code> : part)}</>;

/** How sync is set up: the steps in the words of the desktop's page, then what goes with them. It is read when it is wanted. */
function SyncGuide() {
  return <Read>
    <h2>{syncText.steps}</h2>
    <ol>{syncText.android.map(step => <li key={step}><Words>{step}</Words></li>)}</ol>
    {GUIDE.flatMap(({ title, text }) => [<h2 key={title}>{title}</h2>, <p key={text}><Words>{text}</Words></p>])}
  </Read>;
}

/** A page to read. It opens at its top, wherever the document before it was scrolled to: the web view is one page. */
function Read({ children }: { children: ComponentChildren }) {
  useLayoutEffect(() => { window.scrollTo(0, 0); }, []);
  return <div class="PhoneDoc PhoneRead">{children}</div>;
}
