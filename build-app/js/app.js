// Shamir V2 build app: every build job on the 3D model, who can do what right now, shared ticks.
import {Viewer, GROUPS} from './viewer.js?v=20261222d';
import {SYNC_URL, COMP_WEEK} from './config.js?v=20261222d';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const LANE = {W: 'Welder', H: 'Free hands', X: 'Waiting on'};
const OFF = new Set(['2026-12-24', '2026-12-25', '2027-01-01']);
const GATES = [['W1', 'B19', 'Bulkhead box welded'], ['W1b', 'T15', 'Thrust box'], ['Frame', 'M15', 'Frame welded'], ['W2', 'A17', 'Head on'], ['Shell', 'Z09', 'Shell closed'], ['W3', 'X08', 'Tests done']];
const BUILD_ANIMS = new Set(['weld', 'tack', 'fit', 'bolt']);
const OPNAME = {drill: 'Drill', tap: 'Tap', annular: 'Mag drill', csk: 'Countersink', plug: 'Plug holes', weld: 'Weld', tack: 'Tack', grind: 'Grind', scribe: 'Scribe', reach: 'Gun-reach trial', deburr: 'Deburr', plasma: 'Plasma cut', hose: 'Run hoses',
  fit: 'Fit', deliver: 'Arrives', transport: 'Job shop trip', laminate: 'Stack', flip: 'Flip', spin: 'Spin', thrust: 'Thrust', mark: 'Mark', count: 'Count', measure: 'Measure', square: 'Square check', wipe: 'Degrease', heat: 'Heat', grease: 'Grease', spray: 'Spray',
  oil: 'Oil', clamp: 'Clamp', fixture: 'Fixture', decide: 'Decision', inspect: 'Inspect', bore: 'Bore gauge', dial: 'Dial indicator', shimstack: 'Shim', feeler: 'Feeler gauge', shim: 'Shim', setup: 'Lab setup', bolt: 'Bolt up', saw: 'Saw', flow: 'Water flow'};

let D, VIZ, PARTS, JOBS = [], BY = {}, PH = {}, ORDER = [], state = {}, settings = {hands: 4}, viewer = null;
let view = 'build', curJob = null, curPart = null, filt = {chip: '', q: '', ph: ''}, openCards = new Set();
const ds = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const pd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const work = d => { const w = d.getDay(); return w > 0 && w < 6 && !OFF.has(ds(d)); };
// Days until competition week, counted by the date in Texas so everyone sees the same number
function countdown() {
  const now = pd(new Intl.DateTimeFormat('en-CA', {timeZone: 'America/Chicago', year: 'numeric', month: '2-digit', day: '2-digit'}).format(new Date()));
  const d0 = pd(COMP_WEEK), n = Math.round((d0 - now) / 864e5), el = $('#cd'); el.hidden = n < -6;
  const day = d0.toLocaleDateString('en-US', {month: 'short', day: 'numeric'});
  el.title = 'Competition week starts ' + d0.toLocaleDateString('en-US', {weekday: 'long', month: 'long', day: 'numeric', year: 'numeric'});
  el.innerHTML = n > 0 ? `<b>${n} day${n === 1 ? '' : 's'}</b><span>to competition<i> week, ${day}</i></span>` : `<b>It's on</b><span>competition<i> week</i></span>`;
}
const fmt = d => d.toLocaleDateString(undefined, {weekday: 'short', month: 'short', day: 'numeric'});

// ================= state + sync =================
const LS = 'shamir-build-app-v1';
const me = () => localStorage.getItem('shamir-name') || '';
const syncUrl = () => localStorage.getItem('shamir-sync-url') || SYNC_URL || '';
let pendingWrites = JSON.parse(localStorage.getItem(LS + '-q') || '[]'), syncOk = null, lastPull = 0;
function lsSave() { try { localStorage.setItem(LS, JSON.stringify({state, settings})); localStorage.setItem(LS + '-q', JSON.stringify(pendingWrites)); } catch (e) {} }
function lsLoad() { try { const o = JSON.parse(localStorage.getItem(LS) || 'null'); if (o) { state = o.state || {}; settings = Object.assign(settings, o.settings || {}); return true; } } catch (e) {} return false; }
async function pull() {
  const url = syncUrl(); if (!url) { syncOk = null; syncBadge(); return; }
  try {
    const r = await fetch(url + (url.includes('?') ? '&' : '?') + 'action=list&t=' + Date.now(), {redirect: 'follow'});
    const o = await r.json(); if (!o.ok) throw new Error(o.error || 'bad reply');
    const local = {}; for (const w of pendingWrites) local[w.id] = Object.assign(local[w.id] || {}, w.rec);
    state = Object.assign({}, o.jobs, local);
    if (o.settings?.hands) settings.hands = +o.settings.hands;
    syncOk = true; lastPull = Date.now(); lsSave(); soon();
  } catch (e) { syncOk = false; }
  syncBadge();
}
async function push() {
  const url = syncUrl(); if (!url || !pendingWrites.length) return;
  const batch = pendingWrites.slice();
  try {
    const r = await fetch(url, {method: 'POST', headers: {'Content-Type': 'text/plain;charset=utf-8'}, body: JSON.stringify({action: 'set', items: batch})});
    const o = await r.json(); if (!o.ok) throw new Error(o.error);
    pendingWrites = pendingWrites.slice(batch.length); syncOk = true; lsSave();
    if (o.jobs) { const local = {}; for (const w of pendingWrites) local[w.id] = Object.assign(local[w.id] || {}, w.rec); state = Object.assign({}, o.jobs, local); soon(); }
  } catch (e) { syncOk = false; }
  syncBadge();
}
function save(id, patch) {
  const cur = Object.assign({}, state[id] || {}, patch); state[id] = cur;
  pendingWrites.push({id, rec: patch}); lsSave(); soon(); push();
}
function saveSettings() { lsSave(); const url = syncUrl(); if (url) fetch(url, {method: 'POST', headers: {'Content-Type': 'text/plain;charset=utf-8'}, body: JSON.stringify({action: 'settings', settings})}).catch(() => {}); }
function syncBadge() {
  const b = $('#sync'); if (!b) return;
  const url = syncUrl();
  b.className = 'sync ' + (!url ? 'off' : syncOk ? 'ok' : syncOk === false ? 'bad' : '');
  b.textContent = !url ? 'Ticks: this browser only' : syncOk ? `Shared ticks ✓${pendingWrites.length ? ' (' + pendingWrites.length + ' sending)' : ''}` : syncOk === false ? 'Sheet unreachable: saving here, will retry' : 'Connecting…';
  b.title = b.textContent;
  b.dataset.short = !url ? 'Not shared' : syncOk ? (pendingWrites.length ? 'Sending' : 'Shared ✓') : syncOk === false ? 'Offline' : '…'; // shown on phones
}

// ================= job logic =================
const isDone = id => !!state[id]?.done;
// Dec 20 holds: a cancelled job counts as satisfied for what comes after it; a paused (on hold) job never is.
const ok = id => isDone(id) || !!BY[id]?.cancel;
const live = j => !isDone(j.id) && !j.cancel && !j.paused;
const eta = j => state[j.id]?.eta || j.eta || '';
function status(j) { if (isDone(j.id)) return 'D'; if (j.cancel) return 'C'; if (j.paused) return 'P'; if (j.lane === 'X') return 'X'; return j.dep.every(ok) ? 'R' : 'B'; }
function blockers(j, seen = new Set()) { const out = new Set(); for (const d of j.dep) { if (ok(d) || seen.has(d)) continue; seen.add(d); const p = BY[d]; if (p.lane === 'X' || p.paused) out.add(d); blockers(p, seen).forEach(x => out.add(x)); } return out; }
function anc(id, acc = new Set()) { for (const d of BY[id].dep) if (!acc.has(d)) { acc.add(d); anc(d, acc); } return acc; }
const builtCache = {};
function builtFor(id) {
  if (builtCache[id]) return builtCache[id];
  const s = new Set();
  for (const a of anc(id)) { const v = VIZ[a]; if (v && v.anims.some(x => BUILD_ANIMS.has(x.t))) v.hl.forEach(i => s.add(i)); }
  return builtCache[id] = [...s];
}

