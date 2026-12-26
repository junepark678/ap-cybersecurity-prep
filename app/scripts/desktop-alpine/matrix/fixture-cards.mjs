import { isDeepStrictEqual } from 'node:util';

const expectedCards = [
  ['fx-mini', 'Fixture exam, mini'],
  ['fx-full', 'Fixture exam, full'],
  // The fixture plans of the program that Home opens on (FIXTURE_PLANS in plan-catalogue.mjs).
  ['cyber/1/fx-paper4', 'Synthetic Paper Four'],
  ['cyber/1/fx-branch', 'Synthetic Branching Plan'],
  ['cyber/1/fx-math', 'Synthetic Math Notation'],
];

// WebDriver runs this function in the fixture app's Home screen.
function readCards() {
  const visible = node => node?.getClientRects().length &&
    node.checkVisibility?.({ checkOpacity: true, checkVisibilityCSS: true }) !== false;
  return Array.from(document.querySelectorAll('.ExamList > li'), card => {
    const heading = card.querySelector('.ExamCard__title');
    return visible(heading) ? [card.dataset.exam, heading.innerText] : null;
  });
}

export async function checkFixtureCards(client) {
  const cards = await client.execute('return (' + readCards.toString() + ')()');
  return { pass: isDeepStrictEqual(cards, expectedCards), cards };
}
