// Takes the 7 pictures of the guide from the built EU edition, with the invented Oak House.
//   node tools/record_guide.mjs        needs dist/ (python build/build.py --fast) and Chrome. Then build again.
import puppeteer from 'puppeteer-core';
import { pathToFileURL, fileURLToPath } from 'url';
import path from 'path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), G = path.join(root, 'site/guide');
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--hide-scrollbars', '--allow-file-access-from-files'] });
const p = await b.newPage(); await p.setViewport({ width: 1280, height: 720 }); await p.evaluateOnNewDocument(() => { window.print = () => {}; });
const url = f => pathToFileURL(path.join(root, 'dist', f)).href, wait = ms => new Promise(r => setTimeout(r, ms));

// ---- the pictures
await p.setViewport({ width: 1280, height: 800 }); const shot = async (name, top) => { await p.evaluate(t => scrollTo(0, t ? Math.max(0, document.querySelector(t).getBoundingClientRect().top + scrollY - 24) : 0), top); await wait(150); await p.screenshot({ path: path.join(G, name + '.png') }); };
await p.goto(url('EU/index.html')); await p.evaluate(() => { localStorage.clear(); location.hash = '#/demo'; }); await wait(400); const nav = async h => { await p.evaluate(h => { location.hash = h; }, h); await wait(350); };
await nav('#/fill/R03'); await shot('fill', '.bar'); await nav('#/fill/H09'); await shot('print', '.bar'); await nav('#/form/H03'); await shot('form'); await nav('#/register'); await shot('register', '#xl');
await nav('#/'); await shot('setup'); await p.type('#q', 'skin'); await shot('find', '.tools');
// the forms on the home page: real sheets with their invented examples
await p.setViewport({ width: 1280, height: 800, deviceScaleFactor: 2 }); await p.goto(url('EU/index.html')); await p.evaluate(() => { location.hash = '#/demo'; }); await wait(300);
for (const id of ['R03', 'H09', 'H15']) { await p.evaluate(id => { example = true; location.hash = '#/form/' + id; }, id); await wait(400); await (await p.$('#app .pg')).screenshot({ path: path.join(G, `sheet-${id}.png`) }); }
await p.setViewport({ width: 1280, height: 800 }); await p.goto(url('index.html')); await wait(300); await shot('home');
await b.close(); console.log('7 pictures made');
