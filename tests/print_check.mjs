// Checks the home's colour and logo, settings file, and every way to print and save.
// EDITION=IE node tests/print_check.mjs <empty output folder>   (EDITION defaults to EU; CHROME = path to Chrome)
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'url';
import fs from 'fs';
import path from 'path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), out = path.resolve(process.argv[2] || 'test-output/print'), ED = process.env.EDITION || 'EU';
fs.mkdirSync(out, { recursive: true });
if (fs.readdirSync(out).length) { console.log('Please give an empty folder: ' + out); process.exit(2); }
const got = async re => { for (let i = 0; i < 150; i++) { const f = fs.readdirSync(out).find(f => re.test(f)); if (f) return f; await new Promise(r => setTimeout(r, 100)); } };   // a download can take a moment on a busy computer
let fails = 0; const ok = (n, v) => { console.log((v ? 'pass ' : 'FAIL ') + n); if (!v) fails++; };
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
const p = await b.newPage(), err = [], net = [];
p.on('pageerror', e => err.push(e.message)); p.on('console', m => m.type() === 'error' && err.push(m.text())); p.on('dialog', d => d.accept());
p.on('request', r => { if (!/^(file|data|blob):/.test(r.url())) net.push(r.url()); });
await p.evaluateOnNewDocument(() => { window.print = () => { dispatchEvent(new Event('beforeprint')); window.shot = { t: document.querySelector('#many').innerText, n: document.querySelectorAll('#many .pg').length, pp: document.body.classList.contains('pp') }; dispatchEvent(new Event('afterprint')); }; });
await p.setViewport({ width: 1300, height: 900 });
const cdp = await p.createCDPSession(); await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: out });
const nav = async h => { await p.evaluate(h => { location.hash = h; }, h); await wait(150); }, txt = s => p.$eval(s, e => e.textContent), has = n => fs.existsSync(path.join(out, n));
const set = (s, v) => p.$eval(s, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); }, v);
const pages = x => (Buffer.from(x).toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
const pdf = async n => pages(await p.pdf({ path: path.join(out, n), preferCSSPageSize: true, printBackground: true }));
const files = () => p.evaluate(async () => { const f = form('R03'); return { pdf: await (await pdfForm(f)).text(), word: await (await wordForm(f)).text(), paper: paper(f, false).style.getPropertyValue('--g') }; });
await p.goto(pathToFileURL(path.join(root, 'dist', ED, 'index.html')).href);

// Colour and logo
let r = await files(); ok('standard green to start', r.paper === '#86bc24' && r.word.includes('86BC24') && r.pdf.includes('0.525 0.737 0.141 rg'));
await set('#nm', 'Example House'); await set('#co', '#1a4f9c');
r = await files(); ok('own colour on the page, in the PDF and in Word', r.paper === '#1a4f9c' && r.word.includes('1A4F9C') && !r.word.includes('86BC24') && r.pdf.includes('0.102 0.310 0.612 rg') && !r.pdf.includes('0.525 0.737'));
await set('#co', '#fff3a0'); r = await files(); ok('a pale colour is printed darker, and we say so: ' + r.paper, r.paper !== '#fff3a0' && (await txt('#msg')).includes('darker'));
await p.click('#cf'); await wait(100); ok('colour from the logo asks for a logo first', (await txt('#msg')).includes('Add your logo first'));
const png = await p.evaluate(() => { const c = document.createElement('canvas'); c.width = 200; c.height = 80; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 200, 80); x.fillStyle = '#b01e50'; x.fillRect(10, 10, 120, 60); x.fillStyle = '#111'; x.fillRect(140, 10, 40, 60); return c.toDataURL('image/png').split(',')[1]; });
fs.writeFileSync(path.join(out, 'logo.png'), Buffer.from(png, 'base64')); await (await p.$('#lg')).uploadFile(path.join(out, 'logo.png')); await wait(300);
await p.click('#cf'); await wait(200); r = await files(); ok('colour taken from the logo: ' + r.paper, /^#b01e5\d$/.test(r.paper));

// Settings file, for the home's other computers
await set('#dcp', 'OAK/1'); await set('#dco', '2027-01-15'); await p.click('#ss'); await got(/settings\.json$/); ok('settings saved', has('care forms settings.json'));
await p.click('#cl'); await wait(150); ok('clear puts everything back', (await files()).paper === '#86bc24' && await p.evaluate(() => localStorage.length === 0) && await p.$eval('#nm', e => e.value) === '');
await (await p.$('#so')).uploadFile(path.join(out, 'care forms settings.json')); await wait(400);
ok('settings opened again', (await files()).paper === r.paper && await p.$eval('#nm', e => e.value) === 'Example House' && await p.$eval('#dcp', e => e.value) === 'OAK/1' && await p.evaluate(() => C.lw === 200 && C.lg.length > 100));
const bad = path.join(out, 'bad.json'); fs.writeFileSync(bad, JSON.stringify({ app: 'open-care-forms-settings', set: { col: 'red;x', lg: 'https://example.com/x.png', nm: 5, iss: { R03: { a: 1 } }, mo: 7, on: 'x' } }));
await (await p.$('#so')).uploadFile(bad); await wait(300); ok('a broken settings file does no harm', await p.evaluate(() => C.col === '#86bc24' && C.lg === '' && C.nm === '' && C.mo === 12 && C.on === ''));
fs.writeFileSync(bad, '[]'); await (await p.$('#so')).uploadFile(bad); await wait(200); ok('another kind of file is refused', (await txt('#msg')).includes('not a settings file'));
await (await p.$('#so')).uploadFile(path.join(out, 'care forms settings.json')); await wait(300);

// Every way to print: the button, then Ctrl+P (the browser's own print, without our button) on each kind of page
await nav('#/form/R03'); await p.click('#pr'); await wait(300); let s = await p.evaluate(() => shot); ok('button prints one form', s.n === 1 && s.pp && s.t.includes('Individual care plan'));
await nav('#/form/R05'); ok('Ctrl+P after another form prints this form', await pdf('ctrlp-form.pdf') === 1 && (await txt('#many')).includes('Daily nursing record') && !(await txt('#many')).includes('Individual care plan'));
await nav('#/fill/R05'); await p.type('#filling textarea', 'Typed Example'); ok('Ctrl+P while filling in prints what was typed', await pdf('ctrlp-fill.pdf') === 1 && (await txt('#many')).includes('Typed Example'));
await nav('#/register'); const reg = await pdf('ctrlp-register.pdf'); ok(`Ctrl+P prints the register itself (${reg} pages)`, reg >= 2 && !(await p.evaluate(() => document.body.classList.contains('pp'))));
await nav('#/form/R03'); ok('and a form again after that', await pdf('ctrlp-again.pdf') === 1);

// Long text: nothing may be lost, even when it needs more than one page
await nav('#/fill/R03'); const n = await p.evaluate(() => { let n = 0; document.querySelectorAll('#filling textarea').forEach(e => { e.value = `mark${++n}x ` + 'long words for a long day '.repeat(e.closest('td') ? 14 : 2) + `end${n}x`; e.dispatchEvent(new Event('input')); }); return n; });
const lp = await pdf('long.pdf'); ok(`long text runs on to more pages (${lp})`, lp >= 2);
const ft = await p.$eval('#pgx', e => e.sheet.cssRules.length + e.textContent); ok('every page of a long form says which form, whose it is and its page number', ft.startsWith('1') && ft.includes('Individual care plan') && ft.includes('Name of resident: mark1x') && ft.includes('counter(pages)')); fs.writeFileSync(path.join(out, 'long.txt'), String(n));
await p.click('#fs'); ok('a document number with a slash still gives a good file name', await got(/^OAK-1-R03 filled .*\.json$/));
await nav('#/form/R03'); await p.click('#pd'); await p.click('#wd'); ok('PDF and Word downloads arrive', await got(/DRAFT\.pdf$/) && await got(/DRAFT\.docx$/));
await nav('#/'); await p.screenshot({ path: path.join(out, 'home.png') }); for (const w of [360, 768]) { await p.setViewport({ width: w, height: 800 }); await nav('#/'); ok(`home fits at width ${w}`, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); }
ok('nothing sent to the network', !net.length); ok('no errors ' + err.join(' | '), !err.length);
await b.close(); console.log(fails ? fails + ' FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
