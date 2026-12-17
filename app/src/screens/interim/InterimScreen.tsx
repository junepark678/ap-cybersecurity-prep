import type { ComponentChildren } from 'preact';
import { Pill } from '../../components';
import type { Command, Phase } from '../../engine';
import { text } from '../../text/catalogue';
import './Interim.css';

/**
 * The forward step a stand-in offers so a sitting stays operable end to end before its screen exists: Start on the
 * Section I intro (T05), Skip Break or Resume Testing Now on the break (T14, T15), and the way home from completion or
 * results (T17). Every other phase has none. Each later screen replaces its stand-in in the shell's phase switch.
 */
export function interimStep(phase: Phase): { label: string; command: Command } | null {
  switch (phase.kind) {
    case 'sectionIntro': return { label: text.interimStart, command: { type: 'beginSection' } };
    case 'break': return phase.ended ? { label: text.interimResumeTesting, command: { type: 'resumeAfterBreak' } }
      : { label: text.interimSkipBreak, command: { type: 'skipBreak' } };
    case 'finished': case 'results': return { label: text.interimHome, command: { type: 'exitToHome' } };
    default: return null;
  }
}

/**
 * A plain placeholder for a phase of the sitting whose screen belongs to a later issue (the Section I intro, Section
 * II, breaks, completion and results). It names no exam content and keeps no state; `notice` carries the read-only
 * notice of a superseded window.
 */
export function InterimScreen({ phase, onCommand, notice }: { phase: Phase; onCommand: (command: Command) => void; notice?: ComponentChildren }) {
  const step = interimStep(phase);
  return <main class="Interim" data-phase={phase.kind}>
    {notice}
    <p class="Interim__text">{text.screenPending}</p>
    {step ? <Pill variant="primary" size="nav" onClick={() => onCommand(step.command)}>{step.label}</Pill> : null}
  </main>;
}
