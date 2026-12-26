import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { fill, trainerText } from '../../../text/trainer';
import { syncText } from '../../../text/trainer-sync';
import type { DeviceDescription, DeviceLog } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { details, messages, when, type Message } from './messages';
import { holdings, listed, type Holding, type Review, type SyncSetup, type SyncView } from './setup';
import { useSync } from './SyncNotice';
import './Sync.css';

/** Draws what stands between backticks as a name to look for. */
export const Words = ({ children }: { children: string }) => <>{children.split('`').map((part, k) => k % 2 ? <code key={k}>{part}</code> : part)}</>;

const answersOf = (count: number): string =>
  count === 0 ? syncText.noAnswers : count === 1 ? syncText.oneAnswer : fill(syncText.answers, { count: count.toLocaleString() });

/** Settings, Sync (section 3.7): how to set it up, what was found in a folder before it is used, and how it stands. */
export function SyncScreen({ sync, clock, onBack }: { sync: SyncSetup | null; clock: () => number; onBack: () => void }) {
  const view = useSync(sync);
  const [explained, setExplained] = useState(false);
  const now = clock();
  const stage = !view ? 'browser' : view.review ? 'review' : view.pass?.folder === 'off' ? 'setup' : 'folder';

  // The button that was pressed goes with its page or its notice, so focus moves to the heading. Another page starts at its top.
  const before = useRef(stage);
  const held = useRef<Element | null>(null);
  const moved = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const page = moved.current?.closest('.TrainerPage');
    const lost = held.current?.isConnected === false && document.activeElement === document.body;
    if (before.current !== stage || lost) page?.querySelector('h1')?.focus({ preventScroll: true });
    if (before.current !== stage) page?.scrollTo(0, 0);
    before.current = stage;
    held.current = page?.contains(document.activeElement) ? document.activeElement : null;
  });
  const back = <><span ref={moved} hidden /><Button onClick={onBack}>{syncText.back}</Button></>;
  if (!sync || !view) return <Page title={syncText.title} trailing={back}><p>{syncText.inBrowser}</p></Page>;

  const all = messages(view, sync.platform, now);
  const choosing = view.busy === 'choosing';
  const choose = () => { void sync.choose(); };
  const button = ({ action }: Message): { action?: string; onAction?: () => void } =>
    action?.act === 'retry' ? { action: action.name, onAction: () => { void sync.retry(); } }
      : action?.act === 'choose' ? { action: choosing ? syncText.choosing : action.name, onAction: choose }
      : action?.act === 'details' ? { action: explained ? syncText.hideDetails : action.name, onAction: () => setExplained(!explained) } : {};
  const failure = view.failed === 'choose' ? <Notice action={trainerText.tryAgain} onAction={choose}>{syncText.chooseFailed}</Notice>
    : view.failed === 'stop' ? <Notice action={trainerText.tryAgain} onAction={() => { void sync.stop(); }}>{syncText.stopFailed}</Notice> : null;
  const noticeFor = (message: Message | undefined) => failure ?? (message ? <Notice {...button(message)}>{message.words}</Notice> : null);

  if (view.review) return <Reviewed review={view.review} sync={sync} busy={!!view.busy} choosing={choosing} now={now} trailing={back}
    notice={noticeFor(all.find(({ state, attention }) => attention && state !== 'review'))} />;

  if (stage === 'setup') return <Page title={syncText.title} class="TrainerSync TrainerSync--setup" trailing={back} notice={noticeFor(all.find(({ attention }) => attention))}
    action={<Button variant="primary" busy={!!view.busy} onClick={choose}>{choosing ? syncText.choosing : syncText.chooseFolder}</Button>}>
    <SetUp platform={sync.platform} />
  </Page>;

  const first = all[0];
  return <Page title={syncText.title} class="TrainerSync" trailing={back} notice={noticeFor(first.attention ? first : undefined)}>
    <div class="TrainerSync__state">
      {explained && all.some(({ action }) => action?.act === 'details') ? <ul class="TrainerSync__details">{details(view, now).map(line => <li key={line}>{line}</li>)}</ul> : null}
      {(failure || !first.attention ? all : all.slice(1)).map(({ state, words }, k) => <p key={`${state}${k}`} class="TrainerSync__lead">{words}</p>)}
      {first.state === 'ready' || first.state === 'readyFrom' ? <p>{syncText.readyMeans}</p> : first.state === 'unsynced' && !view.waiting ? <p>{syncText.unsyncedHow}</p> : null}
      {first.state === 'lacks' || first.state === 'lacksMany' ? <Button busy={!!view.busy} onClick={() => { void sync.writeEverything(); }}>{view.busy === 'writing' ? syncText.writingAll : syncText.writeAll}</Button> : null}
    </div>
    <Devices view={view} log={sync.log} now={now} />
    <Folder view={view} sync={sync} now={now} />
  </Page>;
}

