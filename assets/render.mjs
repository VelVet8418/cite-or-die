// Re-render every image:   node render.mjs
// Only some:               node render.mjs hero flow icon ledger-demo
// Real ledger:             node render-ledger.mjs path/to/ledger.md [out.png] [--dark] [--title "..."]
import { chromium } from 'playwright';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const src = (f, q) => pathToFileURL(path.join(here, 'src', f)).href + (q ? '?' + q : '');

export const JOBS = {
  'hero-light':    { page: 'hero.html', q: 'lang=en&theme=light', out: 'hero-light.png', sel: '#card', scale: 2 },
  'hero-dark':     { page: 'hero.html', q: 'lang=en&theme=dark',  out: 'hero-dark.png',  sel: '#card', scale: 2 },
  'hero-zh-light': { page: 'hero.html', q: 'lang=zh&theme=light', out: 'hero-zh-light.png', sel: '#card', scale: 2 },
  'hero-zh-dark':  { page: 'hero.html', q: 'lang=zh&theme=dark',  out: 'hero-zh-dark.png',  sel: '#card', scale: 2 },
  'flow':          { page: 'flow.html', q: 'theme=light', out: 'flow.png', sel: '#card', scale: 2 },
  'flow-dark':     { page: 'flow.html', q: 'theme=dark',  out: 'flow-dark.png', sel: '#card', scale: 2 },
  'icon':          { page: 'icon.html', q: '', out: 'icon.png', sel: '#card', scale: 1 },
  'ledger-demo':   { page: 'ledger.html', q: 'theme=light', out: 'ledger-demo.png', sel: '#card', scale: 2 },
  'ledger-demo-dark': { page: 'ledger.html', q: 'theme=dark', out: 'ledger-demo-dark.png', sel: '#card', scale: 2 },
};

export async function shoot(browser, { page: file, q, out, sel, scale, init }) {
  const ctx = await browser.newContext({ deviceScaleFactor: scale, viewport: { width: 1100, height: 1200 } });
  const pg = await ctx.newPage();
  const errs = [];
  pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  pg.on('pageerror', e => errs.push(String(e)));
  if (init) await pg.addInitScript(init);
  await pg.goto(src(file, q));
  await pg.waitForFunction(() => window.__done === true, null, { timeout: 20000 });
  await pg.locator(sel).screenshot({ path: out, omitBackground: true });
  await ctx.close();
  if (errs.length) console.warn('  console errors in', file, errs);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const want = process.argv.slice(2);
  const names = Object.keys(JOBS).filter(n => !want.length || want.some(w => n === w || n.startsWith(w)));
  const browser = await chromium.launch();
  for (const n of names) {
    const j = JOBS[n];
    await shoot(browser, { ...j, out: path.join(here, j.out) });
    console.log('rendered', j.out);
  }
  await browser.close();
}
