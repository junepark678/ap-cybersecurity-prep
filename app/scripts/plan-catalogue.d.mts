// Types for plan-catalogue.mjs (a Node script the build runs directly).
export interface CompiledPlanEntry {
  id: string; title: string; directory: string; hash: string; manifestHash: string; profile: string; sections: number;
  program_title?: string; edition_title?: string; number?: number;
}
export interface PlanDisplay {
  programs: Record<string, { title?: string; editions: Record<string, string> }>;
  forms: Record<string, { number?: number }>;
}
export const FIXTURE_PLANS: string[];
export const FIXTURE_DISPLAY: string;
export function planDisplay(value: unknown): PlanDisplay;
export function readPlanDisplay(file: string): Promise<PlanDisplay>;
export function readCompiledPlan(directory: string, relative: string, display?: PlanDisplay): Promise<CompiledPlanEntry>;
export function planCatalogue<T extends { id: string; profile: string; number?: number }>(entries: T[], options: { release: boolean; developmentProfiles: readonly string[] }): { listed: T[]; dropped: T[] };
export function scriptJson(value: unknown): string;
export function catalogueScript(catalogue: unknown, plans: readonly unknown[]): string;
