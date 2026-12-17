import { useEffect, useRef, useState } from 'preact/hooks';
import { Pill } from '../../components';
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
  const region = document.querySelector<HTMLElement>('.ExamFrame__content, .SectionIntro, .BreakScreen, .Interim');
  if (!region) return;
  if (!region.hasAttribute('tabindex')) region.setAttribute('tabindex', '-1');
  region.focus();
}

/**
 * The notice of a window that lost its attempt to another writer (B0.6, ADR 0001 section 11): the sitting stays on
 * screen, read-only, until the student chooses Continue here, which has the storage binding claim the newest record
 * and clear the flag. A refused claim leaves the window read-only and says so.
 *
 * Focus: when the notice appears, focus moves to Continue here, the one thing this window can still do, so a
 * keyboard or screen-reader user is not left on a control that silently does nothing. After a successful claim the
 * notice unmounts and focus returns to where the student was, or to the screen's content (`returnFocus`).
 */
export function ReadOnlyNotice({ onContinue }: { onContinue: () => boolean }) {
  const [failed, setFailed] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  const previous = useRef<Element | null>(null);
  const claimed = useRef(false);
  useEffect(() => {
    previous.current = document.activeElement;
    button.current?.focus();
    return () => {
      // Runs as the notice leaves: only a successful claim removes it while the sitting stays on screen. The
      // restored screen finishes drawing first, since the claim may have moved the sitting to another question.
      const target = previous.current;
      if (claimed.current) queueMicrotask(() => returnFocus(target));
    };
  }, []);
  return <div class="ReadOnlyNotice" role="alert">
    <p class="ReadOnlyNotice__text">{failed ? text.continueFailed : text.readOnlyNotice}</p>
    <Pill variant="attention" size="nav" buttonRef={button} onClick={() => {
      const ok = onContinue();
      claimed.current = ok;
      setFailed(!ok);
    }}>{text.continueHere}</Pill>
  </div>;
}
