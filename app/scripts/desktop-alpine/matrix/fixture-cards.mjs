import { isDeepStrictEqual } from 'node:util';

const expectedCards = [
  ['fx-mini', 'Fixture exam, mini'],
  ['fx-full', 'Fixture exam, full'],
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