// ---------- schedule with named lanes ----------
let SCH = {};
function schedule(strict) {
  const N = Math.max(1, settings.hands | 0);
  let start = new Date(); start.setHours(0, 0, 0, 0); while (!work(start)) start.setDate(start.getDate() + 1);
  const days = []; const dd = new Date(start); for (let i = 0; i < 400; i++) { if (work(dd)) days.push(ds(dd)); dd.setDate(dd.getDate() + 1); }
  const dayIdx = {}; days.forEach((d, i) => dayIdx[d] = i);
  const etaH = s => { if (!s || strict) return Infinity; let d = pd(s); if (d < start) return 0; while (!work(d)) d.setDate(d.getDate() + 1); const i = dayIdx[ds(d)]; return i == null ? Infinity : i * 8; };
  const keep = SCH; let wFree = 0; const hands = Array.from({length: N}, (_, k) => ({k, free: 0})); SCH = {};
  // welder-needed hands jobs first, like the old Now view
  const Wopen = ORDER.filter(i => BY[i].lane === 'W' && live(BY[i])); const need = new Set(); Wopen.slice(0, 4).forEach(id => anc(id).forEach(a => need.add(a)));
  // Take whichever job can start first (ties: list order), so a job that waits weeks for a delivery
  // does not hold the welder or a person while later jobs in the list are ready.
  let left = [...ORDER];
  while (left.length) {
    hands.sort((a, b) => a.free - b.free || a.k - b.k);
    const rest = []; let best = null;
    for (const id of left) {
      const j = BY[id];
      if (isDone(id) || j.cancel) { SCH[id] = {s: 0, f: 0}; continue; }
      if (j.paused) { SCH[id] = {s: Infinity, f: Infinity}; continue; }
      if (j.dep.some(d => !SCH[d])) { rest.push(id); continue; }
      let e = 0; for (const d of j.dep) e = Math.max(e, SCH[d].f);
      if (j.lane === 'X') { const f = Math.max(e, etaH(eta(j))); SCH[id] = {s: f, f}; continue; }
      if (e === Infinity) { SCH[id] = {s: Infinity, f: Infinity}; continue; }
      const k = Math.min(j.ppl || 1, N), s = Math.max(e, j.lane === 'W' ? wFree : hands[k - 1].free);
      if (!best || s < best.s) best = {id, j, k, s};
      rest.push(id);
    }
    left = rest; if (!best) continue;
    const {id, j, k, s} = best, f = s + j.hrs;
    if (j.lane === 'W') { wFree = f; SCH[id] = {s, f, lanes: ['W']}; }
    else { const used = hands.slice(0, k); used.forEach(h => h.free = f); SCH[id] = {s, f, lanes: used.map(h => h.k)}; }
    left = left.filter(x => x !== id);
  }
  if (strict) { const out = SCH; SCH = keep; return out; }
  SCH._day = h => h === Infinity ? null : pd(days[Math.min(days.length - 1, Math.floor(Math.max(0, h - 1e-6) / 8))]);
  SCH._need = need;
}
function when(id) { const s = SCH[id]; if (!s) return ''; if (isDone(id)) return 'done'; if (BY[id].cancel) return 'cancelled'; if (BY[id].paused) return 'on hold'; if (s.f === Infinity) return 'no date yet'; return fmt(SCH._day(s.f)); }

// ================= small render helpers =================
const nameOf = r => r?.by || '';
function chk(j) { const on = isDone(j.id); return `<button class="chk${on ? ' on' : ''}" data-t="${esc(j.id)}" aria-label="${on ? 'Mark not done' : 'Mark done'}: ${esc(j.t)}">${on ? '✓' : ''}</button>`; }
function stTxt(j) {
  const s = status(j);
  if (s === 'D') { const r = state[j.id]; return `<span class="st sD">Done${r.by ? ' by ' + esc(r.by) : ''}${r.at ? ' · ' + esc(new Date(r.at).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})) : ''}</span>`; }
  if (s === 'X') { const e = eta(j); return `<span class="st sX">Waiting${e ? ' · expected ' + esc(fmt(pd(e))) : ' · no date'}</span>`; }
  if (s === 'C') return `<span class="st sC">Cancelled</span>`;
  if (s === 'P') return `<span class="st sP">On hold</span>`;
  if (s === 'R') return `<span class="st sR">Ready now</span>`;
  return `<span class="st sB">Not ready${blockers(j).size ? ': waiting for parts' : ''}</span>`;
}
// Why a job can't start: the deliveries and decisions it waits for, in words, then the jobs before it.
function notYet(j) {
  if (status(j) !== 'B') return '';
  const wait = [...blockers(j)].map(d => BY[d]), before = j.dep.filter(d => !ok(d) && BY[d].lane !== 'X');
  const day = x => x.paused ? 'on hold' : eta(x) ? 'expected ' + fmt(pd(eta(x))) : 'no date yet';
  return `<div class="why wB"><b>Can't start yet.</b>${wait.length ? ` Not here yet:<ul>${wait.map(x => `<li><a data-go="${esc(x.id)}">${esc(x.t)}</a> (${esc(day(x))})</li>`).join('')}</ul>` : ''}${before.length ? ` Do first: ${before.map(d => `<a data-go="${esc(d)}">${esc(d)} ${esc(BY[d].t)}</a>`).join(', ')}.` : ''}</div>`;
}
function why(j) { const r = j.cancel || j.paused; return r && !isDone(j.id) ? `<div class="why ${j.cancel ? 'wC' : 'wP'}">${esc(r)}</div>` : notYet(j);
}
function ops(j) { const v = VIZ[j.id]; if (!v) return ''; return [...new Set(v.anims.map(a => OPNAME[a.t] || a.t))].map(o => `<span class="op">${esc(o)}</span>`).join(''); }
function card(j, big) {
  const isOpen = big || openCards.has(j.id), s = status(j);
  let h = `<div class="card${big ? ' big' : ''}${s === 'D' ? ' done' : ''}${s === 'C' || s === 'P' ? ' held' : ''}" id="c-${esc(j.id)}"><div class="top">${chk(j)}<div class="tt"><div class="t" data-o="${esc(j.id)}">${esc(j.id)} · ${esc(j.t)}</div><div class="meta"><span class="tag t${j.lane}">${LANE[j.lane]}</span>${j.lane !== 'X' ? `<span>${j.hrs} h${j.ppl > 1 ? ' · ' + j.ppl + ' people' : ''}</span>` : ''}${j.hold ? '<span class="tag tX">Hold point</span>' : ''}${j.flag ? '<span class="tag tX">Open item</span>' : ''}${stTxt(j)}<span>${s !== 'D' ? 'Proj. ' + esc(when(j.id)) : ''}</span></div></div><button class="show" data-play="${esc(j.id)}" title="Show this job on the 3D model">▶ 3D</button></div>` + why(j);
  if (isOpen) h += detail(j);
  return h + `</div>`;
}
function detail(j) {
  let h = `<div class="det">`;
  if (j.steps.length) h += `<ol>${j.steps.map(x => `<li>${esc(x)}</li>`).join('')}</ol>`;
  if (j.weld.length) h += `<div class="scroll"><table class="stack"><thead><tr><th>Joint</th><th>Weld</th><th>How many</th></tr></thead><tbody>${j.weld.map(w => `<tr><td>${esc(w.j)}</td><td><b>${esc(w.s)}</b></td><td>${esc(w.n)}</td></tr>`).join('')}</tbody></table></div>`;
  if (j.check) h += `<div class="box"><b>Done when:</b> ${esc(j.check)}</div>`;
  if (j.safety) h += `<div class="box s"><b>Safety:</b> ${esc(j.safety)}</div>`;
  if (j.flag) h += `<div class="box f"><b>Open item:</b> ${esc(j.flag)}</div>`;
  if (VIZ[j.id]?.note) h += `<div class="box f"><b>About the 3D view:</b> ${esc(VIZ[j.id].note)}</div>`;
  if (j.dep.length) h += `<div class="deps">Needs: ${j.dep.map(d => `<a data-go="${esc(d)}" class="${ok(d) ? 'ok' : ''}">${esc(d)} ${esc(BY[d].t)}${isDone(d) ? ' ✓' : BY[d].cancel ? ' (cancelled)' : BY[d].paused ? ' (on hold)' : ''}</a>`).join(' · ')}</div>`;
  const nx = JOBS.filter(x => x.dep.includes(j.id)); if (nx.length) h += `<div class="deps">Unlocks: ${nx.map(x => `<a data-go="${esc(x.id)}">${esc(x.id)}</a>`).join(', ')}</div>`;
  const keys = [...new Set((VIZ[j.id]?.hl || []).map(i => D.bodies[i]?.k || null).filter(Boolean))];
  if (keys.length) h += `<div class="deps">Parts: ${keys.map(k => `<a data-part="${esc(k)}">${esc(k)}</a>`).join(' ')}</div>`;
  if (j.lane === 'X') h += `<div class="wait"><label for="e-${esc(j.id)}" class="small">Expected date</label><input type="date" id="e-${esc(j.id)}" data-eta="${esc(j.id)}" value="${esc(eta(j))}"></div>`;
  h += `<textarea class="note" data-n="${esc(j.id)}" placeholder="Notes, measurements, who did it">${esc(state[j.id]?.note || '')}</textarea></div>`;
  return h;
}

