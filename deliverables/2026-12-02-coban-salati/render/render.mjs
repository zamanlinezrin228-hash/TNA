// Renders the deck to an MP4 by seeking every CSS animation frame by frame.
// Usage: node render.mjs [outfile.mp4]      (needs Playwright's Chromium and ffmpeg)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const FPS = 30;
const SLIDES = [['giris', 20], ['inqrediyentler', 25], ['dograma', 30], ['sous', 25], ['final', 22]];
const XFADE = 0.8;                      // soft wipe between slides
const out = path.resolve(process.argv[2] || path.join(here, '..', 'coban-salati.mp4'));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'coban-'));

function run(cmd, args, stdin) {
  return new Promise((resolve, reject) => {
    const p = spawn(cmd, args, { stdio: [stdin ? 'pipe' : 'ignore', 'ignore', 'inherit'] });
    p.on('error', reject);
    p.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`${cmd} exited ${code}`))));
    if (stdin) stdin(p.stdin);
  });
}

async function renderSlide(browser, id, seconds) {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.join(here, 'player.html') + '?slide=' + id);
  await page.evaluate(async () => {
    for (const w of ['700', '800', '900']) {
      await document.fonts.load(`${w} 40px "Nunito"`);
      await document.fonts.load(`${w} 40px "Baloo 2"`);
    }
    await document.fonts.ready;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    for (const a of document.getAnimations()) a.pause();
  });
  const file = path.join(tmp, `${id}.mp4`);
  const frames = Math.round(seconds * FPS);
  let ff;
  const done = run('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(FPS), file], (s) => { ff = s; });
  for (let i = 0; i < frames; i++) {
    await page.evaluate((ms) => {
      for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; }
      document.body.getBoundingClientRect();
    }, (i / FPS) * 1000);
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.write(buf)) await new Promise((r) => ff.once('drain', r));
    if (i % 150 === 0) console.log(`${id}: ${i}/${frames}`);
  }
  ff.end();
  await done;
  await page.close();
  return file;
}

const browser = await chromium.launch();
const files = new Array(SLIDES.length);
const queue = SLIDES.map((s, i) => [i, ...s]);
await Promise.all([0, 1, 2].map(async () => {
  while (queue.length) {
    const [i, id, sec] = queue.shift();
    files[i] = await renderSlide(browser, id, sec);
  }
}));
await browser.close();

// join with soft wipes, fade in/out from the cream background
const inputs = files.flatMap((f) => ['-i', f]);
let filter = '';
let last = '[0:v]';
let offset = 0;
for (let i = 1; i < files.length; i++) {
  offset += SLIDES[i - 1][1] - XFADE;
  const lbl = `[x${i}]`;
  filter += `${last}[${i}:v]xfade=transition=smoothleft:duration=${XFADE}:offset=${offset.toFixed(3)}${lbl};`;
  last = lbl;
}
const total = SLIDES.reduce((s, x) => s + x[1], 0) - XFADE * (SLIDES.length - 1);
filter += `${last}fade=t=in:st=0:d=0.4:color=0xFBF3E4,fade=t=out:st=${(total - 0.8).toFixed(3)}:d=0.8:color=0xFBF3E4,format=yuv420p[v]`;
await run('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', filter, '-map', '[v]',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-movflags', '+faststart', '-r', String(FPS), out]);
fs.rmSync(tmp, { recursive: true, force: true });
console.log('wrote', out, `(${total.toFixed(1)} s)`);
