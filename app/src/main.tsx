import { render } from 'preact';
import './styles/index.css';
import { Root } from './shell/root';
import { text } from './text/catalogue';
import './styles/app.css';

document.title = text.windowTitle;
render(<Root catalogue={window.APCY_DATA?.catalog} />, document.getElementById('app')!);
