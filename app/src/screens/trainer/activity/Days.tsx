import { useState } from 'preact/hooks';
import { numbersText } from '../../../text/trainer-progress';
import { skillsText } from '../../../text/trainer-skills';
import { Button } from '../layout';
import type { History } from '../skills/history';
import { activityWeeks } from './activity';
import './Days.css';

const COLUMN = 'col';
const GROUP = 'rowgroup';
const ROW = 'row';

/** What was done on each of the last days: the last part of Progress. */
export function Days({ history, now }: { history: History; now: number }) {
  const all = activityWeeks(history, now);
  // A new learner's empty weeks before the first day say nothing.
  const weeks = all.slice(0, all.reduce((last, week, k) => week.days.some(({ questions, minutes }) => questions || minutes) ? k + 1 : last, 1));
  const days = weeks.flatMap(week => week.days);
  const most = Math.max(1, ...days.map(({ questions }) => questions));
  return <section class="Days" aria-labelledby="numbers-days">
    <h2 id="numbers-days">{numbersText.days}</h2>
    {days.some(({ questions, minutes }) => questions || minutes) ? <table class="ActivityTable">
      <thead><tr><th scope={COLUMN}>{skillsText.day}</th><th scope={COLUMN}>{skillsText.questions}</th><th scope={COLUMN}>{skillsText.minutes}</th></tr></thead>
      {weeks.map(week => <tbody key={week.start}>
        <tr><th scope={GROUP} colSpan={3} class="ActivityTable__week">{week.name}</th></tr>
        {week.days.map(({ day, name, questions, minutes }) => <tr key={day}>
          <th scope={ROW}>{name}</th>
          <td>{questions ? <span class="ActivityBar" style={{ '--part': String(questions / most) }}><span>{questions}</span></span> : null}</td>
          <td>{minutes || null}</td>
        </tr>)}
      </tbody>)}
    </table> : <p>{skillsText.activityEmpty}</p>}
  </section>;
}

/** Saves the log as a file. Only where there are files to save, so not on the phone. */
export function Export({ onExport }: { onExport: () => void }) {
  const [sent, setSent] = useState(false);
  return <section class="ActivityExport" aria-labelledby="activity-export">
    <h2 id="activity-export">{skillsText.exportTitle}</h2>
    <p>{skillsText.exportAbout}</p>
    <Button onClick={() => { onExport(); setSent(true); }}>{skillsText.exportAction}</Button>
    <p role="status">{sent ? skillsText.exportSent : null}</p>
  </section>;
}
