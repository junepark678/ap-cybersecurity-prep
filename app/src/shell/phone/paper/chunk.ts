// The chunk's own beginning: it gives the page what it holds (`slot.ts`).
import * as paper from './index';

(globalThis as { __apcyPaper?: unknown }).__apcyPaper = paper;
