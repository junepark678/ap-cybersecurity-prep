import { Icon } from '../../../components';
import { skillsText } from '../../../text/trainer-skills';

/** Right or wrong: an icon, a word and a colour. */
export const Verdict = ({ ok }: { ok: boolean }) => <span class={ok ? 'Verdict Verdict--right' : 'Verdict Verdict--wrong'}>
  <Icon icon={ok ? 'check' : 'close'} />{ok ? skillsText.right : skillsText.wrong}
</span>;