const Section = ({ id, title, children }: { id: string; title: string; children: ComponentChildren }) => <section aria-labelledby={`trainer-sync-${id}`}>
  <h2 id={`trainer-sync-${id}`}>{title}</h2>
  {children}
</section>;

function SetUp({ platform }: { platform: DeviceDescription['platform'] }) {
  const android = platform === 'android';
  return <>
    <div class="TrainerSync__intro">
      <p class="TrainerSync__lead">{syncText.offLead}</p>
      <p>{syncText.offHow}</p>
      <Section id="shared" title={syncText.shared}><p>{syncText.sharedText}</p></Section>
      <Section id="not-shared" title={syncText.notShared}><p>{syncText.notSharedText}</p></Section>
    </div>
    <div class="TrainerSync__steps">
      <Section id="steps" title={android ? syncText.stepsAndroid : syncText.stepsLinux}>
        <p>{syncText.apps}</p>
        <ol>{(android ? syncText.android : syncText.linux).map(step => <li key={step}><span><Words>{step}</Words></span></li>)}</ol>
      </Section>
      <Section id="refused" title={syncText.refused}><p><Words>{syncText.refusedText}</Words></p></Section>
    </div>
  </>;
}

function Reviewed({ review, sync, busy, choosing, now, trailing, notice }: {
  review: Review; sync: SyncSetup; busy: boolean; choosing: boolean; now: number; trailing: ComponentChildren; notice: ComponentChildren;
}) {
  const choose = () => { void sync.choose(); };
  const holds = review.kind === 'holds';
  const another = choosing ? syncText.choosing : syncText.chooseAnother;
  return <Page class="TrainerSync TrainerSync--review" trailing={trailing} notice={notice}
    title={holds ? syncText.reviewTitle : review.kind === 'unreadable' ? syncText.unreadableTitle : syncText.wrongTitle}
    action={<>
      {holds ? <Button variant="primary" busy={busy} onClick={() => { void sync.accept(); }}>{syncText.useFolder}</Button>
        : <Button variant="primary" busy={busy} onClick={choose}>{another}</Button>}
      <div class="TrainerSync__others">
        {holds ? <Button busy={busy} onClick={choose}>{another}</Button> : null}
        <Button busy={busy} onClick={() => { void sync.stop(); }}>{syncText.doNotSync}</Button>
      </div>
    </>}>
    {review.label ? <p><Words>{fill(syncText.chosen, { label: review.label })}</Words></p> : null}
    {review.kind === 'holds' ? <>
      <p>{review.devices.some(({ answers }) => answers) ? syncText.reviewLead : syncText.reviewEmpty}</p>
      {review.devices.length ? <Section id="found" title={syncText.reviewDevices}><ul class="TrainerList">
        {listed(review.devices, sync.log.dev).map(device => <li key={device.dev}>
          <span>{device.dev === sync.log.dev ? syncText.thisDevice : device.name ?? syncText.unnamed}</span>
          <span class="TrainerList__state">{answersOf(device.answers)}{device.lastAnswer === null ? null : <><br />{fill(syncText.lastAnswer, { when: when(device.lastAnswer, now) })}</>}</span>
        </li>)}
      </ul></Section> : null}
    </> : <p><Words>{review.kind === 'inside' ? syncText.insideText : review.kind === 'above' ? fill(syncText.aboveText, { nested: review.nested })
      : review.kind === 'own' ? fill(syncText.ownText, { shared: review.shared }) : syncText.unreadableText}</Words></p>}
  </Page>;
}

