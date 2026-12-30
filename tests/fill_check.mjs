// Checks filling in a form in the browser, saving and opening it, document control and the register.
// EDITION=IE node tests/fill_check.mjs <empty output folder>   (EDITION defaults to EU; CHROME = path to Chrome)
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'url';
import fs from 'fs';
import path from 'path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), out = path.resolve(process.argv[2] || 'test-output/fill'), ED = process.env.EDITION || 'EU';
fs.mkdirSync(out, { recursive: true });
if (fs.readdirSync(out).length) { console.log('Please give an empty folder: ' + out); process.exit(2); }
const got = async re => { for (let i = 0; i < 150; i++) { const f = fs.readdirSync(out).find(f => re.test(f)); if (f) return f; await new Promise(r => setTimeout(r, 100)); } };   // a download can take a moment on a busy computer
let fails = 0; const ok = (n, v) => { console.log((v ? 'pass ' : 'FAIL ') + n); if (!v) fails++; };
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
const p = await b.newPage(), err = [], net = [];
p.on('pageerror', e => err.push(e.message)); p.on('console', m => m.type() === 'error' && err.push(m.text()));
p.on('request', r => { if (!/^(file|data|blob):/.test(r.url())) net.push(r.url()); });
p.on('dialog', d => d.accept());
await p.evaluateOnNewDocument(() => { window.print = () => { window.printed = document.querySelector('#many').innerText; }; });
await p.setViewport({ width: 1300, height: 900 });
const cdp = await p.createCDPSession(); await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: out });
const nav = async h => { await p.evaluate(h => { location.hash = h; }, h); await wait(150); }, txt = s => p.$eval(s, e => e.textContent);
const set = (s, v) => p.$eval(s, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); }, v);
await p.goto(pathToFileURL(path.join(root, 'dist', ED, 'index.html')).href);

// Document control, set once
await set('#nm', 'Example House'); await set('#dcp', 'OAK'); await set('#dcb', 'A. Example, person in charge'); await set('#dco', '2027-01-31');
await p.select('#dcm', '6'); await nav('#/form/R03');
ok('document control is on the page', (await txt('.pg .ctl')) === 'Document OAK-R03. Issue 1. Issued 31 January 2027. Review by 31 July 2027. Approved by A. Example, person in charge.');
await set('#oi', '3'); ok('issue number changes', (await txt('.pg .ctl')).includes('Issue 3.'));
if (ED === 'EU') {
  await set('#or', 'Example Act, article 12'); await set('#ok', '10 years');
  ok('own national rule is on the page', (await txt('.pg .lr')).includes('Example Act, article 12') && (await txt('.pg .pf')).includes('Keep: 10 years'));
} else ok('no box for an own rule in a country edition', !(await p.$('.pg .lr')) && !(await p.$('#or')));
ok('PDF and Word can be made with document control', await p.evaluate(async () => { const f = form('R03'), a = await (await pdfForm(f)).text(), w = await (await wordForm(f)).text(); return a.includes('OAK-R03') && w.includes('OAK-R03'); }));

// Every form: fill every box with the invented example, then check the printed page holds all of it on one page
const ids = await p.evaluate(() => live.map(f => f.id)); let shown = 0, one = 0, boxes = 0, over = [];
for (const id of ids) {
  await nav('#/fill/' + id);
  boxes += (await p.$$('#filling textarea,#filling input')).length;
  const r = await p.evaluate(id => {
    const f = form(id), flat = f.example.flat(9).filter(Boolean); V[id] = structuredClone(f.example); const e = paper(f, false, V[id]), t = e.textContent;
    const on = e.querySelectorAll('.on').length, want = f.layout.filter(b => !['note', 'heading'].includes(b.type)).reduce((n, b, i) => n + (b.type === 'ticks' ? f.example[i].length : 0), 0), z = document.querySelector('#fit'); z.append(e); const h = e.offsetHeight; e.remove();
    return { all: flat.every(x => t.includes(x)), on: on === want, h, tag: t.includes('INVENTED EXAMPLE') };
  }, id);
  shown += r.all && r.on && !r.tag; if (r.h <= 1040) one++; else over.push(id);
}
ok(`every value typed is on the page, all ${ids.length} forms`, shown === ids.length);
ok(`filled forms fit on one page (${one} of ${ids.length}) ${over}`, one === ids.length);
ok(`there are boxes to type in (${boxes})`, boxes > 4000);

