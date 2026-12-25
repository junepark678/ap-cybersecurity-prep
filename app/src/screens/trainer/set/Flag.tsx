import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { trainerText } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import type { NewEvent, Pick } from '../../../trainer/types';
import { Button } from '../layout';

export type FlagRecord = Extract<NewEvent, { type: 'flag' }>;
const REASONS = ['wrong', 'unclear', 'hide'] as const;

/** Lets the learner say that a question is not one to ask again, and take it back. */
export function Flag({ pick, open, onOpen, onFlag }: { pick: Pick; open: boolean; onOpen: (open: boolean) => void; onFlag: (record: FlagRecord) => Promise<unknown> }) {
  const [state, setState] = useState<'none' | 'on' | 'failed'>('none');
  const last = useRef<FlagRecord | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const moved = useRef(false);

  // What had focus is gone after each step, so focus goes on to what took its place.
  useLayoutEffect(() => {
    if (moved.current) {
      box.current?.querySelector<HTMLElement>('[data-first]')?.focus();
      box.current?.scrollIntoView({ block: 'nearest' });
    }
    moved.current = true;
  }, [open, state]);

  function write(record: FlagRecord) {
    last.current = record;
    onFlag(record).then(() => { setState(record.on ? 'on' : 'none'); onOpen(false); }, () => { setState('failed'); onOpen(false); });
  }
  const reasonOf = (reason: FlagRecord['reason'], on: boolean): FlagRecord => ({ type: 'flag', item: pick.item, rev: pick.rev, reason, on });

  return <div class="TrainerFlag" ref={box} onKeyDown={event => {
    if (event.key !== 'Escape' || !open) return;
    event.preventDefault();
    onOpen(false);
  }}>
    {state !== 'none' ? <div class="TrainerFlag__state" role="status">
      <p tabIndex={-1} data-first>{state === 'on' ? setText.flagged : setText.flagFailed}</p>
      <Button onClick={() => write(state === 'on' ? reasonOf(last.current!.reason, false) : last.current!)}>{state === 'on' ? setText.flagUndo : trainerText.tryAgain}</Button>
    </div> : <>
      <button type="button" class="TrainerFlag__open" aria-expanded={open} data-first={open ? undefined : ''} onClick={() => onOpen(!open)}>
        <Icon icon="flag" />{setText.flag}
      </button>
      {open ? <div role="group" aria-label={setText.flagWhy}>
        <p>{setText.flagWhy}</p>
        {REASONS.map((reason, index) => <button key={reason} type="button" class="TrainerButton TrainerButton--quiet" data-first={index ? undefined : ''}
          onClick={() => write(reasonOf(reason, true))}>{setText.flagReasons[reason]}</button>)}
      </div> : null}
    </>}
  </div>;
}
