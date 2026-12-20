import type { Module } from '../../content/generated/versioned-plan';
import type { QuestionPackage } from '../../engine';

/** A module's tools (ADR 0003 section 5): the calculator policy and its reset rule, and whether a reference exists. */
export type ModuleTools = Module['tools'];

/**
 * The tools of a legacy two-section package. It has no module plan; DEC-15 omits the calculator and the reference in
 * both of its sections, so both are off and nothing is reset.
 */
export const LEGACY_TOOLS: ModuleTools = Object.freeze({
  calculator: Object.freeze({ mode: 'off', onEnter: 'keep' }),
  reference: false
}) as ModuleTools;

/**
 * The tools of the part of the sitting that is open: what the frame offers (the Calculator tool only where the policy
 * is not `off`). Every package the sitting runs today is a legacy two-section package, the Cybersecurity exams
 * included, so this is `LEGACY_TOOLS`; when versioned plans run in the sitting (#339, #341), the active module's own
 * `tools` come back here instead, and the frame follows them without further change.
 */
export function activeTools(_questions: QuestionPackage): ModuleTools {
  return LEGACY_TOOLS;
}
