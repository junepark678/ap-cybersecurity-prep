import './styles/index.css';
import { mountTrainer } from './shell/trainer-host';

// The phone starts on the web view's own surface even before this script loads. The gallery uses the desktop theme.
if (!window.PhoneShell) document.documentElement.classList.remove('Phone');
mountTrainer(document.getElementById('app')!);
