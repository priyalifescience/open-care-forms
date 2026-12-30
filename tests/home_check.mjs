// Checks the home page, the guide and the About page.   node tests/home_check.mjs   (needs a full build; CHROME = path to Chrome)
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'url';
import fs from 'fs';
import path from 'path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); let fails = 0;
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--allow-file-access-from-files'] }), p = await b.newPage(), e = [];
p.on('pageerror', x => e.push(x.message)); p.on('console', m => m.type() === 'error' && e.push(m.text()));
const w = ms => new Promise(r => setTimeout(r, ms)), ok = (n, v) => { console.log(v ? 'pass' : 'FAIL', n); if (!v) fails++; }, home = pathToFileURL(path.join(root, 'dist/index.html')).href;
await p.setViewport({ width: 1360, height: 850 }); await p.goto(home); await w(1200);
await p.type('#q', 'skin'); ok('search', (await p.$$('#res a')).length >= 6 && await p.$eval('#more', x => x.hidden));
await p.select('#ed', 'IE'); ok('edition changes links', (await p.$eval('#res a', x => x.getAttribute('href'))).startsWith('IE/')); await p.select('#ed', 'EU');
await p.$eval('#q', x => { x.value = 'zzz'; x.oninput(); }); ok('nothing found', (await p.$eval('#n', x => x.textContent)).startsWith('No form'));
for (const c of await p.$$('#chips button')) { await c.click(); if (!(await p.$$('#res a')).length) ok('kind of form is not empty', false); }
await p.click('#chips button'); await p.click('#more'); ok('show all', (await p.$$('#res a')).length > 12);
let n = 0; for (const v of await p.$$eval('#co option', a => a.map(x => x.value).filter(Boolean))) { await p.select('#co', v); n += (await p.$$('#cr dt')).length >= 4; } ok('27 countries: ' + n, n === 27);
await p.select('#co', 'DE'); await p.$eval('#co', x => x.scrollIntoView());
await p.goto(await p.$eval('#res a', x => x.href)); await w(500); ok('opens the form', (await p.$$('.pg')).length === 1);
await p.evaluate(() => { location.hash = '#/demo'; }); await w(300); await p.evaluate(() => { location.hash = '#/'; }); await w(500);
await p.evaluate(() => { location.hash = '#/fill/R03'; }); await w(400);
await p.setViewport({ width: 390, height: 850 }); await p.goto(home); await w(1000);
await p.$eval('.pairs', x => x.scrollIntoView()); ok('phone fits', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
for (const f of ['index', 'guide', 'about']) for (const wide of [390, 1300]) {
  await p.setViewport({ width: wide, height: 850 }); await p.goto(pathToFileURL(path.join(root, 'dist', f + '.html')).href); await p.$$eval('img', a => a.forEach(i => { i.loading = 'eager'; })); await w(400);
  ok(`${f} at width ${wide}: fits, and every picture loads`, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.images].every(i => i.complete && i.naturalWidth > 0)));
  const bad = (await p.$$eval('a[href]', a => a.map(x => x.href))).filter(l => l.startsWith('file:') && !fs.existsSync(new URL(l.split('#')[0]))); ok(`${f}: no broken links ${bad}`, !bad.length);
}
ok('no errors ' + e.join(' | '), !e.length); await b.close(); console.log(fails ? fails + ' FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
