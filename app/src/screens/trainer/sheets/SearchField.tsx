const FIELD = { type: 'search', autoComplete: 'off', autoCapitalize: 'off', spellcheck: false, enterkeyhint: 'search' } as const;

/** Finds rows by their words. Escape empties it first, and only then leaves the page. */
export function SearchField({ id, label, value, onSearch }: { id: string; label: string; value: string; onSearch: (query: string) => void }) {
  return <div class="SheetSearch">
    <label for={id}>{label}</label>
    <input {...FIELD} id={id} value={value} onInput={event => onSearch(event.currentTarget.value)}
      onKeyDown={event => {
        if (event.key === 'Enter' && !event.isComposing) event.currentTarget.blur();
        if (event.key !== 'Escape' || !value) return;
        event.preventDefault();
        onSearch('');
      }} />
  </div>;
}