// ================= thumbnails for lane cards =================
const thumbs = {}; let thumbQ = [], thumbBusy = false;
function thumbKey(id) { return id + ':' + builtFor(id).length; }
function thumbImg(id) { const k = thumbKey(id); if (thumbs[k]) return `<img class="thumb" src="${thumbs[k]}" alt="">`; if (!thumbQ.includes(id)) thumbQ.push(id); return `<div class="thumb ph" data-th="${esc(id)}">loading 3D…</div>`; }
function runThumbs() {
  if (thumbBusy || !thumbQ.length || !viewer || view === 'job' || view === 'parts' || view === 'build') return;
  thumbBusy = true;
  setTimeout(() => {
    if (view === 'job' || view === 'parts' || view === 'build') { thumbBusy = false; return; } // a 3D page opened meanwhile: a snapshot now would undo its camera
    const id = thumbQ.shift(); try { thumbs[thumbKey(id)] = viewer.snapshot(VIZ[id], builtFor(id)); } catch (e) { console.warn(e); }
    $$(`[data-th="${CSS.escape(id)}"]`).forEach(el => { const i = document.createElement('img'); i.className = 'thumb'; i.src = thumbs[thumbKey(id)] || ''; el.replaceWith(i); });
    thumbBusy = false; runThumbs();
  }, 30);
}

// ================= views =================
function laneCard(j, extra = '') {
  return `<div class="lc ${extra.includes('>Now<') ? 'now' : status(j) === 'R' ? '' : 'later'}" data-play="${esc(j.id)}">${thumbImg(j.id)}<div class="lcb"><div class="lct">${chk(j)}<div><b>${esc(j.id)}</b> ${esc(j.t)}</div></div><div class="meta"><span>${j.hrs} h${j.ppl > 1 ? ' · ' + j.ppl + ' people' : ''}</span>${ops(j)}${extra}</div></div></div>`;
}
function heldNote() {
  const P = JOBS.filter(j => j.paused && !isDone(j.id)), C = JOBS.filter(j => j.cancel && !isDone(j.id));
  if (!P.length && !C.length) return '';
  return `<p class="heldnote"><b>${P.length} jobs on hold</b> and <b>${C.length} cancelled</b>. They stay in the list, marked with the reason, and are left out of the columns below. <a data-hold="P">See jobs on hold</a> · <a data-hold="C">See cancelled</a></p>`;
}
function nowPlan() {
  const N = settings.hands;
  const Wq = ORDER.map(i => BY[i]).filter(j => j.lane === 'W' && live(j));
  const curW = Wq.find(j => status(j) === 'R');
  const lanes = Array.from({length: N}, () => []);
  const NS = schedule(true);
  for (const id of ORDER) { const s = NS[id]; if (!s?.lanes || isDone(id) || BY[id].lane !== 'H' || s.s === Infinity) continue; s.lanes.forEach(k => lanes[k]?.push(id)); }
  lanes.forEach(l => l.sort((a, b) => NS[a].s - NS[b].s));
  const nowJobs = [...new Set([curW?.id, ...lanes.map(l => l.find(id => status(BY[id]) === 'R'))].filter(Boolean))];
  return {N, Wq, curW, lanes, NS, nowJobs};
}
function vNow() {
  const {N, Wq, curW, lanes, NS, nowJobs} = nowPlan();
  const readyH = ORDER.map(i => BY[i]).filter(j => j.lane === 'H' && status(j) === 'R');
  let h = `<div class="pagehead"><div><h1>Today: ${nowJobs.length} job${nowJobs.length === 1 ? '' : 's'} can run at once</h1><p class="lead">One column per person. Tap a card to watch the job in 3D; tick the square when it's done and the next job slides up.</p></div>
    <label class="hands">Free hands on site <select id="hands">${[1, 2, 3, 4, 5, 6, 8, 10].map(k => `<option${k == N ? ' selected' : ''}>${k}</option>`).join('')}</select></label></div>${heldNote()}`;
  h += `<div class="lanes" style="--n:${N + 1}">`;
  // welder lane
  h += `<section class="lane w"><h3><i style="background:var(--red)"></i>Welder</h3>`;
  if (curW) h += laneCard(curW, '<span class="tag tW">Now</span>');
  else { const w = Wq[0]; h += `<div class="empty"><b>The welder has nothing ready.</b>${w ? ` Next weld ${esc(w.id)} waits on ${w.dep.filter(d => !ok(d)).map(d => `<a data-play="${esc(d)}">${esc(d)}</a>`).join(', ')}.` : ' All welds done.'}</div>`; }
  // only welds whose parts are here; the first one that waits for a delivery gets a line of text, not a card
  Wq.filter(j => j !== curW && !blockers(j).size).slice(0, 4).forEach(j => h += laneCard(j, `<span class="mut">${esc(status(j) === 'R' ? 'ready' : 'after ' + j.dep.filter(d => !ok(d)).join(', '))}</span>`));
  const late = Wq.find(j => blockers(j).size);
  if (late) h += `<div class="empty">Later welds wait for parts. Next is <a data-play="${esc(late.id)}">${esc(late.id)} ${esc(late.t)}</a>, which needs: ${[...blockers(late)].map(d => esc(BY[d].t) + (eta(BY[d]) ? ' (expected ' + esc(fmt(pd(eta(BY[d])))) + ')' : '')).join('; ')}.</div>`;
  h += `</section>`;
  for (let k = 0; k < N; k++) {
    const l = lanes[k]; const first = l[0];
    h += `<section class="lane"><h3><i style="background:var(--blue)"></i>Hands ${k + 1}</h3>`;
    if (!l.length) h += `<div class="empty">Nothing scheduled. ${readyH.length ? 'Help on a job in another column.' : 'Everything left waits on a delivery or the welder.'}</div>`;
    l.slice(0, 4).forEach((id, i) => { const j = BY[id]; const others = (NS[id].lanes || []).filter(x => x !== k).map(x => 'Hands ' + (x + 1));
      const tag = i === 0 && status(j) === 'R' ? '<span class="tag tH">Now</span>' : `<span class="mut">${status(j) === 'R' ? 'next' : 'after ' + esc(j.dep.filter(d => !ok(d)).join(', '))}</span>`;
      h += laneCard(j, tag + (others.length ? `<span class="mut">with ${others.join(', ')}</span>` : '') + (SCH._need.has(id) ? '<span class="tag tW">Welder needs this</span>' : '')); });
    h += `</section>`;
  }
  h += `</div>`;
  const X = ORDER.map(i => BY[i]).filter(j => j.lane === 'X' && live(j)).map(j => [j, JOBS.filter(k => !isDone(k.id) && blockers(k).has(j.id)).length]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 8);
  h += `<h3>Biggest things we are waiting on</h3><div class="waitgrid">${X.map(([j, n]) => `<div class="card"><div class="top">${chk(j)}<div class="tt"><div class="t" data-go="${esc(j.id)}">${esc(j.t)}</div><div class="meta">${stTxt(j)}<span>holds up ${n} jobs</span></div></div></div></div>`).join('')}</div>`;
  return h;
}
const CHIPS = [['', 'All'], ['R', 'Ready now'], ['W', 'Welder queue'], ['H', 'Free hands'], ['X', 'Waiting on'], ['F', 'Open questions'], ['P', 'On hold'], ['C', 'Cancelled'], ['D', 'Done'], ['WL', 'Weld list']];
function chipTest(j, c) {
  const s = status(j);
  switch (c) { case 'R': return s === 'R'; case 'W': return j.lane === 'W' && s !== 'C'; case 'H': return j.lane === 'H' && s !== 'C'; case 'X': return j.lane === 'X' && s !== 'C';
    case 'F': return !!j.flag && s !== 'D' && s !== 'C'; case 'P': return s === 'P'; case 'C': return s === 'C'; case 'D': return s === 'D'; default: return true; }
}
function vAll() {
  const count = c => c === 'WL' ? JOBS.reduce((a, j) => a + j.weld.length, 0) : JOBS.filter(j => chipTest(j, c)).length;
  let h = `<div class="pagehead"><div><h1>Jobs</h1><p class="lead">Every build job in order. Tap a title for its steps, ▶ 3D to watch it, the square to tick it off.</p></div></div>
  <div class="toolbar"><div class="chips">${CHIPS.map(([c, n]) => `<button class="chip${filt.chip === c ? ' on' : ''}" data-chip="${c}">${n}<span>${count(c)}</span></button>`).join('')}</div>
  <div class="tf"><select id="fp" aria-label="Phase"><option value="">All phases</option>${D.phases.map(p => `<option value="${p.k}">${esc(p.n)}</option>`).join('')}</select><input id="fq" type="search" placeholder="Search jobs, parts, steps" aria-label="Search"></div></div>`;
  if (filt.chip === 'WL') return h + vWelds();
  const q = filt.q.toLowerCase();
  if (filt.chip === 'X') h += `<p class="lanehead">Orders, deliveries and decisions. Tick when it's on site or decided; set the expected date and the projected dates move.</p>`;
  if (filt.chip === 'P' || filt.chip === 'C') h += heldNote();
  let any = false;
  for (const p of D.phases) {
    if (filt.ph && filt.ph !== p.k) continue;
    const all = JOBS.filter(j => j.ph === p.k && !j.cancel), dn = all.filter(j => isDone(j.id)).length;
    const js = ORDER.map(i => BY[i]).filter(j => j.ph === p.k && chipTest(j, filt.chip) && (!q || JSON.stringify(j).toLowerCase().includes(q)));
    if (!js.length) continue; any = true;
    h += `<section class="ph"><div class="phh"><h3>${esc(p.n)}</h3><span class="pct">${dn} / ${all.length} done</span></div><div class="bar"><i style="width:${all.length ? dn / all.length * 100 : 0}%"></i></div><p class="small mut">${esc(p.d)}</p>${js.map(j => card(j)).join('')}</section>`;
  }
  return h + (any ? '' : `<div class="empty big">No jobs match.</div>`);
}
function vWelds() { let rows = [], n = 0; for (const id of ORDER) { const j = BY[id]; for (const w of j.weld) { n++; rows.push(`<tr><td>${n}</td><td><a data-play="${esc(j.id)}">${esc(j.id)} ▶</a></td><td>${esc(w.j)}</td><td><b>${esc(w.s)}</b></td><td>${esc(w.n)}</td><td>${isDone(j.id) ? '<span class="st sD">Done</span>' : esc(when(j.id))}</td></tr>`); } }
  return `<p class="lanehead"><b>Weld list, in the order they get welded.</b> GMAW, ER70S-6, fillets only; 5/16 in is the largest single pass. A row is done when its job is ticked.</p><div class="scroll"><table class="stack"><thead><tr><th>#</th><th>Job</th><th>Joint</th><th>Weld</th><th>How many</th><th>Status / proj.</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`; }
