import type { Ref } from 'preact';
import { Icon } from '../../../components';
import { fill } from '../../../text/trainer';
import { nextText } from '../../../text/trainer-next';
import './Next.css';

/** The switch, the same on Start and over a question. */
export function NextSwitch({ on, switchRef, about, onChange }: { on: boolean; about?: string; switchRef?: Ref<HTMLInputElement>; onChange: (on: boolean) => void }) {
  return <label class="NextSwitch">
    <span>{nextText.name}</span>
    <input ref={switchRef} type="checkbox" role="switch" class="Switch" aria-describedby={about} checked={on} onChange={event => onChange(event.currentTarget.checked)} />
  </label>;
}

/** What is practised, which opens the page that changes it. */
export function ChoiceButton({ words, onOpen }: { words: string; onOpen: () => void }) {
  return <button type="button" class="ChoiceButton" aria-label={fill(nextText.choose, { choice: words })} onClick={onOpen}>
    <span>{words}</span><Icon icon="chevron-down" />
  </button>;
}
