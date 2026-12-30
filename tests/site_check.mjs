// Checks dist/<EDITION>/index.html in Chrome.   EDITION=IE node tests/site_check.mjs <empty output folder>   (EDITION defaults to EU)   (CHROME = path to Chrome, if it is not in the usual place)
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'url';
import fs from 'fs';
import path from 'path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), out = path.resolve(process.argv[2] || 'test-output');
fs.mkdirSync(out, { recursive: true });
if (fs.readdirSync(out).length) { console.log('Please give an empty folder: ' + out); process.exit(2); }
const ED = process.env.EDITION || 'EU';   // which edition to check: EU (the core) or a country code such as IE
const over = f => { const o = path.join(root, 'countries', ED, 'forms', f); return ED !== 'EU' && fs.existsSync(o) ? JSON.parse(fs.readFileSync(o, 'utf8')) : {}; };
const forms = fs.readdirSync(path.join(root, 'forms')).map(f => ({ ...JSON.parse(fs.readFileSync(path.join(root, 'forms', f), 'utf8')), ...over(f) })).sort((a, b) => a.order - b.order);
let fails = 0;
const ok = (n, v) => { console.log((v ? 'pass ' : 'FAIL ') + n); if (!v) fails++; };
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
const p = await b.newPage(), err = [], net = [];
p.on('pageerror', e => err.push(e.message));
p.on('console', m => m.type() === 'error' && err.push(m.text()));
p.on('request', r => { if (!/^(file|data|blob):/.test(r.url())) net.push(r.url()); });
await p.evaluateOnNewDocument(() => { window.print = () => { window.printed = document.querySelectorAll('#many .pg').length; }; });
await p.setViewport({ width: 1300, height: 900 });
const url = pathToFileURL(path.join(root, 'dist', ED, 'index.html')).href;
const txt = s => p.$eval(s, e => e.textContent), wait = ms => new Promise(r => setTimeout(r, ms)), files = () => fs.readdirSync(out);
const nav = async h => { await p.evaluate(h => { location.hash = h; }, h); await wait(120); };
const pages = x => (Buffer.from(x).toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
const pdf = n => p.pdf({ path: path.join(out, n), preferCSSPageSize: true, printBackground: true });
const shot = n => p.screenshot({ path: path.join(out, n), fullPage: true });
const cdp = await p.createCDPSession();
await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: out });

// Home page
await p.goto(url);
const cnt = async () => (await p.$$('.f')).length, need = v => p.select('#need', v);
ok('home starts with the first 12 and the daily sheets', await cnt() === forms.filter(f => f.set !== 'more').length && (await p.$$eval('.part', e => e.map(x => x.textContent)))[0] === 'Start with these 12');
await need('daily'); ok('daily sheets on their own', await cnt() === forms.filter(f => f.set === 'daily').length);
for (const g of new Set(forms.filter(f => f.set === 'more').map(f => f.group))) { await need(g); ok('group ' + g, await cnt() === forms.filter(f => f.set === 'more' && f.group === g).length); }
await need('all'); ok('all forms listed', await cnt() === forms.length);
await p.type('#q', 'hospital');
ok('search hospital finds R16 and R37', (await txt('#list')).includes('R16') && (await txt('#list')).includes('R37') && (await p.$$('.f')).length < forms.length);
const q = v => p.$eval('#q', (e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }, v);
await q('zzzz'); ok('nothing found message', (await txt('#list')).includes('Nothing found')); await q('');
await p.type('#nm', 'Example House <b>& Co');
await p.type('#ft', 'Example House, Sample Street. Document 12, issued by the person in charge');
const logo = await p.evaluate(() => { const c = document.createElement('canvas'); c.width = 600; c.height = 200; const x = c.getContext('2d'); x.fillStyle = '#234'; x.fillRect(0, 0, 600, 200); x.fillStyle = '#fff'; x.font = '90px Arial'; x.fillText('EXAMPLE', 60, 130); return c.toDataURL('image/png').split(',')[1]; });
fs.writeFileSync(path.join(out, 'logo.png'), Buffer.from(logo, 'base64'));
await (await p.$('#lg')).uploadFile(path.join(out, 'logo.png'));
await p.waitForSelector('.set img');
await need('first'); await shot('home.png'); await need('all'); await shot('home-all.png');
for (const [b, k] of [['#allw', 'Word'], ['#alld', 'PDF']]) {
  await p.click(b); const z = () => files().some(f => f.endsWith(`${forms.length} ${k} files.zip`));
  for (let i = 0; i < 240 && !z(); i++) await wait(250);
  ok(`all ${k} files in one zip`, z());
}
await p.click('#allp'); await wait(300);
ok('print all sends every form', await p.evaluate(() => window.printed) === forms.length);
ok('print all makes one page for each form', pages(await pdf('print-all.pdf')) === forms.length);

