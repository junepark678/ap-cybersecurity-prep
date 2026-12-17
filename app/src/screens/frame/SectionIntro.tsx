import type { ComponentChildren } from 'preact';
import type { ContentBlock } from '../../content/types';
import { Pill } from '../../components';
import { Blocks } from '../../render';
import { text } from '../../text/catalogue';
import { directionsScope, type IntroModel } from './directions';
import './Directions.css';

const INTRO_TITLE = 'section-intro-title';

/**
 * The untimed Section I intro (S2, DEC-20, UI-DIR-06): shown once after Begin, before question 1. A 664 px column on
 * the white page holds the section title, its full time, the package's directions and Start. The section clock is
 * frozen in the engine until Start sends `beginSection`, which opens question 1 (S3) and starts it.
 */
export function SectionIntro({ model, onStart }: { model: IntroModel; onStart: () => void }) {
  return <main class="SectionIntro" aria-labelledby={INTRO_TITLE}>
    <div class="SectionIntro__column">
      <h1 class="SectionIntro__title" id={INTRO_TITLE}>{model.title}</h1>
      <p class="SectionIntro__time">{model.time}</p>
      <Blocks blocks={model.directions} scope={directionsScope('intro', model.section)} exam={model.exam} variant="directions" class="Directions__blocks" />
      {model.timed && <p class="SectionIntro__note">{text.introClockNote}</p>}
      <div class="SectionIntro__actions">
        <Pill variant="primary" size="nav" onClick={onStart}>{text.introStart}</Pill>
      </div>
    </div>
  </main>;
}

/**
 * The brief directions lead above part A on the Section II working screen (S8, DEC-20). Section II has no intro
 * screen: Skip Break and Resume Testing Now open S8 at once (R17, DEC-26), so the lead repeats the first block of the
 * section's directions and points to the panel for the rest. Part A follows it (B3.4 draws the parts).
 */
export function DirectionsLead({ exam, blocks, children }: { exam: string; blocks: readonly ContentBlock[]; children?: ComponentChildren }) {
  return <div class="DirectionsLead">
    <section aria-label={text.directions}>
      <Blocks blocks={blocks.slice(0, 1)} scope={directionsScope('lead', 'II')} exam={exam} variant="directions" class="Directions__blocks" />
      <p class="DirectionsLead__hint">{text.leadHint}</p>
    </section>
    {children}
  </div>;
}