function vPlan() {
  const gates = GATES.map(([g, id, t]) => { const j = BY[id], d = isDone(id), w = when(id); return `<div class="gate${d ? ' d' : j.paused ? ' p' : ''}" data-go="${id}"><div class="gd"></div><b>${g}</b><span>${esc(t)}</span><em>${esc(d ? 'done' : w)}</em></div>`; }).join('');
  const X = ORDER.map(i => BY[i]).filter(j => j.lane === 'X' && live(j)).map(j => [j, JOBS.filter(k => !isDone(k.id) && blockers(k).has(j.id)).length]).sort((a, b) => b[1] - a[1]);
  const F = ORDER.map(i => BY[i]).filter(j => j.flag && live(j));
  return `<div class="pagehead"><div><h1>Plan</h1><p class="lead">Milestones, projected dates, what we're waiting on and what's still undecided.</p></div></div>
   <div class="gates">${gates}</div>
   <div class="cols2"><div>${vDates()}<h3>Open questions (${F.length})</h3>${F.map(j => `<div class="qrow"><a data-go="${esc(j.id)}">${esc(j.id)}</a><span>${esc(j.flag)}</span></div>`).join('')}</div>
   <div><h3>Waiting on (${X.length})</h3><p class="lanehead">Biggest blockers first. Tick when it arrives or is decided.</p>${X.map(([j, n]) => card(j).replace('<div class="meta">', `<div class="meta"><span class="tag tX">holds up ${n}</span>`)).join('')}</div></div>`;
}
function vDates() {
  const N = settings.hands;
  let h = `<h3>Projected dates</h3><p class="lanehead">Weekdays only (no Dec 24-25 or Jan 1), 8 hours a day, one welder and <label>free hands on site: <select id="hands">${[1, 2, 3, 4, 5, 6, 8, 10].map(k => `<option${k == N ? ' selected' : ''}>${k}</option>`).join('')}</select></label>. Hours per job are rough estimates. Waiting items use their expected dates; one with no date holds everything after it.</p>`;
  h += `<div class="scroll"><table class="stack"><thead><tr><th>Phase</th><th>Jobs left</th><th>Welder hours left</th><th>Projected finish</th></tr></thead><tbody>`;
  for (const p of D.phases) { const js = JOBS.filter(j => j.ph === p.k && live(j)); const f = Math.max(0, ...js.map(j => SCH[j.id]?.f ?? 0)); h += `<tr><td>${esc(p.n)}</td><td>${js.length}</td><td>${js.filter(j => j.lane === 'W').reduce((a, j) => a + j.hrs, 0).toFixed(1)}</td><td>${js.length ? (f === Infinity ? 'no date yet' : esc(fmt(SCH._day(f)))) : 'done'}</td></tr>`; }
  return h + `</tbody></table></div>`;
}