// Type, tick, print, save, empty, open again
await nav('#/form/R03'); await p.evaluate(() => { V = {}; }); await nav('#/fill/R03');
await p.type('#filling textarea', 'Nora Example <b>& Zoë Łucja Παπά'); await p.click('#filling input[type=checkbox]');
await p.$$eval('#filling td textarea', a => { a[0].value = 'Line one\nLine two'; a[0].dispatchEvent(new Event('input')); });
await p.screenshot({ path: path.join(out, 'fill.png'), fullPage: true });
await p.click('#fp'); await wait(200);
const pr = await p.evaluate(() => window.printed);
ok('print shows what was typed', pr.includes('Nora Example <b>& Zoë Łucja Παπά') && pr.includes('Line two') && pr.includes('DRAFT') && pr.includes('OAK-R03'));
await p.pdf({ path: path.join(out, 'filled.pdf'), preferCSSPageSize: true, printBackground: true });
await p.click('#fs');
const file = await got(/filled.*\.json$/); ok('saved to a file: ' + file, !!file && file.startsWith('OAK-R03 filled'));
ok('nothing typed is kept in the browser', !(await p.evaluate(() => JSON.stringify(localStorage) + JSON.stringify(sessionStorage))).includes('Nora'));
await p.click('#fc'); await wait(100); ok('empty the form', await p.$eval('#filling textarea', e => e.value) === '');
await (await p.$('#fo')).uploadFile(path.join(out, file)); await wait(300);
ok('open again brings everything back', await p.evaluate(() => { const t = [...document.querySelectorAll('#filling textarea')].map(e => e.value); return t[0] === 'Nora Example <b>& Zoë Łucja Παπά' && t.includes('Line one\nLine two') && document.querySelector('#filling input[type=checkbox]').checked; }) && (await txt('#msg')) === 'Form opened.');
const bad = path.join(out, 'bad.json'); fs.writeFileSync(bad, '{"app":"open-care-forms","form":"R03","version":"0.1","edition":"XX","values":[["x",{"y":1}],7,"z",["nope"]]}');
await (await p.$('#fo')).uploadFile(bad); await wait(300); ok('an old or broken file is opened safely, with a warning', (await txt('#msg')).includes('Check every box') && !(await txt('#app')).includes('[object'));
fs.writeFileSync(bad, 'not json'); await (await p.$('#fo')).uploadFile(bad); await wait(300); ok('another kind of file is refused', (await txt('#msg')).includes('not a form saved'));
await nav('#/fill/R04'); await (await p.$('#fo')).uploadFile(path.join(out, file)); await wait(300); ok('a file for another form is refused', (await txt('#msg')).includes('is form R03'));

// Register
await nav('#/register'); ok('register lists every form', (await p.$$('#reg tbody tr')).length === ids.length && (await txt('#reg')).includes('OAK-R03') && (await txt('#reg')).includes('31 July 2027'));
await p.screenshot({ path: path.join(out, 'register.png') });
await p.click('#rc'); await got(/register\.csv$/); const csv = fs.readFileSync(path.join(out, 'document register.csv'), 'utf8'); ok('register downloads', csv.split('\r\n').length === ids.length + 1 && csv.includes('"OAK-R03"') && csv.includes('"3"'));
for (const w of [360, 768, 1024]) { await p.setViewport({ width: w, height: 800 }); for (const h of ['#/fill/R23', '#/register', '#/form/R03']) { await nav(h); ok(`width ${w} ${h}`, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); } }

// The demo: shows an invented home, and never touches the centre's own settings or typing
await p.setViewport({ width: 1300, height: 900 }); await nav('#/fill/R05'); await p.type('#filling textarea', 'Mine'); const before = await p.evaluate(() => JSON.stringify(localStorage));
await nav('#/demo'); ok('demo opens', (await txt('#note')).startsWith('DEMO'));
for (const id of ['R03', 'H03', 'H09']) { await nav('#/fill/' + id); ok(`demo ${id} is filled in and can be changed`, (await txt('.pg .ph')).includes('Oak House (invented)') && await p.$$eval('#filling textarea', a => a.filter(e => e.value).length > 5 && a.some(e => !e.value))); }
await p.type('#filling textarea', 'x'); await nav('#/'); await p.type('#nm', '!!'); await p.click('#cl'); await wait(150);
ok('demo saves nothing', await p.evaluate(() => JSON.stringify(localStorage)) === before);
await p.click('#dl'); await wait(200); ok('leaving the demo brings back the centre', await p.$eval('#nm', e => e.value) === 'Example House' && !(await txt('#note')).startsWith('DEMO'));
await nav('#/fill/R05'); ok('and what was being typed', await p.$eval('#filling textarea', e => e.value) === 'Mine'); ok('every example can be opened for typing', await p.evaluate(() => live.every(f => { paper(f, false, match(f, f.example), true); return true; })));

// The page must not be able to send anything
ok('the browser blocks sending', await p.evaluate(async () => { try { await fetch('https://example.com/'); return false; } catch (e) { return true; } })); await wait(100);
ok('no request left the page', net.length === 0);
const real = err.filter(e => !/example\.com|Content Security Policy|Failed to load resource/.test(e)); ok('no errors ' + real.join(' | '), !real.length);
await b.close(); console.log(fails ? fails + ' FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
