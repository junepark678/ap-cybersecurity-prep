import type { CompiledPlanEntry } from './plan-catalogue.mjs';

export const RELEASE_PLAN_FORMS: readonly string[];
export function releasePlans(root: string): Promise<(CompiledPlanEntry & { sourceDirectory: string })[]>;