// ---------- job player (3D) ----------
function jobList() {
  const q = ($('#jq')?.value || '').toLowerCase(), only = $('#jonly')?.value || 'open';
  let h = `<div class="jlf"><input id="jq" type="search" placeholder="Search jobs" value="${esc(q)}"><select id="jonly"><option value="open"${only === 'open' ? ' selected' : ''}>Not done</option><option value="ready"${only === 'ready' ? ' selected' : ''}>Ready now</option><option value="held"${only === 'held' ? ' selected' : ''}>On hold / cancelled</option><option value="all"${only === 'all' ? ' selected' : ''}>All jobs</option></select></div>`;
  let ph = '';
  for (const id of ORDER) {
    const j = BY[id], s = status(j);
    if (only === 'open' && (s === 'D' || s === 'C')) continue; if (only === 'ready' && s !== 'R') continue; if (only === 'held' && s !== 'P' && s !== 'C') continue;
    if (q && !(j.id + ' ' + j.t).toLowerCase().includes(q)) continue;
    if (j.ph !== ph) { ph = j.ph; h += `<div class="grp">${esc(PH[ph].n)}</div>`; }
    h += `<div class="ji s${s}${id === curJob ? ' sel' : ''}" data-play="${esc(id)}"><i class="ld l${j.lane}"></i><span class="k">${esc(id)}</span><span>${esc(j.t)}${s === 'P' ? ' <em class="htag">on hold</em>' : s === 'C' ? ' <em class="htag c">cancelled</em>' : s === 'B' ? ` <em class="htag b">${blockers(j).size ? 'waiting for parts' : 'not ready'}</em>` : s === 'R' ? ' <em class="htag r">ready</em>' : ''}</span></div>`;
  }
  return h;
}
function playJob(id) {
  curJob = id; const j = BY[id], v = VIZ[id];
  if (view !== 'job') setView('job', false);
  location.hash = 'job/' + id;
  $('#left').innerHTML = jobList(); bindLeft();
  const sel = $('.ji.sel'); sel && sel.scrollIntoView({block: 'nearest'});
  viewer.showJob(v, builtFor(id)); viewer.playing = true; $('#pp').textContent = '❚❚';
  const steps = v.anims.map((a, i) => `<button class="stp" data-stp="${i}"><b>${i + 1}</b> ${esc(OPNAME[a.t] || a.t)}${a.label ? ': ' + esc(a.label) : ''}</button>`).join('');
  $('#steps').innerHTML = steps;
  const s = status(j);
  $('#right').innerHTML = `<div class="jh">${chk(j)}<div><div class="sub">${esc(PH[j.ph].n)}</div><h2>${esc(j.id)} · ${esc(j.t)}</h2><div class="meta"><span class="tag t${j.lane}">${LANE[j.lane]}</span>${j.lane !== 'X' ? `<span>${j.hrs} h${j.ppl > 1 ? ' · ' + j.ppl + ' people' : ''}</span>` : ''}${j.hold ? '<span class="tag tX">Hold point</span>' : ''}${stTxt(j)}${s !== 'D' ? `<span>Proj. ${esc(when(id))}</span>` : ''}</div></div></div>
    ${why(j)}<div class="legend3"><span><i style="background:#f26b1d"></i>this job</span><span><i style="background:#7f93a8"></i>already built</span><span><i style="background:#dfe5eb;border:1px solid #b8c2cc"></i>rest of the machine</span></div>` + detail(j);
  bindRight(); setPane('right'); toTop();
}
viewerStepHook = (i, sub, frac) => {
  $$('.stp').forEach((b, k) => b.classList.toggle('on', k === i));
  const lab = $('#sublab'); if (lab) lab.textContent = sub || '';
  const sl = $('#scrub'); if (sl && !sl.matches(':active')) sl.value = Math.round(frac * 1000);
};
var viewerStepHook;

// ---------- parts ----------
function partners(k) { const p = PARTS[k]; const s = new Set(p.weldTo); for (const q of Object.values(PARTS)) if (q.weldTo.includes(k)) s.add(q.key); s.delete(k); return [...s]; }
const jobsOfPart = {};
function partList() {
  const q = ($('#pq')?.value || '').toLowerCase(); let h = `<div class="jlf"><input id="pq" type="search" placeholder="Search part number, name, stock" value="${esc(q)}"></div>`;
  const groups = {}; for (const p of Object.values(PARTS)) (groups[p.grp] ??= []).push(p);
  for (const [g, list] of Object.entries(groups)) {
    const f = list.filter(p => (showGone || !p.gone) && (!q || JSON.stringify(p).toLowerCase().includes(q))); if (!f.length) continue;
    h += `<div class="grp"><i class="sw" style="background:${GROUPS[g]}"></i>${esc(g)}</div>`;
    for (const p of f) h += `<div class="ji${p.key === curPart ? ' sel' : ''}" data-part="${esc(p.key)}"><span class="k">${/^[A-Z]{2}-\d/.test(p.key) ? esc(p.key) : ''}</span><span>${esc(p.name)}${p.pending ? ' <span class="tag tX">pending</span>' : ''}${p.gone ? ' <em class="htag c">removed</em>' : ''}</span><span class="q">×${p.qty}</span></div>`;
  }
  const ng = Object.values(PARTS).filter(p => p.gone).length;
  return h + `<p class="pane small"><a data-gone>${showGone ? 'Hide' : 'Show'} the ${ng} parts removed in the Dec 20 redesign</a></p>`;
}
let showGone = false;
function showPart(k) {
  curPart = k; if (view !== 'parts') setView('parts', false); location.hash = 'parts/' + encodeURIComponent(k);
  const p = PARTS[k], pr = partners(k);
  viewer.showPart(k, pr);
  $('#left').innerHTML = partList(); bindLeft(); const it = $('.ji.sel'); it && it.scrollIntoView({block: 'nearest'});
  const js = (jobsOfPart[k] || []).map(id => BY[id]);
  $('#right').innerHTML = `<h2>${esc(p.name)}</h2><div class="sub">${/^[A-Z]{2}-\d/.test(k) ? esc(k) + ' · ' : ''}${esc(p.grp)} · qty ${p.qty}</div>${p.pending ? `<div class="box f">${esc(p.status || 'Pending')}</div>` : ''}
    <dl><dt>What it is</dt><dd>${esc(p.what)}</dd><dt>Made from</dt><dd>${esc(p.stock)}</dd><dt>BOM line · supplier</dt><dd>${esc(p.bom)} · ${esc(p.supplier)}</dd><dt>How it arrives</dt><dd>${esc(p.make)}</dd><dt>What we do to it</dt><dd>${esc(p.work)}</dd><dt>Where it goes and how it's joined</dt><dd>${esc(p.joins)}</dd>
    ${pr.length ? `<dt>Welded or bolted to (blue)</dt><dd>${pr.map(x => `<a class="chip" data-part="${esc(x)}">${esc(x)}</a>`).join(' ')}</dd>` : ''}
    ${p.notes ? `<dt>Notes</dt><dd>${esc(p.notes)}</dd>` : ''}
    <dt>Jobs on this part (${js.length})</dt><dd>${js.map(j => `<div class="pj s${status(j)}"><a data-play="${esc(j.id)}">▶ ${esc(j.id)} ${esc(j.t)}</a> <span class="mut">${status(j) === 'D' ? 'done' : status(j) === 'C' ? 'cancelled' : status(j) === 'P' ? 'on hold' : status(j) === 'R' ? 'ready now' : esc(when(j.id))}</span></div>`).join('') || '<span class="mut">None</span>'}</dd></dl>`;
  bindRight();
  setPane('right'); toTop();
}

