// Runs in the shell's isolated WebKit content world (ADR 0002 section 3).
(() => {
  if (window !== window.top || location.href !== 'tauri://localhost/') return;
  const root = document.getElementById('app');
  const channel = window.webkit?.messageHandlers?.markingStatus;
  if (!root || !channel) return;

  const selector = 'section.PlanResults > p[role="status"][data-figure="saving"]';
  let status = null;
  let previous = '';
  function publish() {
    // A colon marks a mounted results status, including when its text is empty.
    const message = status ? `:${status.dataset.saveError || status.textContent.trim()}` : '';
    if (message === previous) return;
    previous = message;
    channel.postMessage(message);
  }
  const textChanges = new MutationObserver(() => {
    if (status?.isConnected) publish();
  });
  function findStatus() {
    const found = root.querySelector(selector);
    if (found === status) return;
    textChanges.disconnect();
    status = found;
    if (status) {
      // The native label takes over this one status, including its visible text.
      status.hidden = true;
      textChanges.observe(status, {
        childList: true, characterData: true, subtree: true, attributeFilter: ['data-save-error'],
      });
    }
    publish();
  }

  // Watch the app tree for the status element to mount or leave. Only the
  // status itself is observed for text changes.
  new MutationObserver(findStatus).observe(root, { childList: true, subtree: true });
  findStatus();
})();
