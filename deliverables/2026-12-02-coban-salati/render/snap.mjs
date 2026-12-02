// Usage: node snap.mjs <outdir> <slide>:<t1>,<t2>,... [<slide>:...]
// Renders the given moments (seconds from slide start) to PNG, by seeking every animation.
import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [outdir, ...specs] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
for (const spec of specs) {
  const [slide, times] = spec.split(':');
  await page.goto('file://' + path.join(here, 'player.html') + '?slide=' + slide);
  await page.evaluate(async () => {
    await document.fonts.load('800 40px "Baloo 2"'); await document.fonts.load('900 40px "Nunito"');
    await document.fonts.load('800 40px "Nunito"'); await document.fonts.load('700 40px "Nunito"');
    await document.fonts.ready;
  });
  for (const t of times.split(',').map(Number)) {
    await page.evaluate((ms) => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } }, t * 1000);
    await page.screenshot({ path: path.join(outdir, `${slide}-${String(t).replace('.', '_')}.png`) });
  }
}
await browser.close();
