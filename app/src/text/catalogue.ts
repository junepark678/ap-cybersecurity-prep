export const text = {
  title: 'Practice Exam',
  heading: 'Available practice exams',
  loading: 'Loading exam catalogue…',
  loadError: 'The exam catalogue could not be loaded.',
  questionCount: '{count} questions',
  fixtureNote: 'Development fixtures',
  schemaVersion: 'Unsupported schema version {version}; expected 1.'
} as const;

export function t<K extends keyof typeof text>(id: K, values: Record<string, string | number> = {}): string {
  return text[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}
