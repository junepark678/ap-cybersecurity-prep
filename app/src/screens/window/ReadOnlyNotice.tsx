import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { ExportButton, Pill, type AttemptFile } from '../../components';
import { text } from '../../text/catalogue';
import './ReadOnlyNotice.css';

/**
 * Where focus goes once the window has its attempt back and the notice is gone: the control the student was on when
 * the attempt was taken, if the restored screen still has it, or else the screen's own content region (the frame's
 * content band, a stand-in's main), so focus never falls to the page body.
 */
function returnFocus(previous: Element | null) {
  if (previous instanceof HTMLElement && previous !== document.body && previous.isConnected && !previous.closest('.ReadOnlyNotice, [inert]')) {
    previous.focus();
    if (document.activeElement === previous) return;
  }
  const region = document.querySelector<HTMLElement>('.ExamFrame__content, .SectionIntro, .BreakScreen__heading, .Completion__heading, .Results__tabs [aria-selected="true"], .Interim');
  if (!region) return;
  if (!region.hasAttribute('tabindex')) region.setAttribute('tabindex', '-1');
  region.focus();
}

/**
 * The notice of a window that lost its attempt to another writer (B0.6, ADR 0001 section 11): the sitting stays on
 * screen, read-only, until the student chooses Continue here, which has the storage binding claim the newest record
 * and clear the flag. A refused claim leaves the window read-only and says so.
 *
 * Keep the focus target across the inert time-up frame. Restore it only after
 * the interactive destination has mounted, even if the phase changed.
 */
export function ReadOnlyNotice({ readOnly, transitioning, copies, onContinue }: {
  readOnly: boolean; transitioning?: boolean; copies: AttemptFile[]; onContinue: () => boolean;
}) {
  const [failed, setFailed] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  const previous = useRef<Element | null>(null);
  useLayoutEffect(() => {
    if (transitioning) return;
    if (readOnly) {
      previous.current ??= document.activeElement;
      button.current?.focus();
    } else if (previous.current) {
      returnFocus(previous.current);
      previous.current = null;
      setFailed(false);
    }
  }, [readOnly, transitioning]);
  if (!readOnly || transitioning) return null;
  return <div class="ReadOnlyNotice" role="alert">
    <div class="ReadOnlyNotice__text">
      <p>{failed ? text.continueFailed : text.readOnlyNotice}</p>
      {copies.map(file => <div key={`${file.id}:${file.copy}`}><ExportButton file={file} /></div>)}
    </div>
    <Pill variant="attention" size="nav" buttonRef={button} onClick={() => setFailed(!onContinue())}>{text.continueHere}</Pill>
  </div>;
}
