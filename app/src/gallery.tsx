import { render } from 'preact';
import './styles/index.css';
import './gallery/gallery.css';
import { Gallery } from './gallery/Gallery';
import { galleryText } from './text/gallery';

// The development-only primitive gallery (#73): dist/gallery.html. A release build neither builds nor copies it.
document.title = galleryText.windowTitle;
render(<Gallery />, document.getElementById('gallery')!);
