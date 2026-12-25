import { useState } from 'preact/hooks';
import { skillsText } from '../../../text/trainer-skills';
import { Button } from '../layout';
import type { History } from '../skills/history';
import { SubPage } from '../skills/SubPage';
import { activityWeeks } from './activity';
import './Activity.css';

const COLUMN = 'col';
const GROUP = 'rowgroup';
const ROW = 'row';

/** What was done on each of the last days. `onExport` is given where the log can be saved as a file, so not on the phone. */
export function ActivityPage({ history, now, onBack, onExport }: { history: History; now: number; onBack: () => void; onExport?: () => void }) {
  const [sent, setSent] = useState(false);
  const weeks = activityWeeks(history, now);
  const days = weeks.flatMap(week => week.days);
  const most = Math.max(1, ...days.map(({ questions }) => questions));
  return <SubPage title={skillsText.activity} class="ActivityPage" onBack={onBack}>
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
    {onExport ? <section class="ActivityExport" aria-labelledby="activity-export">
      <h2 id="activity-export">{skillsText.exportTitle}</h2>
      <p>{skillsText.exportAbout}</p>
      <Button onClick={() => { onExport(); setSent(true); }}>{skillsText.exportAction}</Button>
      <p role="status">{sent ? skillsText.exportSent : null}</p>
    </section> : null}
  </SubPage>;
}