function Devices({ view, log, now }: { view: SyncView; log: DeviceLog; now: number }) {
  const own = holdings(log.lines().filter(({ dev }) => dev === log.dev))[0] as Holding | undefined;
  const others = view.pass?.devices ?? [];
  const row = (lastAnswer: number | null) => <span class="TrainerList__state">{lastAnswer === null ? syncText.noAnswers : fill(syncText.lastAnswer, { when: when(lastAnswer, now) })}</span>;
  return <Section id="devices" title={syncText.devices}>
    <ul class="TrainerList">
      <OwnDevice name={own?.name ?? ''} log={log}>{row(own?.lastAnswer ?? null)}</OwnDevice>
      {listed(own ? [own, ...others] : others, log.dev).filter(({ dev }) => dev !== log.dev).map(({ dev, name, lastAnswer }) => <li key={dev}><span>{name ?? syncText.unnamed}</span>{row(lastAnswer)}</li>)}
    </ul>
    {view.pass?.passedAt && !others.length ? <p class="TrainerSync__quiet">{syncText.noOthers}</p> : null}
  </Section>;
}

const NAME_FIELD = 'trainer-device-name';

function OwnDevice({ name, log, children }: { name: string; log: DeviceLog; children: ComponentChildren }) {
  const [draft, setDraft] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);
  const field = useRef<HTMLInputElement>(null);
  const button = useRef<HTMLSpanElement>(null);
  const editing = draft !== null, was = useRef(false);
  useLayoutEffect(() => {
    if (editing) field.current?.select();
    else if (was.current) button.current?.querySelector('button')?.focus();
    was.current = editing;
  }, [editing]);
  const close = () => { setDraft(null); setFailed(false); };
  const save = () => {
    const next = draft!.trim();
    if (!next || next === name) return close();
    log.rename(next).then(close, () => setFailed(true));
  };

  if (!editing) return <li class="OwnDevice">
    <span>{name}<span class="TrainerList__state">{syncText.thisDevice}</span>{children}</span>
    <span ref={button}><Button onClick={() => setDraft(name)}>{syncText.rename}</Button></span>
  </li>;
  return <li class="OwnDevice OwnDevice--open">
    <form onSubmit={event => { event.preventDefault(); save(); }} onKeyDown={event => {
      // Escape ends the renaming and does not also leave the page.
      if (event.key === 'Escape') { event.preventDefault(); close(); }
    }}>
      <label for={NAME_FIELD}>{syncText.renameLabel}</label>
      <input ref={field} id={NAME_FIELD} type="text" maxLength={64} value={draft} onInput={event => setDraft(event.currentTarget.value)} />
      <Button onClick={save}>{syncText.save}</Button>
      <Button onClick={close}>{syncText.cancel}</Button>
      {failed ? <p role="alert">{syncText.renameFailed}</p> : null}
    </form>
  </li>;
}

function Folder({ view, sync, now }: { view: SyncView; sync: SyncSetup; now: number }) {
  const [wrote, setWrote] = useState<boolean | null>(null);
  const { pass, busy } = view;
  const answers = sync.log.lines().filter(({ type, v }) => type === 'answer' && v === 1).length;
  const writing = busy === 'writing';
  return <Section id="folder" title={syncText.folder}>
    <ul class="TrainerList TrainerSync__facts">
      {pass?.label ? <li><span>{syncText.location}</span><span>{pass.label}</span></li> : null}
      <li><span>{syncText.lastPass}</span><span>{pass?.passedAt ? when(pass.passedAt, now) : syncText.neverPassed}</span></li>
      <li><span>{syncText.counted}</span><span>{answersOf(answers)}</span></li>
    </ul>
    <div class="TrainerSync__act">
      <Button busy={!!busy} onClick={() => { setWrote(null); void sync.writeEverything().then(setWrote); }}>{writing ? syncText.writingAll : syncText.writeAll}</Button>
      <p role="status">{wrote === null ? syncText.writeAllText : wrote ? syncText.wroteAll : syncText.notAllWritten}</p>
    </div>
    <div class="TrainerSync__act">
      <Button busy={!!busy} onClick={() => { void sync.stop(); }}>{syncText.stop}</Button>
      <p>{syncText.stopText}</p>
    </div>
  </Section>;
}
