// Render a real ledger.md as a hand-drawn "ledger page" PNG.
//   node render-ledger.mjs path/to/ledger.md [out.png] [--dark] [--title "Topic name"] [--subtitle "..."] [--demo]
// Reads the first markdown table that has a claim column.
// Recognised headers (case-insensitive, EN or ZH):
//   claim | statement | assertion | 断言 | 声明              -> claim text
//   verdict | status | result | 判定 | 结论 | 裁决            -> KEEP / FIX / KILL (also 留 / 改 / 毙, check/cross emoji)
//   reason | note | correction | fix | comment | 原因 | 修正 | 说明 | 理由  -> note (kill reason / FIX correction)
//   source | url | link | 出处 | 来源                        -> shown as host/path
// With no verdict column, a claim cell wrapped in ~~strikethrough~~ counts as KILL, anything else KEEP.
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';
import { shoot } from './render.mjs';

const args = process.argv.slice(2);
const flag = (n) => args.includes(n);
const opt = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
const pos = args.filter((a, i) => !a.startsWith('--') && !['--title', '--subtitle'].includes(args[i - 1]));
const inFile = pos[0];
if (!inFile) { console.error('usage: node render-ledger.mjs ledger.md [out.png] [--dark] [--title T] [--subtitle S]'); process.exit(1); }
const out = path.resolve(pos[1] || inFile.replace(/\.md$/i, '') + '.png');

const BAR = String.fromCharCode(124), BSL = String.fromCharCode(92);
const clean = (s) => s.replace(/~~(.*?)~~/g, '$1').replace(/\[([^\]]*)\]\(([^)]*)\)/g, '$1').replace(/<br\s*\/?>/gi, ' ').replace(/[`*_]/g, '').replace(/\s+/g, ' ').trim();
// split a table row on unescaped pipes
const cells = (line) => {
  const t = line.trim().replace(/^[|]/, '').replace(/[|]$/, '');
  const res = []; let cur = '';
  for (let i = 0; i < t.length; i++) {
    if (t[i] === BSL && t[i + 1] === BAR) { cur += BAR; i++; }
    else if (t[i] === BAR) { res.push(cur.trim()); cur = ''; }
    else cur += t[i];
  }
  res.push(cur.trim());
  return res;
};
const normVerdict = (v) => {
  const t = v.toUpperCase();
  if (/KILL|毙|删|❌|✗|✘/.test(t)) return 'KILL';
  if (/FIX|改|修|⚠|✎/.test(t)) return 'FIX';
  if (/KEEP|留|保|✅|✓|✔|\bOK\b/.test(t)) return 'KEEP';
  return null;
};
const host = (s) => {
  const m = s.match(/https?:\/\/[^\s)]+/);
  if (!m) return clean(s);
  try { const u = new URL(m[0]); return (u.host + u.pathname).replace(/\/$/, '').slice(0, 70); } catch { return m[0].slice(0, 70); }
};
const isRow = (l) => /^\s*[|]/.test(l);
const isSep = (l) => /^\s*[|]?\s*:?-{2,}/.test(l);

const lines = fs.readFileSync(inFile, 'utf8').split(/\r?\n/);
const rows = [];
for (let i = 0; i < lines.length - 1; i++) {
  if (!isRow(lines[i]) || !isSep(lines[i + 1])) continue;
  const head = cells(lines[i]).map(h => h.toLowerCase());
  const col = (re) => head.findIndex(h => re.test(h));
  const ci = col(/claim|statement|assertion|断言|声明/), vi = col(/verdict|status|result|判定|结论|裁决/);
  const ni = col(/reason|note|correction|fix|comment|原因|修正|说明|理由/), si = col(/source|url|link|出处|来源/);
  if (ci < 0) continue;
  for (let j = i + 2; j < lines.length && isRow(lines[j]); j++) {
    const c = cells(lines[j]);
    const rawClaim = c[ci] || '';
    let v = vi >= 0 ? normVerdict(c[vi] || '') : null;
    if (!v) v = /^~~/.test(rawClaim.trim()) ? 'KILL' : 'KEEP';
    rows.push({ claim: clean(rawClaim), verdict: v, note: ni >= 0 && ni !== vi ? clean(c[ni] || '') : '', source: si >= 0 ? host(c[si] || '') : '' });
  }
  if (rows.length) break;
}
if (!rows.length) { console.error('No claim table found in', inFile); process.exit(2); }

const ledger = { title: opt('--title') || 'ledger.md', subtitle: opt('--subtitle') || 'Every claim, and what the fact-checker did to it', demo: flag('--demo'), rows };
const browser = await chromium.launch();
await shoot(browser, { page: 'ledger.html', q: 'theme=' + (flag('--dark') ? 'dark' : 'light'), out, sel: '#card', scale: 2, init: `window.__LEDGER__ = ${JSON.stringify(ledger)};` });
await browser.close();
console.log(`rendered ${rows.length} rows -> ${out}`);
