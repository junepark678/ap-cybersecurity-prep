// The Trainer on its own: the Android build and the development page. #531 writes the real one.
import './styles/index.css';
import { mountTrainer } from './shell/trainer-host';

void mountTrainer(document.getElementById('app')!);
