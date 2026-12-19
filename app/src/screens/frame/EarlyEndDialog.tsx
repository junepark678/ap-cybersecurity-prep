import { useState } from 'preact/hooks';
import { Checkbox, Dialog, Pill, TextButton } from '../../components';
import { text } from '../../text/catalogue';
import type { EarlyEndModel } from './break-model';

/**
 * The early-end confirmation (S5; R10, DEC-25, UI-DLG-07, UI-DLG-09, UI-DLG-12, UI-DLG-14), opened by Next on the
 * review page. It follows the move-on pattern: our red warning icon beside the title, the body paragraphs before the
 * acknowledgment, then Return to section as a blue link and End Section as the primary pill, disabled until the box is
 * checked. Each opening starts unchecked because the dialog mounts afresh. Return to section, Close and Escape cancel
 * and give focus back to Next; End Section asks the engine to end the section, which locks it and starts the break
 * (Section I) or ends the exam (Section II).
 */
export function EarlyEndDialog({ model, onCancel, onConfirm }: { model: EarlyEndModel; onCancel: () => void; onConfirm: () => void }) {
  const [checked, setChecked] = useState(false);
  return <Dialog title={model.title} closeLabel={text.close} icon="warning" onClose={onCancel} actions={<>
    <TextButton variant="link" onClick={onCancel}>{text.returnToSection}</TextButton>
    <Pill variant="primary" size="nav" disabled={!checked} onClick={onConfirm}>{text.endSection}</Pill>
  </>}>
    <p>{model.body}</p>
    <p>{model.lock}</p>
    <Checkbox checked={checked} onChange={setChecked}>{model.acknowledgment}</Checkbox>
  </Dialog>;
}
