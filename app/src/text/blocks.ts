// The words the content renderer itself says (#77): names a screen reader gives the parts that carry no visible words of
// their own. Apart from the catalogue, so that the Trainer, which draws content but none of the exam's screens, does not
// carry the exam's words.
export const blockText = {
  editHighlight: 'Edit highlight {order} “{quote}”',
  blockRowNumber: 'Row',
  blockTable: 'Table',
  blockCode: 'Code or terminal output',
  blockLog: 'Log',
  blockFigureUnavailable: 'Figure: {alt}'
} as const;

export const blockLine = (id: keyof typeof blockText, values: Record<string, string | number>): string =>
  blockText[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