// ================= Build view: the machine coming together =================
let SEQ = [], SEQI = {}, INTRO = [], INTROJOB = [], buildS = 0, replay = false, replaySpeed = 1, hideFuture = false, flyAt = {}, prevDoneBodies = null, focusTimer = 0;
function buildIntro() {
  SEQ = ORDER.filter(id => !BY[id].cancel); SEQ.forEach((id, i) => SEQI[id] = i);
  const n = viewer.meshes.length; INTRO = new Array(n).fill(Infinity); INTROJOB = new Array(n).fill(null);
  for (const pass of [1, 2]) for (const id of SEQ) {
    const v = VIZ[id]; if (!v || (pass === 1 && !v.anims.some(a => BUILD_ANIMS.has(a.t)))) continue;
    for (const bi of v.hl) if (bi < n && INTRO[bi] === Infinity) { INTRO[bi] = SEQI[id]; INTROJOB[bi] = id; }
  }
}
const bodyDone = bi => !!INTROJOB[bi] && isDone(INTROJOB[bi]);
function partsBuilt() {
  if (!viewer || !INTROJOB.length) return {n: 0, tot: 0};
  let n = 0, tot = 0; viewer.meshes.forEach((m, bi) => { if (m.userData.ph || !INTROJOB[bi]) return; tot++; if (bodyDone(bi)) n++; }); return {n, tot};
}
function hotBodies() { const s = new Set(); for (const id of nowPlan().nowJobs) for (const bi of VIZ[id]?.hl || []) s.add(bi); return s; }
function doneMap() {
  const d = viewer.meshes.map((m, bi) => bodyDone(bi));
  if (prevDoneBodies) d.forEach((v, bi) => { if (v && !prevDoneBodies[bi]) flyAt[bi] = performance.now(); });
  prevDoneBodies = d; return d;
}
function enterBuild() {
  viewer.setBuild({intro: INTRO, done: doneMap(), fly: flyAt, hot: hotBodies(), hideFuture, live: !replay, s: buildS, onFrame: dt => replayTick(dt)});
  viewer.frame(viewer.meshes.filter(m => !m.userData.ph), [1.15, .62, -1.25], .92);
  renderBuild(true);
}
function replayTick(dt) {
  if (!replay) return;
  buildS += dt * 5 * replaySpeed; if (buildS >= SEQ.length + 2) { buildS = SEQ.length + 2; replay = false; renderBuild(); return; }
  viewer.build.s = buildS; updateBar();
}
function stopReplay() { if (!replay && viewer?.build?.live !== false) return; replay = false; if (viewer?.build) { viewer.build.live = true; } renderBuild(); }
function buildAction(a, el) {
  const B = viewer.build; if (!B) return;
  if (a === 'play') { if (replay) { replay = false; } else { if (B.live || buildS >= SEQ.length + 1) buildS = 0; replay = true; B.live = false; } }
  else if (a === 'live') { replay = false; B.live = true; }
  else if (a === 'seek') { replay = false; B.live = false; buildS = +el.dataset.i + 1.5; B.s = buildS; }
  renderBuild();
}
function focusPhase(k) {
  const ids = SEQ.filter(id => BY[id].ph === k), set = new Set(); ids.forEach(id => (VIZ[id]?.hl || []).forEach(bi => set.add(bi)));
  const ms = [...set].map(bi => viewer.meshes[bi]).filter(Boolean); if (!ms.length) return;
  viewer.frame(ms, null, 1.1); viewer.build.hot = set; clearTimeout(focusTimer);
  focusTimer = setTimeout(() => { if (viewer.build) viewer.build.hot = hotBodies(); }, 2600);
  $$('.bph').forEach(e => e.classList.toggle('sel', e.dataset.phase === k));
}
function seqStatus(id) { const s = status(BY[id]); return s; }
function updateBar() {
  const B = viewer.build; if (!B) return;
  const i = Math.max(0, Math.min(SEQ.length - 1, Math.floor(buildS - 1)));
  const lab = $('#bblab'); if (!lab) return;
  if (B.live) { if ($('#hud .replay')) renderHud(); lab.innerHTML = `<b>Today</b> · parts in place are solid, <span class="k hot">orange</span> = being worked on now, faint = still to come`; }
  else {
    let n = 0, tot = 0; viewer.meshes.forEach((m, bi) => { if (m.userData.ph || !INTROJOB[bi]) return; tot++; if (INTRO[bi] + 1.5 <= buildS) n++; });
    const pct = tot ? Math.round(n / tot * 100) : 0, jj = BY[SEQ[i]];
    $('#hud').innerHTML = `<div class="hudc replay"><div class="big">${pct}<small>%</small></div><div><b>Replay: step ${i + 1} of ${SEQ.length}</b><span>${esc(PH[jj.ph].n)} · ${n} of ${tot} parts in place</span></div></div>`;
    const j = jj; lab.innerHTML = `<b>Step ${i + 1} of ${SEQ.length}</b> · ${esc(PH[j.ph].n)} · <a data-play="${esc(j.id)}">${esc(j.id)} ${esc(j.t)}</a>`; }
  const cur = $('#bbcur'); if (cur) cur.style.left = (B.live ? -10 : (buildS - 1) / SEQ.length * 100) + '%';
  const pp = $('[data-bb=play]'); if (pp) pp.innerHTML = replay ? '❚❚ Pause' : '▶ Replay the build';
}
function renderHud() {
  const pb = partsBuilt(), pct = pb.tot ? Math.round(pb.n / pb.tot * 100) : 0;
  $('#hud').innerHTML = `<div class="hudc"><div class="big">${pct}<small>%</small></div><div><b>Shamir V2 is ${pct}% built</b><span>${pb.n} of ${pb.tot} parts in place · ${JOBS.filter(j => isDone(j.id)).length} jobs done</span></div></div>`;
}
function renderBuild(first) {
  if (!viewer || !viewer.build) return;
  const B = viewer.build; B.done = doneMap(); B.hot = hotBodies(); B.hideFuture = hideFuture; B.live = !replay && B.live !== false ? true : B.live;
  // phase progress (left)
  head();
  const phs = D.phases.filter(p => JOBS.some(j => j.ph === p.k && !j.cancel)).map(p => { const js = JOBS.filter(j => j.ph === p.k && !j.cancel); const dn = js.filter(j => isDone(j.id)).length; const held = js.filter(j => j.paused && !isDone(j.id)).length; const ready = js.filter(j => status(j) === 'R').length;
    const st = dn === js.length ? 'done' : held === js.length - dn ? 'held' : ready ? 'now' : dn ? 'part' : 'todo';
    return `<button class="bph ${st}" data-phase="${p.k}"><span class="bn">${esc(p.n.replace(/^\d+\.\s*/, ''))}</span><span class="bc">${dn}/${js.length}</span><span class="bbar"><i style="width:${js.length ? dn / js.length * 100 : 0}%"></i></span>${st === 'now' ? `<em>${ready} ready</em>` : st === 'held' ? '<em class="h">on hold</em>' : ''}</button>`; }).join('');
  $('#left').innerHTML = `<div class="pane"><h2>Build stages</h2><p class="mut small">Tap a stage to see its parts on the machine.</p>${phs}</div>`;
  // right: ready now + recently done
  const {curW, lanes, nowJobs} = nowPlan();
  const recent = Object.entries(state).filter(([id, r]) => r.done && BY[id]).sort((a, b) => (b[1].at || 0) - (a[1].at || 0)).slice(0, 5);
  const mini = j => `<div class="mini" data-play="${esc(j.id)}">${chk(j)}<div><b>${esc(j.id)}</b> ${esc(j.t)}<span class="mut">${LANE[j.lane]} · ${j.hrs} h${j.ppl > 1 ? ' · ' + j.ppl + ' people' : ''}</span></div><span class="go">▶</span></div>`;
  $('#right').innerHTML = `<div class="pane"><h2>Can start now</h2><p class="mut small">${nowJobs.length} jobs at once: ${curW ? 'the welder and ' : ''}${nowJobs.length - (curW ? 1 : 0)} free hands. <a data-go-now>Full board →</a></p>${nowJobs.map(id => mini(BY[id])).join('') || '<div class="empty">Nothing is ready. See Plan for what we are waiting on.</div>'}
    <h3>Just finished</h3>${recent.map(([id, r]) => `<div class="mini done" data-play="${esc(id)}"><span class="chk on">✓</span><div><b>${esc(id)}</b> ${esc(BY[id].t)}<span class="mut">${r.by ? esc(r.by) + ' · ' : ''}${r.at ? esc(new Date(r.at).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})) : ''}</span></div></div>`).join('') || '<p class="mut small">Nothing ticked yet.</p>'}</div>`;
  // HUD
  renderHud();
  // bottom bar: one tick per job in build order
  const segs = SEQ.map((id, i) => { const s = seqStatus(id); return `<i class="s${s}" data-bb="seek" data-i="${i}" title="${esc(id + ' ' + BY[id].t)}"></i>`; }).join('');
  $('#buildbar').innerHTML = `<div class="bbrow"><button class="btn pri" data-bb="play">▶ Replay the build</button><button class="btn ghost${B.live ? ' on' : ''}" data-bb="live">● Today</button>
    <label class="tgl"><input type="checkbox" id="bhide"${hideFuture ? ' checked' : ''}> Hide parts not built yet</label>
    <select id="bspd" aria-label="Replay speed">${[[.5, 'Slow'], [1, 'Normal'], [2, 'Fast'], [4, 'Very fast']].map(([v, n]) => `<option value="${v}"${v == replaySpeed ? ' selected' : ''}>${n}</option>`).join('')}</select>
    <span id="bblab" class="bblab"></span></div>
    <div class="seq">${segs}<div id="bbcur"></div></div>
    <div class="seqkey"><span><i class="sD"></i>done</span><span><i class="sR"></i>ready now</span><span><i class="sB"></i>later</span><span><i class="sX"></i>waiting on delivery or decision</span><span><i class="sP"></i>on hold (redesign)</span></div>`;
  updateBar();
}
// ================= shell =================
function head() {
  const dn = JOBS.filter(j => isDone(j.id)).length, tot = JOBS.filter(j => !j.cancel).length;
  const pb = partsBuilt(), pct = pb.tot ? Math.round(pb.n / pb.tot * 100) : 0;
  countdown();
  $('#hstat').innerHTML = `<div class="ring" style="--p:${pct}"><span>${pct}%</span></div><div><b>${pb.n} of ${pb.tot} parts in place</b><span>${dn} of ${tot} jobs done · ${JOBS.filter(j => status(j) === 'R' && j.lane !== 'X').length} ready now</span></div>`;
}
let pend = false;
function render() {
  if (!D) return;
  const ae = document.activeElement; if (ae && ae.matches && ae.matches('textarea,input[type=date],input[type=search]')) { pend = true; return; }
  pend = false; schedule(); head();
  if (view === 'job') { if (curJob) { const keepT = viewer.t; const y = $('#right').scrollTop; $('#left').innerHTML = jobList(); bindLeft(); refreshJobHeader(); $('#right').scrollTop = y; viewer.t = keepT; } return; }
  if (view === 'parts') return;
  if (view === 'build') { renderBuild(); return; }
  const y = scrollY, SX = '#main .chips,#main .scroll,#main .lanes', xs = $$(SX).map(e => e.scrollLeft);
  $('#main').innerHTML = ({now: vNow, all: vAll, plan: vPlan}[view])();
  const sx = $$(SX); if (sx.length === xs.length) sx.forEach((e, i) => { e.scrollLeft = xs[i]; });
  if (view === 'all') { $('#fp').value = filt.ph; $('#fq').value = filt.q; }
  scrollTo(0, y); runThumbs();
}
function refreshJobHeader() { const j = BY[curJob]; const c = $('#right .jh .chk'); if (c) c.outerHTML = chk(j); const m = $('#right .jh .meta'); if (m) m.innerHTML = `<span class="tag t${j.lane}">${LANE[j.lane]}</span>${j.lane !== 'X' ? `<span>${j.hrs} h</span>` : ''}${stTxt(j)}${status(j) !== 'D' ? `<span>Proj. ${esc(when(curJob))}</span>` : ''}`; }
let rq = 0; function soon() { cancelAnimationFrame(rq); rq = requestAnimationFrame(render); }
// Small screens show one side panel at a time under the 3D view; these buttons pick which (css: #work.pl = left panel).
const PANES = {job: ['This job', 'All jobs'], parts: ['This part', 'All parts'], build: ['Can start now', 'Build stages']};
const small = matchMedia('(max-width:820px), (max-height:500px) and (min-width:560px) and (max-width:1000px) and (orientation:landscape)');
function setPane(p) {
  $('#work').classList.toggle('pl', p === 'left');
  $$('#panes button').forEach(b => { b.textContent = PANES[view]?.[b.dataset.pane === 'left' ? 1 : 0] || ''; b.setAttribute('aria-pressed', b.dataset.pane === p); });
}
function toTop() { if (small.matches) { scrollTo(0, 0); $('#right').scrollTop = 0; } }
const keepY = {}; // scroll position of each page, so Back from a job returns to the same place in the list
function setView(v, doRender = true) {
  if (!$('#main').hidden) keepY[view] = scrollY;
  if (view === 'build' && v !== 'build') stopReplay();
  view = v; $$('nav button').forEach(b => b.classList.toggle('on', b.dataset.v === v || (v === 'job' && b.dataset.v === 'all')));
  const w = v === 'job' || v === 'parts' || v === 'build';
  $('#work').hidden = !w; $('#main').hidden = w; $('#playbar').hidden = v !== 'job'; $('#buildbar').hidden = v !== 'build'; $('#hud').hidden = v !== 'build';
  $('#work').className = v; document.body.classList.toggle('w3d', w); if (w) setPane(v === 'parts' && !curPart ? 'left' : 'right');
  viewer && (viewer.active = w, viewer.resize()); // before anything is framed, so it fits the new shape
  if (!w || v === 'build') location.hash = v;
  if (doRender) {
    if (v === 'job') playJob(curJob || firstReady());
    else if (v === 'parts') { if (curPart) showPart(curPart); else { $('#left').innerHTML = partList(); bindLeft(); viewer.showAll(); $('#right').innerHTML = `<div class="pane"><h2>Every part</h2><p>Click a part in the 3D view or the list: what it is, stock, BOM line, supplier, what gets done to it, what it's welded or bolted to, and every job that touches it.</p><p class="mut">Model: ${esc(D.source || '')}. Purple shapes are rough stand-ins for parts not in the CAD (motor, coupling, mount plate, cylinders).</p></div>`; } }
    else if (v === 'build') { enterBuild(); }
    else render();
  }
}
const firstReady = () => (ORDER.find(id => BY[id].lane === 'W' && status(BY[id]) === 'R') || ORDER.find(id => status(BY[id]) === 'R') || ORDER[0]);
function bindLeft() {
  const q = $('#jq'); if (q) { q.oninput = () => { const p = q.selectionStart; $('#left').innerHTML = jobList(); bindLeft(); const n = $('#jq'); n.focus(); n.setSelectionRange(p, p); }; $('#jonly').onchange = () => { $('#left').innerHTML = jobList(); bindLeft(); }; }
  const pq = $('#pq'); if (pq) pq.oninput = () => { const p = pq.selectionStart; $('#left').innerHTML = partList(); bindLeft(); const n = $('#pq'); n.focus(); n.setSelectionRange(p, p); };
}
function bindRight() {}

