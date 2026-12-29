#!/usr/bin/env node
// Drives build-app/ and viewer/ in headless Chromium. One command per line on stdin; `help` lists them.
// The page can reach nothing but this repo: ticks go to a fake sheet in memory, never to the team's Google Sheet.
import {createRequire} from 'node:module';
import {createServer} from 'node:http';
import {createInterface} from 'node:readline';
import {readFile, mkdir} from 'node:fs/promises';
import {existsSync, readFileSync} from 'node:fs';
import {dirname, extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const {chromium, devices} = createRequire(import.meta.url)('playwright'); // require, because import ignores NODE_PATH
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const OUT = resolve(process.env.SHOTS || join(ROOT, 'out/shots')); // out/shots is git-ignored
const VENDOR = join(ROOT, 'build-app/vendor/three');
const MIME = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.bin': 'application/octet-stream'};

// ---------- static server on a free port ----------
const server = createServer(async (q, s) => {
  try {
    let p = normalize(join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname)));
    if (p !== ROOT && !p.startsWith(ROOT + sep)) throw 0;
    if (q.url.split(/[?#]/)[0].endsWith('/')) p = join(p, 'index.html');
    const b = await readFile(p);
    s.writeHead(200, {'Content-Type': MIME[extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store'}); s.end(b);
  } catch { s.writeHead(404); s.end('not found'); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

// ---------- fake ticks sheet (same replies as build-app/sync/Code.gs) ----------
const seed = join(ROOT, 'build-app/data/seed-ticks.json');
const sheet = {jobs: existsSync(seed) ? JSON.parse(readFileSync(seed, 'utf8')).jobs || {} : {}, settings: {}, writes: [], up: true};
async function fakeSheet(route) {
  if (!sheet.up) return route.abort();
  const q = route.request();
  if (q.method() === 'POST') {
    const b = JSON.parse(q.postData() || '{}'); sheet.writes.push(b);
    if (b.action === 'set') for (const it of b.items || []) sheet.jobs[it.id] = {...sheet.jobs[it.id], ...it.rec};
    if (b.action === 'settings') Object.assign(sheet.settings, b.settings);
  }
  return route.fulfill({contentType: 'application/json', headers: {'Access-Control-Allow-Origin': '*'}, body: JSON.stringify({ok: true, jobs: sheet.jobs, settings: sheet.settings})});
}

// ---------- browser ----------
const browser = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
let page, app, errors = [], nshot = 0;
async function open(which = 'app', hash = '', mode = 'desktop') {
  if (!['app', 'viewer'].includes(which)) throw new Error('open app|viewer [hash] [desktop|phone]');
  if (page) await page.context().close();
  const ctx = await browser.newContext(mode === 'phone' ? devices['iPhone 14'] : {viewport: {width: 1440, height: 900}, deviceScaleFactor: +process.env.SCALE || 1});
  await ctx.addInitScript(() => { if (!localStorage.getItem('shamir-name')) localStorage.setItem('shamir-name', 'driver'); }); // else the first tick opens a prompt()
  await ctx.route('**/*', async route => {
    const u = new URL(route.request().url());
    if (u.origin === BASE || u.protocol === 'data:' || u.protocol === 'blob:') return route.continue();
    if (u.hostname === 'script.google.com') return fakeSheet(route);
    if (u.hostname === 'cdn.jsdelivr.net' && u.pathname.includes('/three@0.160.0/')) { // viewer/: same version is vendored in build-app/
      const f = u.pathname.endsWith('three.module.js') ? 'three.module.min.js' : u.pathname.split('/').pop();
      return route.fulfill({path: join(VENDOR, f), contentType: 'text/javascript', headers: {'Access-Control-Allow-Origin': '*'}});
    }
    if (u.hostname.startsWith('fonts.')) return route.fulfill({contentType: 'text/css', body: ''});
    console.log(`blocked: ${u.href}`); return route.abort();
  });
  page = await ctx.newPage(); app = which; errors = [];
  page.on('console', m => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('dialog', d => { console.log(`dialog ${d.type()}: ${d.message()}`); d.accept('driver'); });
  const t0 = Date.now();
  await page.goto(`${BASE}/${which === 'app' ? 'build-app' : 'viewer'}/${hash ? '#' + hash.replace(/^#/, '') : ''}`);
  if (which === 'app') await page.waitForFunction(() => window.__app?.viewer && !document.querySelector('#loading') && /Shared ticks|unreachable|this browser/.test(document.querySelector('#sync').textContent), null, {timeout: 90000});
  else await page.waitForLoadState('networkidle', {timeout: 90000});
  // Software WebGL draws ~5 frames/s here, which makes every click wait seconds. Animations still advance every frame;
  // the picture itself is drawn once a second, plus on demand for thumbnails and screenshots.
  if (which === 'app') await page.evaluate(() => {
    const v = window.__app.viewer, r = v.renderer, draw = r.render.bind(r), snap = v.snapshot.bind(v); let force = false, last = 0;
    r.render = (s, c) => { if (force || performance.now() - last > 1000) { draw(s, c); last = performance.now(); } };
    v.snapshot = (...a) => { force = true; try { return snap(...a); } finally { force = false; } };
    window.__draw = () => v.active && draw(v.scene, v.cam);
  });
  return `${which} open in ${Date.now() - t0} ms: ${page.url()}`;
}
const need = () => { if (!page) throw new Error('nothing open: run `open app` first'); return page; };
const needApp = () => { need(); if (app !== 'app') throw new Error('this command is for the build app: `open app`'); return page; };
const pair = a => { const i = a.indexOf(' => '); if (i < 0) throw new Error('use: <selector> => <value>'); return [a.slice(0, i), a.slice(i + 4)]; };
const T = {timeout: 15000};

const CMD = {
  open: ['open app|viewer [hash] [desktop|phone]', a => open(...a.split(/\s+/).filter(Boolean).reduce((o, w) => (w === 'phone' || w === 'desktop' ? o[2] = w : o[0] ? o[1] = w : o[0] = w, o), [, '', 'desktop']))],
  view: ['view build|now|all|plan|parts   (build app tab)', async a => { await needApp().click(`#nav button[data-v="${a}"]`, T); return 'on: ' + (await page.locator('#nav .on').innerText()).trim().replace(/\s+/g, ' '); }],
  job: ['job <ID>   open a job in the 3D player', async a => {
    if (!await needApp().evaluate(id => fetch('data/jobs.json').then(r => r.json()).then(d => d.jobs.some(j => j.id === id)), a)) throw new Error(`no job ${a}`);
    await page.evaluate(id => window.__app.playJob(id), a); return (await page.locator('#right h2').first().innerText()); }],
  seek: ['seek <0..1>   freeze the job animation there', async a => { await needApp().evaluate(f => { const s = document.querySelector('#scrub'); s.value = Math.round(f * 1000); s.dispatchEvent(new Event('input')); }, +a); return (await page.locator('#sublab').innerText()) || 'ok'; }],
  tick: ['tick <ID>   click a job\'s box in the open job page; clicks through "not ready yet"', async a => {
    await CMD.job[1](a); const b = page.locator(`#right [data-t="${a}"]`).first(), done = () => page.evaluate(id => !!window.__app.state()[id]?.done, a), was = await done();
    let warn = '';
    for (let i = 0; i < 4 && await done() === was; i++) { await b.click(T); warn ||= await page.locator('#banner').innerText(); } // the 20 s sync redraws the box and forgets the first click
    if (await done() === was) throw new Error(`${a} did not change`);
    return `${a} done=${!was}${warn ? ' | warned: ' + warn : ''}`; }],
  step: ['step <n>   viewer: assembly step (open viewer assembly0 first)', async a => { await need().evaluate(k => { const r = document.querySelector('#stepRange'); r.value = k; r.dispatchEvent(new Event('input')); }, a); await page.waitForTimeout(1500); return 'ok'; }],
  sheet: ['sheet [down|up]   writes the app sent to the fake sheet; down = unreachable', a => { if (a) { sheet.up = a !== 'down'; return `fake sheet ${sheet.up ? 'up' : 'down'}`; } return JSON.stringify(sheet.writes); }],
  click: ['click <selector>', a => need().locator(a).first().click(T).then(() => 'ok')],
  fill: ['fill <selector> => <value>', a => { const [s, v] = pair(a); return need().locator(s).first().fill(v, T).then(() => 'ok'); }],
  select: ['select <selector> => <option value>', a => { const [s, v] = pair(a); return need().locator(s).first().selectOption(v, T).then(() => 'ok'); }],
  wait: ['wait <ms | selector>', a => /^\d+$/.test(a) ? need().waitForTimeout(+a).then(() => 'ok') : need().locator(a).first().waitFor(T).then(() => 'ok')],
  text: ['text <selector>', a => need().locator(a).first().innerText(T)],
  eval: ['eval <js expression>', async a => JSON.stringify(await need().evaluate(a))],
  ss: ['ss [name]   screenshot to out/shots/', async a => { await mkdir(OUT, {recursive: true}); const f = join(OUT, `${(a || `shot-${++nshot}`).replace(/[^\w.-]/g, '_')}.png`); await need().waitForTimeout(300);
    if (app === 'app') await page.waitForFunction(() => document.querySelector('#main').hidden || !document.querySelector('[data-th]'), null, {timeout: 30000}); // Today's 3D thumbnails
    if (app === 'app') await page.evaluate(async () => { const v = window.__app.viewer; while (v.active && v.camAnim) await new Promise(requestAnimationFrame); window.__draw(); });
    await page.screenshot({path: f, timeout: 60000}); return f; }],
  errors: ['errors   console errors since open (exit code 1 if any)', () => { if (errors.length) { process.exitCode = 1; return errors.join('\n'); } return 'no console errors'; }],
  help: ['help', () => Object.values(CMD).map(c => '  ' + c[0]).join('\n') + '\n  quit'],
};

const tty = process.stdin.isTTY; if (tty) process.stdout.write('ready\n> ');
for await (const raw of createInterface({input: process.stdin})) {
  const line = raw.trim();
  if (line === 'quit') break;
  if (line && !line.startsWith('#')) {
    const [, c, a] = line.match(/^(\S+)\s*(.*)$/);
    if (!tty) console.log('> ' + line);
    try { if (!CMD[c]) throw new Error(`unknown command ${c}; try help`); console.log(await CMD[c][1](a)); }
    catch (e) { process.exitCode = 1; console.log('ERROR ' + e.message.split('\n')[0]); if (!tty) break; } // scripts stop at the first failure
  }
  if (tty) process.stdout.write('> ');
}
await browser.close(); process.exit(); // a terminal on stdin would keep node alive
