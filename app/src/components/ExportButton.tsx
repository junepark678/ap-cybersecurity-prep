import { useState } from 'preact/hooks';
import { t, text } from '../text/catalogue';
import { Dialog } from './Dialog';
import { Pill } from './Pill';
import { TextButton } from './TextButton';

/** The description and download are prepared together, from one snapshot. */
export interface AttemptFile {
  id: string;
  examId: string;
  form: string;
  name: string;
  copy?: number;
  download(): void;
}

/** Results can still be changing. Capture its latest judgment when Export opens the dialog. */
export type ExportSource = AttemptFile | { id: string; prepare(): AttemptFile | undefined };

/** Keep the selected file fixed while a different window updates the list. */
export function ExportButton({ file, label, onOpen }: { file: ExportSource; label?: string; onOpen?: () => void }) {
  const { trigger, dialog } = useExportConfirmation(file, label, onOpen);
  return <>{trigger}{dialog}</>;
}

/** The dialog can outlive the warning that offered the export. */
export function useExportConfirmation(file?: ExportSource, label?: string, onOpen?: () => void) {
  const [selected, select] = useState<AttemptFile | null>(null);
  const action = file && 'copy' in file && file.copy ? t('exportCopy', { number: file.copy, name: file.name, form: file.form }) : text.exportAttempt;
  const trigger = file ? <TextButton variant="link" aria-label={label ?? t('copyAction', { action, id: file.id })}
      onClick={() => {
        const snapshot = 'prepare' in file ? file.prepare() : file;
        if (!snapshot) return;
        onOpen?.();
        select(snapshot);
      }}>{action}</TextButton> : null;
  const dialog = selected ? <Dialog title={text.exportTitle} closeLabel={text.close} onClose={() => select(null)} actions={<>
      <Pill variant="secondary" size="nav" onClick={() => select(null)}>{text.cancel}</Pill>
      <Pill variant="primary" size="nav" onClick={() => { selected.download(); select(null); }}>{text.exportAttempt}</Pill>
    </>}>
      <p>{t('attemptWhich', { form: selected.form, name: selected.name, id: selected.id })}</p>
      {selected.copy ? <p>{t('unsavedCopy', { number: selected.copy })}</p> : null}
      <p>{text.exportPrivacy}</p>
      <p>{text.exportWhere}</p>
    </Dialog> : null;
  return { trigger, dialog };
}