// ---------- events ----------
document.addEventListener('click', e => {
  const t = e.target.closest('[data-gone],[data-go-now],[data-t],[data-o],[data-go],[data-play],[data-part],[data-stp],[data-hold],[data-chip],[data-phase],[data-bb],[data-pane],nav button');
  if (!t) return;
  if (t.matches('nav button')) { setView(t.dataset.v); scrollTo(0, 0); return; }
  if (t.dataset.pane) {
    setPane(t.dataset.pane); toTop();
    if (t.dataset.pane === 'left') $('#left .ji.sel')?.scrollIntoView({block: 'center'});
    return;
  }
  if (t.dataset.t) {
    e.stopPropagation(); const id = t.dataset.t, j = BY[id], on = !isDone(id);
    if (on && (j.paused || j.cancel) && !t.dataset.sure) { t.dataset.sure = 1; t.textContent = '?'; banner(`${id} is ${j.cancel ? 'cancelled' : 'on hold'}: ${j.cancel || j.paused} Tap its square again to mark it done anyway.`); return; }
    if (on && j.lane !== 'X' && !j.dep.every(ok) && !(j.paused || j.cancel)) { const o = j.dep.filter(d => !ok(d)); if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = '?'; banner(`${id} is not ready yet (${o.join(', ')} not done). Tap its square again to mark it done anyway.`); return; } }
    if (on && !me()) { askName(() => save(id, {done: true, by: me(), at: Date.now()})); return; }
    banner(''); save(id, {done: on, by: on ? me() : '', at: on ? Date.now() : ''}); return;
  }
  if (t.hasAttribute('data-gone')) { showGone = !showGone; $('#left').innerHTML = partList(); bindLeft(); return; }
  if (t.hasAttribute('data-go-now')) { setView('now'); return; }
  if (t.dataset.hold) { filt = {chip: t.dataset.hold, q: '', ph: ''}; setView('all'); scrollTo(0, 0); return; }
  if (t.dataset.chip != null) { filt.chip = t.dataset.chip; render(); return; }
  if (t.dataset.phase) { focusPhase(t.dataset.phase); toTop(); return; }
  if (t.dataset.bb) { buildAction(t.dataset.bb, t); return; }
  if (t.dataset.stp != null) { viewer.seekStep(+t.dataset.stp); return; }
  if (t.dataset.play) { playJob(t.dataset.play); return; }
  if (t.dataset.part) { showPart(t.dataset.part); return; }
  if (t.dataset.o) { const id = t.dataset.o; openCards.has(id) ? openCards.delete(id) : openCards.add(id); render(); return; }
  if (t.dataset.go) { const id = t.dataset.go; openCards.add(id); stopReplay(); filt = {chip: '', q: '', ph: ''}; if (view !== 'all') setView('all', false); render(); const c = document.getElementById('c-' + id); c && c.scrollIntoView({block: 'center'}); }
});
document.addEventListener('change', e => {
  const t = e.target;
  if (t.dataset.eta) { save(t.dataset.eta, {eta: t.value}); return; }
  if (t.dataset.n) { save(t.dataset.n, {note: t.value}); return; }
  if (t.id === 'hands') { settings.hands = +t.value; saveSettings(); render(); return; }
  if (t.id === 'fp') { filt.ph = t.value; render(); }
  if (t.id === 'bspd') { replaySpeed = +t.value; }
  if (t.id === 'bhide') { hideFuture = t.checked; if (viewer.build) viewer.build.hideFuture = hideFuture; }
});
document.addEventListener('focusout', () => { if (pend) setTimeout(render, 50); });
let qt; document.addEventListener('input', e => { if (e.target.id === 'fq') { clearTimeout(qt); qt = setTimeout(() => { filt.q = e.target.value; render(); const f = $('#fq'); f.focus(); f.setSelectionRange(f.value.length, f.value.length); }, 300); } });
function banner(t) { const b = $('#banner'); b.textContent = t; b.hidden = !t; }
function askName(then) {
  const n = prompt('Your name (shown on the jobs you tick):', me() || ''); if (n == null) return;
  localStorage.setItem('shamir-name', n.trim()); then && then();
}
function openSettings() {
  const dlg = $('#settings'); $('#sName').value = me(); $('#sUrl').value = localStorage.getItem('shamir-sync-url') || ''; $('#sUrlDefault').textContent = SYNC_URL ? 'Built-in sheet link is set.' : 'No built-in sheet link yet.'; dlg.showModal();
}
function hashRoute() {
  const h = decodeURIComponent(location.hash.slice(1)); const [v, arg] = h.split('/');
  if (v === 'job' && arg && BY[arg]) { if (arg !== curJob || view !== 'job') playJob(arg); }
  else if (v === 'parts') { if (arg && PARTS[arg]) { if (arg !== curPart || view !== 'parts') showPart(arg); } else if (view !== 'parts') setView('parts'); }
  else if (['build', 'now', 'all', 'plan'].includes(v) && v !== view) { setView(v); scrollTo(0, keepY[v] || 0); }
  else if (['welder', 'welds', 'waiting', 'dates', 'open'].includes(v)) { filt.chip = {welder: 'W', welds: 'WL', waiting: 'X', open: 'F', dates: ''}[v]; setView(v === 'dates' ? 'plan' : 'all'); }
}

