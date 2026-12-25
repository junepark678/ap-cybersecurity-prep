// The Trainer on its own: the Android build and the development page.
import './styles/index.css';
import { mountTrainer } from './shell/trainer-host';

mountTrainer(document.getElementById('app')!);
