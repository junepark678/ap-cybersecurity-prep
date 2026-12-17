import { expect, type Locator, type Page } from '@playwright/test';
import { appendFileSync, mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

type Requirement = { value: number | string; tolerance: number; unit?: string };
const e2eRoot = __dirname;
const requirementsRoot = resolve(process.env.APCY_REQUIREMENTS_DIR ?? resolve(e2eRoot, '../../specs/ui'));
const decisionsPath = join(requirementsRoot, 'decisions.md');
const yamlFiles = (): string[] => {
  try { return readdirSync(requirementsRoot).filter(f => /^requirements-.*\.yaml$/.test(f)).map(f => join(requirementsRoot, f)); }
  catch { return []; }
};

export function readRequirement(id: string): Requirement {
  const files = yamlFiles();
  let decisions = '';
  try { decisions = readFileSync(decisionsPath, 'utf8'); } catch { /* decisions may be introduced with the certified UI specs */ }
  for (const file of files) {
    const source = readFileSync(file, 'utf8');
    const lines = source.split(/\r?\n/);
    const index = lines.findIndex(line => new RegExp(`^\\s*(?:-\\s*)?id:\\s*['"]?${id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}['"]?\\s*$`).test(line));
    if (index < 0) continue;
    const block = lines.slice(index, index + 12).join('\n');
    const decisionBlock = decisions.split(/(?=^#{1,4}\s|^-\s|^\*\*Requirement)/m).find(part => part.includes(id)) ?? '';
    const valueMatch = block.match(/(?:value|expected):\s*([\d.]+|['"][^'"]+['"])/)
      ?? decisionBlock.match(/(?:value|expected):\s*([\d.]+)/i);
    const toleranceMatch = block.match(/tolerance:\s*([\d.]+)/)
      ?? decisionBlock.match(/tolerance:\s*([\d.]+)/i);
    if (valueMatch && toleranceMatch) return { value: Number(valueMatch[1]), tolerance: Number(toleranceMatch[1]) };
  }
  throw new Error(`Requirement ${id} not found with value and tolerance in specs/ui/requirements-*.yaml`);
}

function recordCoverage(id: string) {
  const path = join(process.env.APCY_E2E_OUT ?? '/tmp/apcy-e2e', 'requirement-coverage-assertions.txt');
  mkdirSync(resolve(path, '..'), { recursive: true });
  appendFileSync(path, `${id}\n`);
}

export async function expectBox(locator: Locator, requirementId: string) {
  const req = readRequirement(requirementId);
  const box = await locator.boundingBox();
  expect(box, `Requirement ${requirementId}: element has a measurable box`).not.toBeNull();
  recordCoverage(requirementId);
  const expected = req.value as number;
  expect(Math.abs(box!.width - expected), `Requirement ${requirementId}: width ${box!.width} within ${req.tolerance} of ${expected}`).toBeLessThanOrEqual(req.tolerance);
}

export async function expectStyle(locator: Locator, property: string, requirementId: string) {
  const req = readRequirement(requirementId);
  const actual = await locator.evaluate((el, prop) => getComputedStyle(el).getPropertyValue(prop), property);
  recordCoverage(requirementId);
  if (typeof req.value === 'number') {
    const n = Number.parseFloat(actual);
    expect(Math.abs(n - req.value), `Requirement ${requirementId}: ${property}=${actual} within ${req.tolerance} of ${req.value}`).toBeLessThanOrEqual(req.tolerance);
  } else expect(actual, `Requirement ${requirementId}: ${property}`).toBe(req.value);
}

export async function shot(page: Page, name: string) {
  const path = join(process.env.APCY_E2E_OUT ?? '/tmp/apcy-e2e', 'screenshots', `${name}.png`);
  const { mkdirSync } = await import('node:fs');
  mkdirSync(resolve(path, '..'), { recursive: true });
  await page.screenshot({ path, fullPage: true });
  return path;
}

export async function advanceExamClock(page: Page, milliseconds = 80 * 60_000) {
  await page.clock.fastForward(milliseconds);
}
