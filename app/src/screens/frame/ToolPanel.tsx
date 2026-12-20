import { Popover, TextButton } from '../../components';
import { t, text } from '../../text/catalogue';
import type { FrameTool } from './model';

const MODES = { scientific: text.calculatorScientific, graphing: text.calculatorGraphing, switchable: text.calculatorSwitchable } as const;

/** The words for a calculator mode the policy allows ("graphing", "scientific or graphing"). */
export const calculatorMode = (mode: Extract<FrameTool, { id: 'calculator' }>['mode']) => MODES[mode];

/**
 * The panel under a policy tool (#341). The active part's policy decides which tools the header shows (ADR 0003
 * section 5); the tools themselves belong to later issues, so the panel says what the part allows and that the tool
 * is not in this build. It never reaches the network or another app. Close, Escape or the tool button dismisses it.
 */
export function ToolPanel({ tool, section, onClose }: { tool: FrameTool; section: string; onClose: () => void }) {
  const name = tool.id === 'calculator' ? text.toolCalculator : text.toolReference;
  return <Popover placement="below" class="ToolPanel" label={t('toolPanel', { tool: name, section })} onDismiss={onClose}>
    <p class="ToolPanel__text">{tool.id === 'calculator'
      ? t('calculatorAllowed', { section, mode: calculatorMode(tool.mode) }) : t('referenceAllowed', { section })}</p>
    <div class="ToolPanel__actions"><TextButton variant="underlined" onClick={onClose}>{text.close}</TextButton></div>
  </Popover>;
}
