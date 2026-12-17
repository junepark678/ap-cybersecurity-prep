import { render } from 'preact';
import '../styles/index.css';
import './block-gallery.css';
import { BlockGallery } from './BlockGallery';
import { blockGalleryText } from '../text/block-gallery';

// The development-only content-block gallery (#77): dist/gallery-blocks.html. A release build neither builds nor copies it.
document.title = blockGalleryText.windowTitle;
render(<BlockGallery catalogue={window.APCY_DATA?.catalog} />, document.getElementById('gallery')!);
