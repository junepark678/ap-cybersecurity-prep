// Calls one native command, so that a boot proves the bridge works.
const status = document.getElementById('native');
window.__TAURI_INTERNALS__.invoke('shell_info').then(
  info => { status.textContent = `Native shell: ${info}`; },
  error => { status.textContent = `Native shell failed: ${error}`; },
);