// Each form
for (const f of forms) {
  await nav('#/form/' + f.id);
  ok(f.id + ' opens', (await txt('h1')) === f.title && (await txt('.pg .ph b')) === 'Example House <b>& Co' && (await txt('.pg .ph span')) === 'DRAFT');
  ok(f.id + ' shows its draft line', (await txt('.pg .pf')).includes('Not for use with residents'));
  for (const ex of [false, true]) {
    await p.evaluate(i => document.querySelectorAll('.sw button')[i].click(), +ex);
    await p.click('#pr'); await wait(150);
    const n = pages(await pdf(`${f.id}${ex ? '-example' : ''}.pdf`));
    ok(`${f.id} ${ex ? 'example' : 'blank'} prints on one page (${n})`, n === 1);
    if (ex) ok(f.id + ' example is marked', (await txt('.pg .ph span')) === 'INVENTED EXAMPLE');
  }
  const all = await txt('body'), want = f.layout.flatMap(b => [...(b.options || []), ...(b.fields || []).map(x => x.label), ...(b.columns || []).map(x => x.label), ...(b.who || []), ...(b.label ? [b.label] : []), ...(b.text ? [b.text] : [])]);
  ok(f.id + ' shows every label and choice', want.every(w => all.includes(w)) && !(await p.$eval('#app', e => e.textContent)).includes('[object'));
  const ticks = f.layout.flatMap(b => b.options || []).length; ok(f.id + ' has every tick box', (await p.$$('#app .pg .ck1 span')).length === ticks);
  if (['R03', 'S03', 'R08', 'F05', 'Q14', 'R27'].includes(f.id)) await shot(`form-${f.id}.png`);
  if (f.also_reviewed_by.length) ok(f.id + ' names its extra reviewers', f.also_reviewed_by.every(w => all.includes(w)));
  await p.evaluate(() => document.querySelectorAll('.sw button')[0].click());
  const low = await p.evaluate(() => { const q = document.querySelector('.pg'); return Math.min(...[...q.querySelectorAll('td u, .row u, .ta u')].map(u => u.parentElement.tagName === 'TD' ? u.parentElement.offsetHeight : u.offsetHeight)) / 96 * 25.4; });
  ok(`${f.id} writing boxes are at least 5.8 mm high (${low.toFixed(1)})`, low >= 5.8);
  await p.click('#wd'); await wait(300); await p.click('#pd'); await wait(400);
}
ok('a Word file for each form', files().filter(f => f.endsWith('DRAFT.docx')).length === forms.length);
ok('a PDF to type in for each form', files().filter(f => f.endsWith('DRAFT.pdf')).length === forms.length);

// Status, version check, review
await nav('#/checked');
ok('status board lists every form', (await p.$$('#board tbody tr')).length === forms.length && (await txt('#board')).includes('None yet'));
const v = async t => { await p.$eval('#vc', (e, t) => { e.value = t; }, t); await p.click('#vf button'); return txt('#vo'); };
ok('version current', (await v('R03 ' + forms[2].version)).includes('current one'));
ok('version old', (await v('r03, DRAFT 0.2')).includes('Do not use'));
ok('version unknown', (await v('xx')).includes('do not know'));
ok('version missing', (await v('N01')).includes(forms.find(f => f.id === 'N01').version));
await shot('checked.png');
await nav('#/review/R16');
ok('review page picks the form', await p.$eval('#rf', e => e.value) === 'R16');
await p.click('#rs'); ok('an empty review is refused', (await txt('#msg')).includes('Answer at least one'));
await p.type('#r-name', 'A. Example');
await p.click('input[name=q0][value=Yes]');
await p.type('.q textarea', 'Shorter <words> & bigger boxes');
await nav('#/about'); await shot('about.png'); await nav('#/review');
ok('answers survive a page change', await p.$eval('#r-name', e => e.value) === 'A. Example');
await p.click('#rs'); await wait(500);
ok('review file made', files().some(f => f.startsWith('Review R16')));
await shot('review.png');
await nav('#/nothing'); ok('unknown page', (await txt('h1')) === 'Page not found');
await nav('#/form/constructor'); ok('unknown form', (await txt('h1')) === 'Page not found');

// Keeping, clearing, widths, privacy
await nav('#/form/R03'); await p.reload(); await wait(200);
ok('set once: kept after reload', (await txt('.pg .ph b')).startsWith('Example House') && !!(await p.$('.pg .ph img')));
for (const w of [360, 768, 1024]) {
  await p.setViewport({ width: w, height: 800 });
  for (const h of ['#/', '#/form/R23', '#/checked', '#/review', '#/about']) {
    await nav(h);
    const o = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    ok(`width ${w} ${h} overflow ${o}`, o <= 0);
    if (w === 1024) ok(h + ' has no broken text', !(await txt('#app')).includes('[object') && !(await txt('#app')).includes('undefined'));
    if (w === 360 && h === '#/form/R23') await shot('phone.png');
  }
}
await nav('#/'); await p.click('#cl');
ok('a PDF works without a name or logo', await p.evaluate(async () => (await (await pdfForm(D.forms[0])).text()).startsWith('%PDF-1.7')));
ok('clear removes everything', await p.evaluate(() => localStorage.length === 0 && sessionStorage.length === 0));
ok('nothing sent to the network', net.length === 0);
ok('no errors ' + err.join(' | '), err.length === 0);
await b.close();
console.log(fails ? fails + ' FAILED' : 'ALL PASS');
process.exit(fails ? 1 : 0);
