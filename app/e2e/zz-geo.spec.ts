import { test } from './fixtures.ts';
import { phone, PHONE } from './support/trainer-phone.ts';
test.use(PHONE);
test('geo', async ({ page, appUrl, browserName }) => {
  await phone(page, appUrl);
  const out = await page.evaluate(() => {
    const box = document.createElement('div');
    box.style.cssText = 'position:fixed;left:20px;top:100px;font-size:24px;z-index:99;background:#fff';
    box.className = 'Math Math--inline';
    box.innerHTML = '<math class="Math__math" displaystyle="true"><mi>x</mi><mo>=</mo><mfrac><mrow><mi>y</mi><mo>−</mo><mn>125</mn></mrow><msup><mi>x</mi><mn>2</mn></msup></mfrac><mi>ln</mi><mo rspace="0.1667em">⁡</mo><mi>x</mi></math>';
    document.body.append(box);
    const r = (b: DOMRect) => [b.left, b.top, b.width, b.height].map(v => Math.round(v * 10) / 10).join(' ');
    const rows = [...box.querySelectorAll('mi,mn,mo,mfrac,msup')].map(el => {
      const range = document.createRange(); const t = el.firstChild!;
      let text = '';
      if (t.nodeType === 3) { range.selectNodeContents(t); text = r(range.getBoundingClientRect()); if (t.textContent!.length > 1) { range.setStart(t, 1); range.setEnd(t, 2); text += ' | 2nd ' + r(range.getBoundingClientRect()); } }
      return `${el.tagName} ${el.textContent} el ${r(el.getBoundingClientRect())} range ${text} fs ${getComputedStyle(el).fontSize}`;
    });
    return rows.join('\n');
  });
  console.log(browserName + '\n' + out);
});
