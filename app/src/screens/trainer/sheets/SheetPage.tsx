import type { ComponentChildren } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { fill, programNames } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import { skillsText } from '../../../text/trainer-skills';
import type { ChecksNow } from '../../../trainer/focus';
import type { TrainerIndex, TrainerSheet } from '../../../trainer/types';
import { Button } from '../layout';
import { NoSheet, SheetBody } from './SheetBody';
import type { OpenSheet } from './memory';
import { MoreExamples } from './MoreExamples';
import { SubPage } from '../skills/SubPage';
import { useSheet, type ReadPack } from './view';

export interface SheetPageProps {
  skill: string;
  /** The trap to show. The sheet was then opened from a question, and only leads back to it. */
  trap?: string;
  index: TrainerIndex;
  pack: ReadPack;
  kept: OpenSheet;
  clock: () => number;
  notice?: ComponentChildren;
  onBack: () => void;
  onRead: (sheet: TrainerSheet, ms: number) => Promise<unknown>;
  checks: (sheet: TrainerSheet, asOf: number) => ChecksNow;
  onChecks: (sheet: TrainerSheet) => void;
  onPractise: () => void;
}

/** One focus sheet, on a page of its own. */
export function SheetPage({ skill, trap, index, pack, kept, clock, notice, onBack, onRead, checks, onChecks, onPractise }: SheetPageProps) {
  const loaded = useSheet(index, pack, skill), { sheet } = loaded;
  const about = index.skills.find(({ id }) => id === skill);
  const listed = index.sheets.find(sheet => sheet.skill === skill);
  return <SubPage title={listed?.title ?? about?.title ?? ''} class={trap === undefined ? 'SheetPage' : 'SheetPage SheetPage--middle'} onBack={onBack} notice={notice}
    action={trap === undefined ? <Button variant="primary" onClick={onPractise}>{skillsText.practise}</Button>
      : <Button variant="primary" onClick={onBack}>{sheetText.toQuestion}</Button>}>
    {about && listed ? <p class="SheetPage__about">{fill(sheetText.about, { group: about.group_title, program: programNames[about.program], minutes: listed.minutes })}</p> : null}
    {sheet ? <SheetBody sheet={sheet} kept={kept} clock={clock} trap={trap} onRead={trap === undefined ? ms => onRead(sheet, ms) : undefined}
      after={trap === undefined ? <MoreExamples sheet={sheet} kept={kept} /> : null}>
      {trap === undefined ? <Checks now={asOf => checks(sheet, asOf)} clock={clock} onChecks={() => onChecks(sheet)} /> : null}
    </SheetBody> : <NoSheet {...loaded} />}
  </SubPage>;
}

const timeOnly = new Intl.DateTimeFormat(undefined, { timeStyle: 'short' });
const MINUTE = 60_000;

/** The quick checks that can be asked now. Once all are answered it says when they are back, and there they are. */
function Checks({ now, clock, onChecks }: { now: (asOf: number) => ChecksNow; clock: () => number; onChecks: () => void }) {
  const [asOf, setAsOf] = useState(clock);
  const { steps: { length: count }, backAt } = now(asOf);
  useEffect(() => {
    if (backAt === null) return undefined;
    const timer = setTimeout(() => setAsOf(clock()), Math.max(0, backAt - clock()));
    return () => clearTimeout(timer);
  }, [backAt, asOf]);
  if (!count && backAt === null) return null;
  return <section class="Sheet__checks" aria-labelledby="sheet-checks">
    <h2 id="sheet-checks">{sheetText.checks}</h2>
    {count ? <>
      <p>{sheetText.checksAbout}</p>
      <Button onClick={onChecks}>{count > 1 ? fill(sheetText.answerChecks, { count }) : sheetText.answerCheck}</Button>
    </> : <p>{fill(sheetText.checksDone, { time: timeOnly.format(Math.ceil(backAt! / MINUTE) * MINUTE) })}</p>}
  </section>;
}
