import { render } from 'preact';
import '../styles/index.css';
import './math-lab.css';
import { MathLab } from './MathLab';
import { mathLabText } from '../text/math-lab';

// The development-only formula lab (#342): dist/gallery-math.html. A release build neither builds nor copies it. The
// build writes the synthetic formula exam's catalogue entry to gallery-math/catalog.js, read here.
document.title = mathLabText.windowTitle;
render(<MathLab catalogue={window.APCY_DATA?.mathLab} />, document.getElementById('lab')!);
