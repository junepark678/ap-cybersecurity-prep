// Settings, Licences (#606): every package in the app, and the text of the one that is open.
import { useEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, trainerText } from '../../../text/trainer';
import { licencesText } from '../../../text/trainer-licences';
import { Button, Notice } from '../layout';
import { SubPage } from '../skills/SubPage';
import { Words } from '../sync/SyncScreen';
import './Licences.css';

/** `Licences` of `content/licences.ts`, which the screens may not import. */
interface Package { name: string; version: string; licence: string; source?: string; texts: readonly number[] }
export interface LicenceSource {
  list(): Promise<readonly { id: 'web' | 'fonts' | 'rust' | 'java'; packages: readonly Package[] }[]>;
  texts(): Promise<readonly string[]>;
}

/** What `read` gives: undefined until it has, null when it failed. */
function useRead<T>(read: () => Promise<T>): [T | null | undefined, () => void] {
  const [value, setValue] = useState<T | null | undefined>(undefined);
  const attempt = () => { setValue(undefined); read().then(setValue, () => setValue(null)); };
  useEffect(attempt, []);
  return [value, attempt];
}

export function LicencesScreen({ licences, appImage, onBack }: {
  licences: LicenceSource;
  /** Whether this is the desktop app, which keeps the notices of its other parts in files of its own. */
  appImage: boolean; onBack: () => void;
}) {
  const [groups, again] = useRead(licences.list);
  const [open, setOpen] = useState<string | null>(null);
  return <SubPage title={licencesText.title} class="TrainerLicences" onBack={onBack}
    notice={groups === null ? <Notice action={trainerText.tryAgain} onAction={again}>{licencesText.failed}</Notice> : null}>
    <p>{licencesText.lead}</p>
    {appImage ? <p><Words>{licencesText.appImage}</Words></p> : null}
    {groups === undefined ? <p>{licencesText.opening}</p> : null}
    {groups?.map(({ id, packages }) => <section key={id} aria-labelledby={`licences-${id}`}>
      <h2 id={`licences-${id}`}>{licencesText[id]}</h2>
      <ul class="TrainerList">{packages.map(found => {
        const key = `${id} ${found.name} ${found.version}`;
        return <Row key={key} found={found} open={open === key} onToggle={() => setOpen(open === key ? null : key)} texts={licences.texts} />;
      })}</ul>
    </section>)}
  </SubPage>;
}

function Row({ found, open, onToggle, texts }: { found: Package; open: boolean; onToggle: () => void; texts: LicenceSource['texts'] }) {
  const button = useRef<HTMLButtonElement>(null);
  return <li class="LicenceRow">
    <button ref={button} type="button" class="LicenceRow__name" aria-expanded={open} onClick={onToggle}>
      <span>{found.name} <span class="LicenceRow__version">{found.version}</span></span>
      <span class="TrainerList__state">{found.licence}</span>
      <Icon icon={open ? 'chevron-up' : 'chevron-down'} />
    </button>
    {/* The text may be long, so the way back to its name stands at its end too. */}
    {open ? <Text found={found} texts={texts} onClose={() => { button.current?.focus(); onToggle(); }} /> : null}
  </li>;
}

function Text({ found, texts, onClose }: { found: Package; texts: LicenceSource['texts']; onClose: () => void }) {
  const [all, again] = useRead(texts);
  if (all === undefined) return <p class="LicenceText">{licencesText.openingText}</p>;
  if (all === null) return <Notice action={trainerText.tryAgain} onAction={again}>{licencesText.failed}</Notice>;
  return <div class="LicenceText">
    {found.source ? <p>{fill(licencesText.source, { url: found.source })}</p> : null}
    {found.texts.map(n => <pre key={n}>{all[n]}</pre>)}
    <Button onClick={onClose}>{fill(licencesText.close, { name: found.name })}</Button>
  </div>;
}
