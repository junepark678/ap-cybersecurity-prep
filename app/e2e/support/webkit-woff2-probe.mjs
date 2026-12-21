import { webkit } from '@playwright/test';

// An original, synthetic font, independent of the app's assets: 1000 units/em, an empty .notdef and one
// triangular A with a 700-unit advance. Generated with fontTools 4.69.1 and Brotli 1.2.1; it is used only here,
// never copied into the app bundle. Loading bytes directly avoids relying on the app server or a font URL.
const control = Buffer.from(
  'd09GMgABAAAAAAFYAAoAAAAAA1AAAAERAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAABmAANAoYNgE2AiQDBgsGAAQgBYJBByYbsAIAHofpxlkWyVb6dRAP/+33v31m7ldNok2aeRQz1CqlkinZ408NVvf0EnLaujxmD2/xPuHRi6P5FDdbwIkFNOq3wCfYi2d5GkmAuU0xCHsEIerp2LsvyulzUKZQPIDmV7FoMfeUJpDjDiA9dkJGaxU0Cz0omoHFUglvlb4LAAkUCGSUAwpA5JqLs9v/n/w5EAg+7uyiYeZ3ZeSf8GO9ce+WdJg+I0sguCFOyrv4JQRDpM8gkBi6vIGqvRcg1CORVKhv55kotGuDy7UblEVRJXRYhEjqnbUzRGHIk7LckA8vsx6ZGP+BKlPDPcmGLy157tY9L93rfuK5t0ZMGLftngfeeerK9lw99A0vSCzspAE=',
  'base64',
);

const browser = await webkit.launch();
try {
  const page = await browser.newPage();
  const result = await page.evaluate(async bytes => {
    const face = new FontFace('Independent487', new Uint8Array(bytes));
    try {
      await face.load();
      document.fonts.add(face);
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d');
      if (!context) throw new Error('Could not create a canvas');
      context.font = '60px Independent487';
      return { status: face.status, check: document.fonts.check('60px Independent487', 'A'), width: context.measureText('A').width };
    } catch (error) {
      return { status: face.status, error: String(error) };
    }
  }, Array.from(control));
  console.log(JSON.stringify({ engine: `WebKit ${browser.version()}`, ...result }));
  // The synthetic A's 700/1000-em advance should measure 42 px at 60 px, not a fallback glyph.
  if (result.status !== 'loaded' || !result.check || result.width === undefined || Math.abs(result.width - 42) > 0.01) {
    console.error('Independent WOFF2 control failed. Check the WebKit runner before interpreting app font failures.');
    process.exitCode = 1;
  }
} finally {
  await browser.close();
}
