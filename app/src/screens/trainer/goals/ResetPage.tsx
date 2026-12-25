import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Dialog, Icon } from '../../../components';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { TrainerIndex } from '../../../trainer/types';
import { Button, Notice } from '../layout';
import type { History } from '../skills/history';
import { SubPage } from '../skills/SubPage';
import { standing, standingWords, total, type Standing } from './reset';

/** Reset: what would stop counting, one question, and what then did. `prepare` gives the way to save one
 * reset, which may be tried again and still is one record. */
export function ResetPage({ index, history, prepare, onBack }: {
  index: TrainerIndex; history: History; prepare(scope: string): () => Promise<unknown>; onBack(): void;
}) {
  const [asking, setAsking] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);
  const [failed, setFailed] = useState<{ retry: () => void } | null>(null);
  const parts = standing(history), all = total(parts.values());
  const known = index.skills.filter(({ id }) => parts.has(id));
  const none: Standing = { answers: 0, mocks: 0 };
  const programs = new Set(known.map(({ program }) => program));

  // The row that opened the question goes away with its answers, so focus goes to the heading. The words are read from the status line.
  const root = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => { if (done) root.current?.closest('.TrainerPage')?.querySelector('h1')?.focus({ preventScroll: true }); }, [done]);

  const about = asking === null || asking === 'all' ? all : parts.get(asking) ?? none;
  const name = known.find(({ id }) => id === asking)?.title ?? '';
  function save(append: () => Promise<unknown>, words: string) {
    setDone(null);
    setFailed(null);
    append().then(() => setDone(words), () => setFailed({ retry: () => save(append, words) }));
  }
  function confirm() {
    setAsking(null);
    save(prepare(asking!), fill(about.answers + about.mocks === 1 ? goalsText.resetDoneOne : goalsText.resetDone, { what: standingWords(about) }));
  }

  return <SubPage title={goalsText.reset} class="GoalsPage" onBack={onBack}
    notice={failed ? <Notice action={trainerText.tryAgain} onAction={failed.retry}>{goalsText.resetFailed}</Notice> : null}>
    <span ref={root} hidden />
    <p role="status" class="GoalsPage__done">{done}</p>
    {all.answers + all.mocks ? <>
      <div class="GoalsPage__about">
        <p>{goalsText.resetLead}</p>
        <p class="GoalsPage__quiet">{goalsText.resetKeeps}{all.mocks ? ` ${goalsText.resetMocks}` : ''}</p>
      </div>
      <section aria-labelledby="reset-all">
        <h2 id="reset-all">{goalsText.everything}</h2>
        <p class="GoalsPage__quiet">{standingWords(all)}</p>
        <div class="GoalsPage__buttons"><Button onClick={() => setAsking('all')}>{goalsText.resetAll}</Button></div>
      </section>
      {known.length ? <section aria-labelledby="reset-one">
        <h2 id="reset-one">{goalsText.oneSkill}</h2>
        <ul class="TrainerList">{known.map(({ id, title, program }) => <li key={id} class="SettingsRow"><button type="button" class="ResetRow" onClick={() => setAsking(id)}>
          <span>{title}{programs.size > 1 ? <span class="GoalsPage__program">{programNames[program]}</span> : null}</span>
          <span class="TrainerList__state">{standingWords(parts.get(id)!)}</span>
          <Icon icon="chevron-right" />
        </button></li>)}</ul>
      </section> : null}
    </> : <p>{goalsText.resetNone}</p>}
    {asking === null ? null : <Dialog class="TrainerAsk ResetAsk" title={asking === 'all' ? goalsText.resetAskAll : fill(goalsText.resetAsk, { skill: name })}
      closeLabel={goalsText.resetNo} onClose={() => setAsking(null)}
      actions={<><Button onClick={confirm}>{goalsText.resetYes}</Button><Button focusFirst onClick={() => setAsking(null)}>{goalsText.resetNo}</Button></>}>
      <p>{fill(asking === 'all' ? goalsText.resetWill : goalsText.resetWillSkill, { what: standingWords(about) })}</p>
      <p>{goalsText.resetKeeps}{about.mocks ? ` ${goalsText.resetMocks}` : ''}</p>
    </Dialog>}
  </SubPage>;
}
