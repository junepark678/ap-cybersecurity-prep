import type { ComponentProps } from 'preact';
import { Icon } from '../../../components';
import { classes } from '../../../components/state';
import { skillsText } from '../../../text/trainer-skills';
import { Page } from '../layout';
import { Corners } from '../layout/corners';

/** A page opened from another one. The way back is before its heading at every width, in the place of Home. */
export function SubPage({ onBack, class: extra, ...page }: ComponentProps<typeof Page> & { onBack: () => void }) {
  const back = <button type="button" class="TrainerCorner TrainerCorner--here" aria-label={skillsText.back} onClick={onBack}><Icon icon="chevron-left" /></button>;
  return <Corners.Provider value={{ home: back }}><Page {...page} class={classes('TrainerSub', extra)} /></Corners.Provider>;
}
