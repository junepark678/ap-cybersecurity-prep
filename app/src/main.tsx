import { render } from 'preact';
import { App } from './shell/app';
import { text } from './text/catalogue';
import './styles/app.css';

document.title = text.windowTitle;
render(<App catalogue={window.APCY_DATA?.catalog} />, document.getElementById('app')!);
