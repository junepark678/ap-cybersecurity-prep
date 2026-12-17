import { useState } from 'preact/hooks';
import { Pill } from '../../components';
import { text } from '../../text/catalogue';
import './ReadOnlyNotice.css';

/**
 * The notice of a window that lost its attempt to another writer (B0.6, ADR 0001 section 11): the sitting stays on
 * screen, read-only, until the student chooses Continue here, which has the storage binding claim the newest record
 * and clear the flag. A refused claim leaves the window read-only and says so.
 */
export function ReadOnlyNotice({ onContinue }: { onContinue: () => boolean }) {
  const [failed, setFailed] = useState(false);
  return <div class="ReadOnlyNotice" role="alert">
    <p class="ReadOnlyNotice__text">{failed ? text.continueFailed : text.readOnlyNotice}</p>
    <Pill variant="attention" size="nav" onClick={() => setFailed(!onContinue())}>{text.continueHere}</Pill>
  </div>;
}
