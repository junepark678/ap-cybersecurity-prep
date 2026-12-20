import { render } from 'preact';
import './styles/index.css';
import { Root } from './shell/root';
import { text } from './text/catalogue';
import './styles/app.css';

// Keep navigation and reload actions out of the exam. The editor owns its menu (#93).
document.addEventListener('contextmenu', event => {
  if (!(event.target instanceof Element && event.target.closest('[data-native-context-menu="true"]'))) {
    event.preventDefault();
  }
}, true);

document.title = text.windowTitle;
render(<Root catalogue={window.APCY_DATA?.catalog} planCatalogue={window.APCY_DATA?.planCatalogue} />, document.getElementById('app')!);
