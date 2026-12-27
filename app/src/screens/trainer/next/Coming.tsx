/** What comes, beside the button that goes on: the skill, and in small why, or that it is something to read. The button's name says it too. */
export const Coming = ({ skill, why }: { skill: string; why: string }) => <p class="Coming" aria-hidden="true">
  <span>{skill}</span>{' '}
  {why ? <span class="Coming__why">{why}</span> : null}
</p>;