// ================= boot =================
function topo() { const seen = new Set(); ORDER = []; const visit = id => { if (seen.has(id)) return; seen.add(id); BY[id].dep.forEach(visit); ORDER.push(id); }; JOBS.forEach(j => visit(j.id)); }
(async () => {
  try {
    const [jobs, viz, parts, mesh, seed] = await Promise.all([
      fetch('data/jobs.json').then(r => r.json()), fetch('data/viz.json').then(r => r.json()), fetch('data/parts.json').then(r => r.json()),
      fetch('data/mesh.bin').then(r => r.arrayBuffer()), fetch('data/seed-ticks.json').then(r => r.json()).catch(() => ({}))]);
    D = Object.assign(jobs, {bodies: parts.bodies, source: parts.source}); VIZ = viz.jobs; PARTS = parts.parts;
    JOBS = D.jobs; JOBS.forEach(j => BY[j.id] = j); D.phases.forEach(p => PH[p.k] = p); topo();
    for (const [id, v] of Object.entries(VIZ)) for (const k of new Set(v.hl.map(i => parts.bodies[i]?.k || null).filter(Boolean))) (jobsOfPart[k] ??= []).push(id);
    if (!lsLoad()) state = seed.jobs || {};
    viewer = new Viewer($('#c'), Object.assign(parts, {mesh}));
    viewer.onStep = (i, sub, f) => viewerStepHook(i, sub, f);
    $('#loading').remove(); buildIntro();
    const c = $('#c'); let down = null;
    c.addEventListener('pointerdown', e => down = e.isPrimary ? [e.clientX, e.clientY] : null); // second finger = pinch, not a tap
    c.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > (e.pointerType === 'touch' ? 10 : 4)) return; const o = viewer.pick(e); if (o && PARTS[o.userData.key]) showPart(o.userData.key); });
    c.addEventListener('pointermove', e => { if (e.buttons) return; const o = viewer.pick(e), tip = $('#tip'); if (!o) { tip.hidden = true; return; } const r = c.getBoundingClientRect(); tip.hidden = false; tip.style.left = (e.clientX - r.left + 12) + 'px'; tip.style.top = (e.clientY - r.top + 12) + 'px'; const k = o.userData.key; const bi = o.userData.bi, ij = INTROJOB[bi]; tip.innerHTML = `<b>${esc((/^[A-Z]{2}-\d/.test(k) ? k + ' · ' : '') + (PARTS[k]?.name || k))}</b>` + (view === 'build' && ij ? `<span>${bodyDone(bi) ? 'In place (' + esc(ij) + ' done)' : 'Goes on in ' + esc(ij) + ' · ' + esc(BY[ij].t)}</span>` : ''); });
    $('#pp').onclick = () => { viewer.playing = !viewer.playing; $('#pp').textContent = viewer.playing ? '❚❚' : '▶'; };
    $('#scrub').oninput = e => { viewer.playing = false; $('#pp').textContent = '▶'; viewer.seek(e.target.value / 1000); };
    $('#spd').onchange = e => viewer.speed = +e.target.value;
    $('#restart').onclick = () => { viewer.seek(0); viewer.playing = true; $('#pp').textContent = '❚❚'; };
    $('#prevJob').onclick = () => { const i = ORDER.indexOf(curJob); if (i > 0) playJob(ORDER[i - 1]); };
    $('#nextJob').onclick = () => { const i = ORDER.indexOf(curJob); if (i < ORDER.length - 1) playJob(ORDER[i + 1]); };
    $('#fit').onclick = () => viewer.frame(viewer.focus?.length ? viewer.focus : viewer.meshes);
    $('#gear').onclick = openSettings;
    $('#sSave').onclick = () => { localStorage.setItem('shamir-name', $('#sName').value.trim()); const u = $('#sUrl').value.trim(); u ? localStorage.setItem('shamir-sync-url', u) : localStorage.removeItem('shamir-sync-url'); pull(); };
    addEventListener('hashchange', hashRoute);
    const h = location.hash.slice(1);
    if (h) { view = ''; hashRoute(); if (!view) setView('build'); } else setView('build');
    syncBadge(); await pull(); push();
    setInterval(countdown, 6e5);
    setInterval(() => { if (!document.hidden) { pull(); push(); } }, 20000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) pull(); });
  } catch (e) { console.error(e); $('#main').innerHTML = `<p>Could not load the app data: ${esc(e.message || e)}</p>`; }
})();
window.__app = {get viewer() { return viewer; }, playJob, setView, state: () => state};
