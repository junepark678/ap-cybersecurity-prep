/** The words of the calculator's panel in the exam frame and beside a practice question (#350, #719). Its rows' words are in `calculator-workspace.ts`. */
export const calculatorText = {
  calculator: 'Calculator',
  closeCalculator: 'Close calculator',
  // Docked at the right until it is moved or resized, then floating.
  movePanel: 'Move calculator',
  resizePanel: 'Resize calculator',
  dockPanel: 'Dock calculator at the right',
  moveHint: 'Arrow keys move the calculator; Shift with an arrow key moves it farther. Its title bar can also be dragged.',
  resizeHint: 'Arrow keys make the calculator wider, narrower, taller or shorter; Shift takes larger steps. Its corner and edges can also be dragged.'
} as const;

export type CalculatorTextKey = keyof typeof calculatorText;

export function ct(id: CalculatorTextKey, values: Record<string, string | number> = {}): string {
  return calculatorText[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}
