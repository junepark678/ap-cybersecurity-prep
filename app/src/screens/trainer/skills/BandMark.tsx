import { Icon } from '../../../components';
import type { Band } from '../../../trainer/types';

/** The shape of a band. Its word always stands beside it. */
export const BandMark = ({ band }: { band: Band }) => <Icon icon={`band-${band}`} class="BandMark" />;
