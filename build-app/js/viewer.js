// 3D model + job animations for the Shamir V2 build app.
// Units: cm. Machine axis +z (cutterhead at the front, z < 0). +y is up.
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

export const GROUPS = {"Bulkhead box":"#7f93a8","Thrust box":"#6f9a8a","Frame and skin":"#b4bcc6","Spindle cartridge":"#c9a35a","Seals and covers":"#5f86b8","Cutterhead":"#b5654a","Drive":"#9b7ad0","Pipe jacking":"#8d9468","Fasteners & purchased":"#4b525b"};
const ORANGE = new THREE.Color('#f26b1d'), STEEL = new THREE.Color('#9aa3ac'), GHOST = new THREE.Color('#8fa3b8');
const V3 = (a, i = 0) => new THREE.Vector3(a[i], a[i + 1], a[i + 2]);
const clamp01 = x => Math.max(0, Math.min(1, x));
const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

// ---------- text sprites ----------
function textSprite(text, {color = '#111', bg = 'rgba(255,255,255,.92)', size = 30, scale = 1} = {}) {
  const c = document.createElement('canvas'), g = c.getContext('2d');
  g.font = `600 ${size}px system-ui,sans-serif`;
  const w = Math.ceil(g.measureText(text).width) + size, h = Math.ceil(size * 1.6);
  c.width = w; c.height = h;
  g.font = `600 ${size}px system-ui,sans-serif`;
  if (bg) { g.fillStyle = bg; const r = h / 2; g.beginPath(); g.roundRect(0, 0, w, h, r); g.fill(); }
  g.fillStyle = color; g.textBaseline = 'middle'; g.fillText(text, size / 2, h / 2);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: tex, depthTest: false, transparent: true}));
  s.renderOrder = 10; const k = 0.06 * scale; s.scale.set(w * k * .5, h * k * .5, 1); s.userData.aspect = w / h;
  return s;
}
function stripeTexture(a, b, n = 8) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 64; const g = c.getContext('2d');
  for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(0, i * 64 / n, 4, 64 / n); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 3); return t;
}
const M = (color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({color, metalness: .5, roughness: .4}, o));

// ---------- tool models (all built along +y, tip at the origin) ----------
function drillTool(dia, kind) {
  const g = new THREE.Group();
  const r = Math.max(.25, dia / 2);
  if (kind === 'annular') {
    const cut = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 5, 24, 1, true), M('#c9ccd1', {side: THREE.DoubleSide, map: stripeTexture('#c9ccd1', '#7d8188', 12)}));
    cut.position.y = 2.5; g.add(cut);
    const body = new THREE.Mesh(new THREE.BoxGeometry(9, 14, 7), M('#d23a2a', {metalness: .1, roughness: .6})); body.position.set(0, 13, 0); g.add(body);
    const mag = new THREE.Mesh(new THREE.BoxGeometry(10, 4, 8), M('#333')); mag.position.set(0, 4.5, 6); g.userData.base = mag;
    g.userData.spin = cut;
  } else {
    const mat = kind === 'tap' ? M('#c9a54a', {map: stripeTexture('#e0c068', '#8a6a1e', 14)}) : kind === 'csk' ? M('#b8bcc2') : M('#aeb3ba', {map: stripeTexture('#c4c9cf', '#5f646b', 10)});
    const bit = kind === 'csk' ? new THREE.Mesh(new THREE.ConeGeometry(r * 1.8, r * 1.8, 16), mat) : new THREE.Mesh(new THREE.CylinderGeometry(r, r, 7, 16), mat);
    bit.position.y = kind === 'csk' ? r * .9 : 3.5;
    if (kind === 'csk') bit.rotation.x = Math.PI;
    const tipc = kind === 'drill' ? new THREE.Mesh(new THREE.ConeGeometry(r, r * 1.2, 16), mat) : null;
    if (tipc) { tipc.rotation.x = Math.PI; tipc.position.y = -.3; bit.position.y = 3.8; }
    const spin = new THREE.Group(); spin.add(bit); tipc && spin.add(tipc);
    const chuck = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.8, 4, 20), M('#2f3338', {metalness: .7})); chuck.position.y = 9.2; spin.add(chuck);
    if (kind === 'tap') { const wr = new THREE.Mesh(new THREE.BoxGeometry(14, .6, .6), M('#555')); wr.position.y = 10; spin.add(wr); }
    g.add(spin); g.userData.spin = spin;
    const quill = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 10, 20), M('#4a5560', {metalness: .3})); quill.position.y = 16; g.add(quill);
  }
  return g;
}
function weldTorch() {
  const g = new THREE.Group();
  const noz = new THREE.Mesh(new THREE.CylinderGeometry(.55, .9, 3, 16), M('#b87333', {metalness: .8, roughness: .3})); noz.position.y = 2; g.add(noz);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, 5, 12), M('#2a2d31')); neck.position.set(0, 5.5, 0); g.add(neck);
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.1, 9, 14), M('#1b1d20', {metalness: .1})); handle.position.set(0, 12, 0); g.add(handle);
  const arc = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex(), color: '#bfe2ff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  arc.scale.set(5, 5, 1); g.add(arc); g.userData.arc = arc;
  const light = new THREE.PointLight('#9fd0ff', 0, 60, 1.5); light.position.y = .5; g.add(light); g.userData.light = light;
  return g;
}
function grinderTool() {
  const g = new THREE.Group();
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(5.7, 5.7, .5, 32), M('#7a5c3e', {metalness: .2, roughness: .9})); disc.rotation.z = Math.PI / 2 * 0; disc.position.y = .3;
  const sp = new THREE.Group(); sp.add(disc); g.add(sp); g.userData.spin = sp;
  const guard = new THREE.Mesh(new THREE.CylinderGeometry(6.3, 6.3, 1.2, 32, 1, true, 0, Math.PI), M('#333', {side: THREE.DoubleSide})); guard.position.y = 1; g.add(guard);
  const head = new THREE.Mesh(new THREE.BoxGeometry(4.5, 4, 4.5), M('#2b6cb0', {metalness: .2})); head.position.y = 3; g.add(head);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.4, 18, 16), M('#2b6cb0', {metalness: .2})); body.rotation.z = Math.PI / 2; body.position.set(11, 3, 0); g.add(body);
  return g;
}
function plasmaTorch() {
  const g = new THREE.Group();
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(.5, .8, 2.5, 14), M('#c8a24a', {metalness: .8})); tip.position.y = 1.5; g.add(tip);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 10, 14), M('#222')); body.position.y = 7.5; g.add(body);
  const arc = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex(), color: '#a8c8ff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  arc.scale.set(4, 4, 1); g.add(arc); g.userData.arc = arc;
  return g;
}
function fileTool() {
  const g = new THREE.Group();
  const f = new THREE.Mesh(new THREE.BoxGeometry(1.4, 12, .4), M('#6d737a', {map: stripeTexture('#8a9097', '#4b5056', 20)})); f.position.y = 6; g.add(f);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(.9, .9, 7, 12), M('#8b5a2b', {metalness: 0, roughness: .8})); h.position.y = 15; g.add(h);
  return g;
}
function wrenchTool(torque) {
  const g = new THREE.Group();
  const sock = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 2.5, 6), M('#c0c4c9', {metalness: .9})); sock.position.y = 1.2; g.add(sock);
  const ext = new THREE.Mesh(new THREE.CylinderGeometry(.4, .4, 4, 8), M('#aaa')); ext.position.y = 4.5; g.add(ext);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(torque ? 30 : 16, 1, 1.4), M(torque ? '#c0392b' : '#555')); arm.position.set(torque ? 15 : 8, 6.5, 0); g.add(arm);
  return g;
}
function magnifier() {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.5, .35, 10, 32), M('#222')); g.add(ring);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(2.5, 32), new THREE.MeshBasicMaterial({color: '#bfe3ff', transparent: true, opacity: .25, depthWrite: false})); g.add(glass);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(.45, .45, 6, 10), M('#222')); h.position.set(0, -5.5, 0); g.add(h);
  return g;
}
let _glow;
function glowTex() {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.3, 'rgba(255,255,255,.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); _glow = new THREE.CanvasTexture(c); return _glow;
}
// orient an object built along +y so its +y points along -dir (tool comes from outside, tip at p)
function aim(obj, p, dir) {
  obj.position.copy(p);
  obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().negate().normalize());
}

// ---------- sparks ----------
class Sparks {
  constructor(scene, color = '#ffb347', n = 160) {
    this.n = n; this.p = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.life = new Float32Array(n);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3));
    this.pts = new THREE.Points(g, new THREE.PointsMaterial({color, size: .45, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
    this.pts.frustumCulled = false; this.pts.visible = false; scene.add(this.pts); this.i = 0;
  }
  emit(at, dir, k = 6, speed = 30) {
    for (let j = 0; j < k; j++) {
      const i = this.i = (this.i + 1) % this.n;
      this.p[i * 3] = at.x; this.p[i * 3 + 1] = at.y; this.p[i * 3 + 2] = at.z;
      const d = new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(1.2).add(dir || new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(speed * (.4 + Math.random()));
      this.v[i * 3] = d.x; this.v[i * 3 + 1] = d.y; this.v[i * 3 + 2] = d.z; this.life[i] = .3 + Math.random() * .4;
    }
    this.pts.visible = true;
  }
  step(dt) {
    let any = false;
    for (let i = 0; i < this.n; i++) {
      if (this.life[i] <= 0) { this.p[i * 3 + 1] = -9999; continue; }
      any = true; this.life[i] -= dt; this.v[i * 3 + 1] -= 60 * dt;
      for (let a = 0; a < 3; a++) this.p[i * 3 + a] += this.v[i * 3 + a] * dt;
    }
    this.pts.geometry.attributes.position.needsUpdate = true; this.pts.visible = any;
  }
  dispose() { this.pts.parent?.remove(this.pts); this.pts.geometry.dispose(); }
}

// ================================================================
export class Viewer {
  constructor(canvas, data) {
    this.canvas = canvas; this.data = data; this.P = data.parts;
    const r = this.renderer = new THREE.WebGLRenderer({canvas, antialias: true, preserveDrawingBuffer: true, alpha: true});
    r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.localClippingEnabled = true; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
    const s = this.scene = new THREE.Scene(); s.background = null;
    const pm = new THREE.PMREMGenerator(r); s.environment = pm.fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .55;
    this.cam = new THREE.PerspectiveCamera(35, 1, 1, 6000);
    this.ctl = new OrbitControls(this.cam, canvas); this.ctl.enableDamping = true;
    s.add(new THREE.HemisphereLight(0xffffff, 0x8a8f96, 1.0));
    const d1 = new THREE.DirectionalLight(0xffffff, 1.5); d1.position.set(-200, 300, -250); s.add(d1);
    const d2 = new THREE.DirectionalLight(0xffffff, .6); d2.position.set(200, -100, 300); s.add(d2);
    this.root = new THREE.Group(); s.add(this.root);
    this.fx = new THREE.Group(); s.add(this.fx); // animation objects
    this.buildMeshes(data.mesh); this.addGround();
    this.sparks = new Sparks(s, '#ffb347'); this.gsparks = new Sparks(s, '#ffd27a', 220); this.psparks = new Sparks(s, '#cfe3ff');
    this.timeline = []; this.T = 0; this.t = 0; this.playing = true; this.speed = 1; this.onStep = null; this.onTick = null;
    this.camAnim = null; this.active = true; this.last = performance.now();
    addEventListener('resize', () => this.resize());
    this.resize();
    this.cam.position.set(250, 180, -300); this.ctl.target.set(0, 0, 70);
    requestAnimationFrame(t => this.loop(t));
  }
  buildMeshes(buf) {
    const d = this.data, pos = new Int16Array(buf, 0, d.nVert * 3), idx = new Uint16Array(buf, d.posBytes, d.nIdx);
    this.meshes = [];
    d.bodies.forEach((b, bi) => {
      const g = new THREE.BufferGeometry(), p = new Float32Array(b.in * 3);
      for (let t = 0; t < b.in; t++) { const vi = (b.vo + idx[b.io + t]) * 3; p[t * 3] = pos[vi] / 100; p[t * 3 + 1] = pos[vi + 1] / 100; p[t * 3 + 2] = pos[vi + 2] / 100; }
      g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.computeVertexNormals(); g.computeBoundingBox();
      const base = b.col ? new THREE.Color(`rgb(${b.col.join(',')})`) : new THREE.Color(GROUPS[this.P[b.k]?.grp] || '#999');
      const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color: base.clone(), metalness: .45, roughness: .42, flatShading: true, side: THREE.DoubleSide}));
      m.userData = {key: b.k, bi, base, ctr: g.boundingBox.getCenter(new THREE.Vector3())};
      this.root.add(m); this.meshes.push(m);
    });
    // stand-ins for parts not in the CAD
    const ph = (key, geo, x, y, z, rot) => {
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: '#a77bd1', transparent: true, opacity: .75, roughness: .7}));
      if (rot) m.rotation.x = Math.PI / 2; m.position.set(x, y, z);
      m.updateMatrixWorld(); const bb = new THREE.Box3().setFromObject(m);
      m.userData = {key, bi: this.meshes.length, base: new THREE.Color('#a77bd1'), ph: true, ctr: bb.getCenter(new THREE.Vector3())};
      this.root.add(m); this.meshes.push(m); return m.userData.bi;
    };
    this.phIdx = {};
    const add = (k, i) => (this.phIdx[k] ??= []).push(i);
    add('COUPLING', ph('COUPLING', new THREE.CylinderGeometry(7.6, 7.6, 9.5, 32), 0, 0, 51.6, true));
    add('MOUNT', ph('MOUNT', new THREE.BoxGeometry(34, 34, 1.27), 0, 0, 57.9));
    add('MOTOR', ph('MOTOR', new THREE.CylinderGeometry(8.1, 8.1, 20, 32), 0, 0, 68.6, true));
    for (const c of d.pins) { add('CYL', ph('CYL', new THREE.CylinderGeometry(4.5, 4.5, 60, 24), c[0], c[1], c[2] + 48, true)); add('CYL', ph('CYL', new THREE.CylinderGeometry(2, 2, 18, 16), c[0], c[1], c[2] + 9, true)); }
    this.byKey = {}; for (const m of this.meshes) (this.byKey[m.userData.key] ??= []).push(m);
    for (const m of this.meshes) m.userData.home = m.position.clone(), m.userData.homeQ = m.quaternion.clone();
  }
  addGround() {
    const bb = new THREE.Box3(); this.meshes.forEach(m => bb.expandByObject(m));
    const y = bb.min.y - .5, c = bb.getCenter(new THREE.Vector3());
    const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
    const gr = g.createRadialGradient(128, 128, 10, 128, 128, 128); gr.addColorStop(0, 'rgba(20,30,45,.38)'); gr.addColorStop(.55, 'rgba(20,30,45,.14)'); gr.addColorStop(1, 'rgba(20,30,45,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false}));
    sh.rotation.x = -Math.PI / 2; sh.scale.set(150, 360, 1); sh.position.set(c.x, y, c.z + 20); sh.renderOrder = -1;
    const grid = new THREE.GridHelper(800, 80, 0x9aa6b2, 0xc9d1d9); grid.position.set(c.x, y - .05, c.z); grid.material.transparent = true; grid.material.opacity = .35; grid.material.depthWrite = false;
    this.ground = new THREE.Group(); this.ground.add(sh, grid); this.scene.add(this.ground);
  }
  // ---------- build mode: the whole machine coming together ----------
  // intro[bi] = position in the build sequence where body bi goes on (Infinity = never);
  // s = how far along the sequence we are (float). live: done[bi] true = in place now; hot = bodies being worked on now.
  setBuild(cfg) { this.clearJob(); this.resetPose(); this.build = Object.assign({hideFuture: false, s: 0, live: true, done: null, hot: new Set()}, cfg); this.applyBuild(); }
  endBuild() { this.build = null; this.resetPose(); for (const m of this.meshes) this.style(m, 'norm'); }
  applyBuild() {
    const B = this.build; if (!B) return; const now = performance.now();
    const pulse = .5 + .5 * Math.sin(now / 260);
    for (const m of this.meshes) {
      const bi = m.userData.bi, i = B.intro[bi] ?? Infinity, ud = m.userData;
      let f; // 0 = not there, 1 = in place
      if (B.live) { f = B.done[bi] ? 1 : 0; if (f && B.fly && B.fly[bi] != null) f = clamp01((now - B.fly[bi]) / 1100); }
      else f = clamp01((B.s - i) / 1.5);
      m.position.copy(ud.home); m.scale.set(1, 1, 1);
      const hot = B.hot.has(bi);
      if (f >= 1) { this.style(m, 'norm'); if (hot) { m.material.emissive.set('#ff6a00'); m.material.emissiveIntensity = .25 + .35 * pulse; } continue; }
      if (f <= 0) {
        if (hot) { this.style(m, 'job'); m.material.transparent = true; m.material.opacity = .55 + .35 * pulse; m.material.depthWrite = false; m.material.emissiveIntensity = .6 + .6 * pulse; }
        else this.style(m, B.hideFuture ? 'hide' : 'ghost');
        continue;
      }
      // flying in
      this.style(m, 'norm'); const e = 1 - Math.pow(1 - f, 3);
      const c = ud.ctr, r = Math.hypot(c.x, c.y) || 1;
      m.position.set(ud.home.x + c.x / r * 40 * (1 - e), ud.home.y + (90 + c.y / r * 20) * (1 - e), ud.home.z - 10 * (1 - e));
      m.material.transparent = f < .6; m.material.opacity = Math.min(1, f * 1.8); m.material.emissive.set('#ff8a2a'); m.material.emissiveIntensity = (1 - f) * .9;
    }
  }
  // job viz lists body indices; stand-in keys (MOTOR...) are listed by key in viz.json via their own index map
  bodies(list) { return (list || []).map(i => this.meshes[i]).filter(Boolean); }
  resize() {
    const r = this.canvas.parentElement.getBoundingClientRect(); if (!r.width) return;
    this.renderer.setSize(r.width, r.height, false); this.cam.aspect = r.width / r.height; this.cam.updateProjectionMatrix();
  }

  // ---------- styling ----------
  style(m, kind) { // job, built, ghost, hide, part, partner, norm
    const mm = m.material, base = m.userData.base; m.visible = kind !== 'hide';
    const see = kind === 'ghost' || kind === 'partner';
    mm.transparent = see || !!m.userData.ph; mm.opacity = kind === 'ghost' ? .09 : kind === 'partner' ? .35 : m.userData.ph ? .8 : 1;
    mm.depthWrite = !see; m.renderOrder = kind === 'job' || kind === 'part' ? 2 : see ? 1 : 0;
    mm.color.copy(kind === 'job' || kind === 'part' ? ORANGE : kind === 'partner' ? new THREE.Color('#2f74c0') : kind === 'ghost' ? GHOST : base);
    mm.emissive.set(kind === 'job' || kind === 'part' ? '#3a1600' : '#000'); mm.emissiveIntensity = 1;
    m.userData.kind = kind;
  }
  resetPose() { for (const m of this.meshes) { m.position.copy(m.userData.home); m.quaternion.copy(m.userData.homeQ); m.scale.set(1, 1, 1); } }
  showAll() { this.build = null; this.clearJob(); this.resetPose(); for (const m of this.meshes) this.style(m, 'norm'); this.frame(this.meshes); }
  showPart(key, partners) {
    this.build = null; this.clearJob(); this.resetPose();
    for (const m of this.meshes) this.style(m, m.userData.key === key ? 'part' : partners.includes(m.userData.key) ? 'partner' : 'ghost');
    this.frame((this.byKey[key] || []).concat(...partners.map(k => this.byKey[k] || [])), null, 1.7);
  }
  pick(e) {
    const r = this.canvas.getBoundingClientRect(), mp = new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
    const ray = new THREE.Raycaster(); ray.setFromCamera(mp, this.cam);
    const hit = ray.intersectObjects(this.meshes.filter(m => m.visible && m.userData.kind !== 'ghost'), false)[0];
    return hit?.object;
  }

  // ---------- camera ----------
  frame(list, dir, pad = 1.05) {
    this.root.updateMatrixWorld(true); const bb = new THREE.Box3();
    list.forEach(m => bb.expandByObject(m)); if (bb.isEmpty()) this.meshes.forEach(m => bb.expandByObject(m));
    const c = bb.getCenter(new THREE.Vector3()), r = Math.max(bb.getSize(new THREE.Vector3()).length() / 2, 14);
    if (Array.isArray(dir)) dir = new THREE.Vector3(...dir);
    dir = (dir || new THREE.Vector3(1.1, .75, -1.3)).clone().normalize();
    // a view taller than it is wide (phones) is limited by its width, not its height
    const half = THREE.MathUtils.degToRad(this.cam.fov / 2), fit = Math.min(half, Math.atan(Math.tan(half) * this.cam.aspect));
    const d = r / Math.sin(fit) * pad;
    this.camAnim = {t0: performance.now(), ft: this.ctl.target.clone(), fp: this.cam.position.clone(), tt: c, tp: c.clone().add(dir.multiplyScalar(d))};
  }
  static VIEWS = {front: [.45, .4, -1], rear: [.45, .45, 1], box: [1.1, .8, -1.1], below: [.5, -1, -.5], side: [1, .35, -.2], head: [.9, .6, -1], headfront: [.35, .35, -1],
    headrear: [.35, .4, 1], thrustin: [.6, .5, -1], tbox: [1.1, .8, 1.1], frame: [1.2, .7, -.8], bench: [1, .6, -1], pipe: [1.2, .6, .6], scrap: [0, .8, -1], table: [1, .8, -1]};

  // ---------- job display ----------
  clearJob() {
    for (const o of [...this.fx.children]) { this.fx.remove(o); o.traverse?.(x => { x.geometry?.dispose?.(); }); }
    this.timeline = []; this.T = 0; this.t = 0; this.overlay?.remove(); this.overlay = null;
    for (const m of this.meshes) { m.material.emissiveIntensity = 1; }
  }
  // built: body indices already made (solid); job: viz entry; opts.thumb renders still
  showJob(viz, built, opts = {}) {
    this.build = null; this.clearJob(); this.resetPose();
    const hl = new Set(viz.hl), bset = new Set(viz.view === 'bench' ? [] : built);
    for (const m of this.meshes) this.style(m, hl.has(m.userData.bi) ? 'job' : bset.has(m.userData.bi) ? 'built' : 'ghost');
    const focus = this.bodies(viz.hl);
    this.focus = focus;
    this.center = new THREE.Vector3(); { const bb = new THREE.Box3(); focus.forEach(m => bb.expandByObject(m)); if (!bb.isEmpty()) bb.getCenter(this.center); this.fbb = bb; }
    for (const p of viz.props || []) this.addProp(p);
    let t = 0;
    for (const a of viz.anims) { const seg = this.makeAnim(a); seg.start = t; t += seg.dur; this.timeline.push(seg); }
    this.T = Math.max(t, .01) + 1.2; this.t = opts.at ?? 0;
    const dir = Viewer.VIEWS[viz.view] ? new THREE.Vector3(...Viewer.VIEWS[viz.view]) : null;
    if (focus.length) this.frame(focus, dir, opts.thumb ? .95 : 1.45);
    else if (viz.props?.length) this.frame([this.propRoot || this.meshes[0]], dir, 1.3);
    else this.frame(this.meshes, null, 1);
    if (opts.thumb) { if (this.camAnim) { this.ctl.target.copy(this.camAnim.tt); this.cam.position.copy(this.camAnim.tp); this.camAnim = null; } this.cam.lookAt(this.ctl.target); this.cam.updateMatrixWorld(); }
    this.applyTime(true);
  }
  addProp(name) {
    const g = new THREE.Group(); this.fx.add(g);
    const bb = this.fbb && !this.fbb.isEmpty() ? this.fbb : new THREE.Box3(new THREE.Vector3(-10, -3, -10), new THREE.Vector3(10, 3, 10));
    const c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
    if (name === 'table') {
      const t = new THREE.Mesh(new THREE.BoxGeometry(Math.max(sz.x, 40) * 1.5, 2.5, Math.max(sz.z, 40) * 1.5), M('#c3cad2', {metalness: .3, roughness: .6}));
      t.position.set(c.x, bb.min.y - 1.6, c.z); g.add(t);
      const leg = new THREE.BoxGeometry(3, 40, 3);
      for (const sx of [-1, 1]) for (const sz2 of [-1, 1]) { const l = new THREE.Mesh(leg, M('#8a939d')); l.position.set(c.x + sx * Math.max(sz.x, 40) * .65, bb.min.y - 22, c.z + sz2 * Math.max(sz.z, 40) * .65); g.add(l); }
    } else if (name === 'scrap') {
      for (const y of [0, 3]) { const p = new THREE.Mesh(new THREE.BoxGeometry(14, 1.27, 2.6), M('#8f99a3')); p.position.set(0, y - .7, 0); g.add(p); }
      this.propRoot = g;
    } else if (name === 'grate') {
      const s = this.meshes.find(m => m.userData.key === 'SH-109'); if (!s) return;
      const sc = s.userData.ctr, z0 = new THREE.Box3().setFromObject(s).min.z;
      for (const dx of [-1.4, 1.4]) { const b = new THREE.Mesh(new THREE.BoxGeometry(.64, 7.2, 1.27), M('#e8731c')); b.position.set(sc.x + dx, sc.y, z0 + .64); g.add(b); }
    } else if (name === 'lateral') {
      const s = this.meshes.find(m => m.userData.key === 'SH-109'); if (!s) return;
      const sc = s.userData.ctr; const p = new THREE.Mesh(new THREE.CylinderGeometry(1.07, 1.07, 10, 16), M('#e8731c'));
      const a = -Math.PI / 4, c0 = new THREE.Vector3(sc.x + 4.4 * Math.cos(a), sc.y + 4.4 * Math.sin(a), 36);
      const d = new THREE.Vector3(Math.cos(a), Math.sin(a), -1).normalize(); p.position.copy(c0.clone().add(d.clone().multiplyScalar(5)));
      p.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); g.add(p);
    } else if (name === 'nuts') {
      for (const x of [21.1, -21.1]) { const n = new THREE.Mesh(new THREE.CylinderGeometry(2.9, 2.9, 2.8, 6), M('#5d636b', {metalness: .8})); n.rotation.x = Math.PI / 2; n.position.set(x, 0, 90.81 - 1.4); g.add(n); }
    } else if (name === 'packer') {
      const r = new THREE.Mesh(new THREE.TorusGeometry(24.5, .4, 6, 60), M('#b08a5a', {metalness: 0, roughness: .9})); r.position.set(0, 0, 146.3); g.add(r);
    }
  }

  // ---------- animation segments ----------
  // each segment: {dur, label, steps:n, upd(u) with u in (-inf,inf), stepAt(u)->index}
  makeAnim(a) {
    const fx = this.fx, S = {label: a.label || '', t: a.t, upd: () => {}, n: 1};
    const on = this.bodies(a.on);
    const pathsV = (a.paths || []).map(p => { const out = []; for (let i = 0; i < p.length; i += 3) out.push(V3(p, i)); return out; });
    const center = this.center.clone();
    const outward = p => { const d = p.clone().sub(center); d.y += 3; if (d.lengthSq() < 1e-6) d.set(0, 1, 0); return d.normalize(); };
    switch (a.t) {
    case 'drill': case 'tap': case 'annular': case 'csk': case 'plug': case 'bolt-hole': {
      const kind = a.t === 'plug' ? null : a.t;
      const holes = (a.holes || []).map(h => ({p: V3(h, 0), d: V3(h, 3).normalize(), L: h[6]}));
      S.n = holes.length; const per = kind === 'tap' ? 2.2 : kind === 'annular' ? 2.6 : kind ? 1.7 : .35; S.dur = Math.max(1.5, holes.length * per);
      const tool = kind ? drillTool(a.dia || 1, kind) : null; if (tool) fx.add(tool);
      const markGeo = new THREE.CylinderGeometry(Math.max(.2, (a.dia || 1) / 2), Math.max(.2, (a.dia || 1) / 2), .15, 18);
      const markMat = kind === 'tap' ? M('#c9a54a', {emissive: '#3a2a00'}) : kind ? new THREE.MeshBasicMaterial({color: '#111'}) : M('#d23a2a');
      const marks = holes.map(h => { const m = new THREE.Mesh(kind ? markGeo : new THREE.CylinderGeometry(.5, .5, 1.2, 10), markMat); aim(m, h.p.clone().add(h.d.clone().multiplyScalar(kind ? 1.0 : 0)), h.d); m.renderOrder = 3; fx.add(m); return m; });
      const shaft = kind && kind !== 'csk' ? holes.map(h => { const L = h.L; const c = new THREE.Mesh(new THREE.CylinderGeometry(Math.max(.18, (a.dia || 1) / 2 * .9), Math.max(.18, (a.dia || 1) / 2 * .9), L, 12), new THREE.MeshBasicMaterial({color: kind === 'tap' ? '#8a6a1e' : '#222', transparent: true, opacity: .7, depthTest: false}));
        c.position.copy(h.p.clone().add(h.d.clone().multiplyScalar(L / 2))); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), h.d); c.renderOrder = 4; fx.add(c); return c; }) : [];
      S.upd = u => {
        const k = u * holes.length, i = Math.floor(k), f = k - i;
        marks.forEach((m, j) => m.visible = u >= 0 && (j < i || (j === i && f > .55) || u >= 1));
        shaft.forEach((m, j) => { m.visible = u >= 0 && (j < i || u >= 1 || (j === i && f > .2)); if (j === i && u < 1) m.scale.y = clamp01((f - .2) / .4) || .001; else m.scale.y = 1; });
        if (!tool) return; tool.visible = u >= 0 && u < 1;
        if (!tool.visible) return;
        const h = holes[Math.min(i, holes.length - 1)];
        // approach 0-.2, feed .2-.6, (tap reverses), retract .6-.85, move .85-1
        let depth; if (f < .2) depth = -6 + 6 * ease(f / .2); else if (f < .6) depth = h.L * ((f - .2) / .4); else if (f < .85) depth = h.L * (1 - (f - .6) / .25) - 6 * ((f - .6) / .25); else depth = -6;
        if (kind === 'csk') depth = Math.min(depth, .6);
        aim(tool, h.p.clone().add(h.d.clone().multiplyScalar(depth)), h.d);
        const sp = tool.userData.spin; const rev = kind === 'tap' && f > .6 ? -1 : 1;
        if (sp) sp.rotation.y = (performance.now() / (kind === 'tap' ? 260 : 40)) * rev;
        if (f > .2 && f < .6 && kind !== 'tap') this.sparks.emit(h.p.clone().add(h.d.clone().multiplyScalar(-.3)), h.d.clone().negate(), 1, 10);
        S.sub = `${kind === 'tap' ? 'Tapping' : kind === 'annular' ? 'Cutting' : kind === 'csk' ? 'Countersinking' : 'Drilling'} hole ${Math.min(i + 1, holes.length)} of ${holes.length}`;
      };
      S.cur = u => Math.min(holes.length - 1, Math.floor(u * holes.length));
      break; }
    case 'weld': case 'tack': case 'grind': case 'scribe': case 'reach': case 'deburr': case 'plasma': case 'hose': {
      const pts = []; const segIdx = [];
      pathsV.forEach((p, j) => p.forEach(q => { pts.push(q); segIdx.push(j); }));
      const N = pts.length; S.n = pathsV.length;
      const rate = a.t === 'weld' ? 14 : a.t === 'tack' ? 10 : a.t === 'grind' ? 40 : a.t === 'scribe' ? 60 : a.t === 'reach' ? 40 : a.t === 'deburr' ? 30 : a.t === 'hose' ? 6 : 16;
      const hop = .25 * pathsV.length; S.dur = Math.max(2, N / rate + hop);
      let tool = null;
      if (a.t === 'weld' || a.t === 'tack' || a.t === 'reach') tool = weldTorch();
      else if (a.t === 'grind') tool = grinderTool();
      else if (a.t === 'plasma') tool = plasmaTorch();
      else if (a.t === 'deburr') tool = fileTool();
      if (tool) fx.add(tool);
      let inst = null, hot = [];
      if (a.t !== 'reach' && a.t !== 'scribe' && a.t !== 'hose') {
        const r = a.t === 'grind' ? .5 : a.t === 'deburr' ? .25 : a.t === 'plasma' ? .22 : .32;
        const geo = a.t === 'grind' ? new THREE.CylinderGeometry(r, r, .06, 10) : new THREE.SphereGeometry(r, 10, 8);
        const mat = new THREE.MeshStandardMaterial({color: '#ffffff', metalness: .2, roughness: a.t === 'grind' ? .25 : .5, emissive: a.t === 'grind' || a.t === 'deburr' ? '#555b62' : '#000', depthTest: false, transparent: true});
        inst = new THREE.InstancedMesh(geo, mat, Math.max(1, N)); inst.count = 0; inst.renderOrder = 7; fx.add(inst);
        const mm = new THREE.Matrix4(), q = new THREE.Quaternion();
        pts.forEach((p, i) => { const n = outward(p); q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); mm.compose(p.clone().add(n.clone().multiplyScalar(a.t === 'grind' ? .05 : .08)), q, new THREE.Vector3(1, 1, 1)); inst.setMatrixAt(i, mm); });
        inst.instanceMatrix.needsUpdate = true;
        const cool = a.t === 'grind' ? new THREE.Color('#e9eef4') : a.t === 'deburr' ? new THREE.Color('#d7dde3') : a.t === 'plasma' ? new THREE.Color('#1d1f22') : new THREE.Color('#5b5f66');
        const hotc = a.t === 'plasma' ? new THREE.Color('#ff9a3c') : new THREE.Color('#fff1a8');
        for (let i = 0; i < N; i++) inst.setColorAt(i, cool);
        hot = [cool, hotc];
      }
      let line = null;
      if (a.t === 'scribe' || a.t === 'reach' || a.t === 'hose') {
        if (a.t === 'hose') {
          line = new THREE.Group(); pathsV.forEach(p => { const tg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 60, .8, 10); const m = new THREE.Mesh(tg, M('#1f1f1f', {metalness: .1, roughness: .7})); m.userData.n = tg.index.count; line.add(m); });
        } else {
          const g = new THREE.BufferGeometry().setFromPoints(pts);
          line = new THREE.LineSegments(g, new THREE.LineBasicMaterial({color: a.t === 'scribe' ? '#ffffff' : '#ffb400', depthTest: false, transparent: true}));
          // only connect points of the same path
          const ix = []; for (let i = 1; i < N; i++) if (segIdx[i] === segIdx[i - 1]) ix.push(i - 1, i); g.setIndex(ix); line.renderOrder = 5;
        }
        fx.add(line);
      }
      const total = N + hop * rate;
      S.upd = u => {
        const k = clamp01(u) * total; // global point cursor including hops
        // map cursor to point index: each path end adds a hop of 'rate*.25' units
        let acc = 0, idx = -1, inHop = false, j = 0;
        for (j = 0; j < pathsV.length; j++) { const L = pathsV[j].length; if (k < acc + L) { idx = segIdx.indexOf(j) + Math.floor(k - acc); break; } acc += L; if (k < acc + rate * .25) { inHop = true; idx = segIdx.indexOf(j) + L - 1; break; } acc += rate * .25; }
        if (idx < 0) idx = N - 1;
        const done = u >= 1 ? N : u < 0 ? 0 : idx + 1;
        if (inst) {
          inst.count = done;
          if (a.t === 'weld' || a.t === 'tack' || a.t === 'plasma') {
            for (let i = Math.max(0, done - 40); i < done; i++) { const age = (done - 1 - i) / 30; inst.setColorAt(i, hot[0].clone().lerp(hot[1], clamp01(1 - age))); }
            if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
          }
        }
        if (line) {
          if (a.t === 'hose') line.children.forEach((m, jj) => m.geometry.setDrawRange(0, u >= 1 ? Infinity : jj < j ? Infinity : jj === j ? Math.floor(m.userData.n * clamp01((k - acc) / pathsV[jj].length) / 3) * 3 : 0));
          else line.geometry.setDrawRange(0, Math.max(0, (done - 1) * 2));
          line.visible = u >= 0;
        }
        if (tool) {
          tool.visible = u >= 0 && u < 1;
          if (tool.visible) {
            const p = pts[Math.min(idx, N - 1)], n = outward(p);
            const tilt = n.clone().add(new THREE.Vector3(0, .6, 0)).normalize();
            const lift = a.t === 'grind' ? 0 : a.t === 'deburr' ? 0 : .5;
            aim(tool, p.clone().add(tilt.clone().multiplyScalar(lift + (inHop ? 4 : 0))), tilt.clone().negate());
            const arc = tool.userData.arc, light = tool.userData.light, live = !inHop && a.t !== 'reach';
            if (arc) { arc.visible = live; arc.scale.setScalar(live ? 3.5 + Math.random() * 2.5 : 0); }
            if (light) light.intensity = live ? 40 + Math.random() * 60 : 0;
            if (tool.userData.spin) tool.userData.spin.rotation.y = performance.now() / 20;
            if (live) {
              if (a.t === 'weld' || a.t === 'tack') this.sparks.emit(p, n, 3, 18);
              if (a.t === 'grind') this.gsparks.emit(p, n.clone().add(new THREE.Vector3(0, 0, 1)).normalize(), 8, 45);
              if (a.t === 'plasma') this.psparks.emit(p, new THREE.Vector3(0, -1, 0), 5, 25);
            }
            if (a.t === 'deburr') tool.position.add(n.clone().cross(new THREE.Vector3(0, 0, 1)).normalize().multiplyScalar(Math.sin(performance.now() / 70) * .8));
          }
        }
        S.sub = pathsV.length > 1 ? `${a.t === 'weld' ? 'Weld' : a.t === 'tack' ? 'Tack' : 'Joint'} ${Math.min(j + 1, pathsV.length)} of ${pathsV.length}` : '';
      };
      S.cur = () => 0;
      break; }
    case 'fit': case 'deliver': case 'transport': case 'laminate': {
      const offs = on.map(m => {
        if (a.t === 'deliver') return new THREE.Vector3(0, 45, 0);
        if (a.t === 'transport') return new THREE.Vector3(120, 0, 0);
        if (a.t === 'laminate') { const z = m.userData.ctr.z - this.center.z; return new THREE.Vector3(0, 0, z * 1.5 + (z >= 0 ? 2 : -2)); }
        if (a.frm) return new THREE.Vector3(...a.frm);
        const c = m.userData.ctr, r = Math.hypot(c.x, c.y);
        return r > 3 ? new THREE.Vector3(c.x / r * 25, c.y / r * 25, 0) : new THREE.Vector3(0, 30, 0);
      });
      S.dur = a.t === 'transport' ? 4 : 2.2; S.n = 1;
      let crate = null;
      if (a.t === 'deliver' && on.length) {
        const bb = new THREE.Box3(); on.forEach(m => bb.expandByObject(m));
        crate = new THREE.Box3Helper(bb, '#b07a3c'); fx.add(crate);
      }
      let tag = null;
      if (a.t === 'transport') { tag = textSprite('At the job shop', {bg: '#111', color: '#fff'}); tag.position.copy(this.center).add(new THREE.Vector3(0, 18, 0)); fx.add(tag); }
      S.upd = u => {
        let e;
        if (a.t === 'transport') e = u < 0 ? 0 : u < .4 ? ease(u / .4) : u < .6 ? 1 : u < 1 ? 1 - ease((u - .6) / .4) : 0;
        else e = u < 0 ? 1 : 1 - ease(clamp01(u));
        on.forEach((m, i) => m.position.copy(m.userData.home).add(offs[i].clone().multiplyScalar(e)));
        if (crate) crate.visible = u >= 0 && u < 1.2;
        if (tag) tag.visible = u > .35 && u < .65;
      };
      break; }
    case 'flip': {
      S.dur = 4; const c = new THREE.Vector3(); { const bb = new THREE.Box3(); on.forEach(m => bb.expandByObject(m)); bb.getCenter(c); }
      const q = new THREE.Quaternion(), ax = new THREE.Vector3(1, 0, 0);
      S.upd = u => {
        const ang = u < 0 || u >= 1 ? 0 : (u < .45 ? ease(u / .45) : u < .55 ? 1 : 1 - ease((u - .55) / .45)) * Math.PI;
        q.setFromAxisAngle(ax, ang);
        on.forEach(m => { m.position.copy(m.userData.home).sub(c).applyQuaternion(q).add(c); m.quaternion.copy(q).multiply(m.userData.homeQ); });
        S.sub = u > .4 && u < .6 ? 'Flipped (shown turning back so the model stays in place)' : '';
      };
      break; }
    case 'spin': {
      S.dur = 6;
      S.upd = u => {
        let w = 0; if (u >= 0 && u < 1) { w = a.estop ? (u < .6 ? 1 : Math.max(0, 1 - (u - .6) / .08)) : a.stall ? (u < .5 ? 1 : 1 - (u - .5) * 1.6) : 1; }
        const ang = (performance.now() / 1000) * 2.5 * w; this._spinA = (this._spinA || 0) + (w ? 0.04 * w : 0);
        const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), this._spinA);
        on.forEach(m => { m.position.copy(m.userData.home).applyQuaternion(q); m.quaternion.copy(q).multiply(m.userData.homeQ); });
        S.sub = a.estop && u > .6 ? 'E-STOP pressed' : a.stall && u > .5 ? 'Stalled: frame takes the torque' : 'Spinning';
        if (a.estop && u > .6 && u < .75) this.renderer.setClearColor('#f6d0cc'); else this.renderer.setClearColor('#eef0f2');
      };
      break; }
    case 'thrust': {
      S.dur = 4;
      S.upd = u => { const e = u < 0 || u >= 1 ? 0 : Math.sin(clamp01(u) * Math.PI) * 6; on.forEach(m => m.position.copy(m.userData.home).add(new THREE.Vector3(0, 0, -e))); };
      break; }
    default: { // per-body effects: mark, count, measure, square, wipe, heat, grease, spray, oil, clamp, fixture, decide, inspect, bore, dial, shimstack, feeler, shim, setup
      const list = on.length ? on : this.focus;
      const per = {mark: .7, count: .35, measure: 1.1, square: .8, wipe: .8, heat: 0, grease: .9, spray: .6, oil: 0, clamp: .4, fixture: 0, decide: 0, inspect: 0, bore: 0, dial: 0, shimstack: 0, feeler: 1, shim: 1.2, setup: 0}[a.t] ?? .5;
      const items = (a.t === 'feeler' || a.t === 'shim') ? (a.pts || []).map(p => V3(p)) : list.map(m => m.userData.ctr);
      const K = items.length; S.n = K;
      S.dur = Math.max(a.t === 'setup' ? 4 : 3, K * per);
      if (a.t === 'inspect' && pathsV.length) S.dur = Math.max(4, pathsV.length * .8);
      const sprites = [];
      const labelOf = (m, i) => a.t === 'count' ? String(i + 1) : a.t === 'mark' ? (/^[A-Z]{2}-\d/.test(m.userData.key) ? m.userData.key : m.userData.key) : '';
      if (a.t === 'mark' || a.t === 'count') list.forEach((m, i) => { const s = textSprite(labelOf(m, i), {bg: a.t === 'mark' ? 'rgba(255,214,0,.95)' : '#111', color: a.t === 'mark' ? '#111' : '#fff', size: 26, scale: .8}); s.position.copy(m.userData.ctr).add(new THREE.Vector3(0, 2, 0)); fx.add(s); sprites.push(s); });
      if (a.t === 'measure' || a.t === 'square') list.forEach(m => {
        const bb = new THREE.Box3().setFromObject(m), sz = bb.getSize(new THREE.Vector3()); const ax = sz.x >= sz.y && sz.x >= sz.z ? 'x' : sz.y >= sz.z ? 'y' : 'z';
        const p0 = bb.min.clone(), p1 = bb.min.clone(); p1[ax] = bb.max[ax]; const off = new THREE.Vector3(0, 1.5, 0); p0.add(off); p1.add(off);
        const g = new THREE.Group(); const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([p0, p1]), new THREE.LineBasicMaterial({color: '#0a5cff', depthTest: false})); ln.renderOrder = 6; g.add(ln);
        for (const e of [p0, p1]) { const t = new THREE.Mesh(new THREE.SphereGeometry(.35, 8, 6), new THREE.MeshBasicMaterial({color: '#0a5cff', depthTest: false})); t.position.copy(e); t.renderOrder = 6; g.add(t); }
        const s = textSprite(a.t === 'square' ? 'square ✓' : (sz[ax] / 2.54).toFixed(2) + ' in', {bg: '#0a5cff', color: '#fff', size: 24, scale: .8}); s.position.copy(p0.clone().add(p1).multiplyScalar(.5)).add(new THREE.Vector3(0, 2, 0)); g.add(s);
        fx.add(g); sprites.push(g);
      });
      if (a.t === 'wipe' || a.t === 'grease' || a.t === 'spray') { const rag = a.t === 'wipe' ? new THREE.Mesh(new THREE.BoxGeometry(5, 1.2, 4), M('#2f74c0', {metalness: 0, roughness: 1})) : a.t === 'grease' ? new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, 10, 12), M('#c0392b')) : new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 6, 12), M('#e0e0e0')); fx.add(rag); S.tool = rag; }
      if (a.t === 'grease') list.forEach(m => { const g = new THREE.Group(); const bb = new THREE.Box3().setFromObject(m); for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(.5 + Math.random() * .4, 8, 6), M('#e9d27a', {metalness: 0, roughness: .3})); const ang = Math.random() * Math.PI * 2, rr = Math.max(bb.max.x, 3) * .9; b.position.set(Math.cos(ang) * rr, Math.sin(ang) * rr, bb.min.z + Math.random() * (bb.max.z - bb.min.z)); g.add(b); } fx.add(g); sprites.push(g); });
      if (a.t === 'clamp' || a.t === 'fixture') list.slice(0, 8).forEach(m => { const bb = new THREE.Box3().setFromObject(m); const g = new THREE.Group(); const col = a.t === 'clamp' ? '#d23a2a' : '#c8a26b';
        if (a.t === 'clamp') { const c = new THREE.Mesh(new THREE.TorusGeometry(2.4, .5, 8, 16, Math.PI * 1.3), M(col)); c.position.set(bb.max.x, bb.getCenter(new THREE.Vector3()).y, bb.getCenter(new THREE.Vector3()).z); c.rotation.y = Math.PI / 2; g.add(c); }
        else { const f = new THREE.Box3Helper(bb.clone().expandByScalar(1.2), col); g.add(f); }
        fx.add(g); sprites.push(g); });
      if (a.t === 'feeler' || a.t === 'shim') items.forEach(p => { const g = new THREE.Group(); const blade = new THREE.Mesh(new THREE.BoxGeometry(4, .08, 1.2), M('#e6c229', {metalness: .9, roughness: .2})); g.add(blade); if (a.t === 'shim') { for (let k = 0; k < 3; k++) { const s = new THREE.Mesh(new THREE.BoxGeometry(5, .05, 5), M('#c8ccd2', {metalness: .9})); s.position.y = -.1 - k * .06; g.add(s); } } g.position.copy(p); fx.add(g); sprites.push(g); });
      if (a.t === 'decide' || a.t === 'setup') { const s = textSprite(a.t === 'decide' ? '?  decision / order' : ICONS[a.icon] || 'setup', {bg: a.t === 'decide' ? '#ffb400' : '#111', color: a.t === 'decide' ? '#111' : '#fff', size: 34, scale: 1.4}); s.position.copy(this.center).add(new THREE.Vector3(0, 14, 0)); fx.add(s); sprites.push(s); if (a.t === 'setup') { this.overlay?.remove(); this.overlay = document.createElement('div'); this.overlay.className = 'ovl'; this.overlay.innerHTML = `<div class="big">${EMO[a.icon] || '🛠'}</div><div>${ICONS[a.icon] || 'Lab setup'}: no machine parts</div>`; this.canvas.parentElement.appendChild(this.overlay); s.visible = false; } }
      if (a.t === 'heat') { const s = textSprite('🌡 ' + (a.temp || 'hot'), {bg: '#c0392b', color: '#fff', size: 28}); s.position.copy(list[0]?.userData.ctr || this.center).add(new THREE.Vector3(0, 12, 0)); fx.add(s); sprites.push(s); }
      if (a.t === 'bore' || a.t === 'dial') { const g = new THREE.Group(); const rod = new THREE.Mesh(new THREE.CylinderGeometry(.35, .35, a.t === 'bore' ? 25 : 6, 10), M('#c0c4c9', {metalness: .9})); rod.rotation.z = Math.PI / 2; g.add(rod); const dial = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, .8, 24), M('#f4f4f4', {metalness: 0})); dial.rotation.x = Math.PI / 2; dial.position.set(0, 3, 0); g.add(dial); g.position.copy(list[0]?.userData.ctr || this.center); fx.add(g); S.tool = g; const s = textSprite(a.t === 'bore' ? '250.000 / +0.030 mm' : 'end play', {bg: '#111', color: '#fff', size: 24}); s.position.copy(g.position).add(new THREE.Vector3(0, 10, 0)); fx.add(s); sprites.push(s); }
      if (a.t === 'shimstack') list.forEach(m => { const bb = new THREE.Box3().setFromObject(m); const r = new THREE.Mesh(new THREE.TorusGeometry(Math.max(bb.max.x, 3) * .95, .25, 6, 48), M('#e6c229', {metalness: .9})); r.position.set(0, 0, bb.max.z + .3); fx.add(r); sprites.push(r); });
      let mag = null, checks = [];
      if (a.t === 'inspect') { mag = magnifier(); fx.add(mag); checks = pathsV.map(p => { const s = textSprite('✓', {bg: '#00a05a', color: '#fff', size: 26, scale: .6}); s.position.copy(p[p.length - 1]).add(new THREE.Vector3(0, 1.5, 0)); fx.add(s); return s; }); }
      let qs = null; if (a.t === 'inspect' && !pathsV.length) { qs = textSprite('inspect ✓', {bg: '#00a05a', color: '#fff'}); qs.position.copy(this.center).add(new THREE.Vector3(0, 12, 0)); fx.add(qs); }
      S.upd = u => {
        const k = clamp01(u) * Math.max(1, K), i = Math.floor(k), f = k - i;
        const live = u >= 0 && u < 1;
        sprites.forEach((s, j) => s.visible = u >= 0 && (per === 0 || j < i || u >= 1 || (j === i && f > .3)));
        if (a.t === 'heat' || a.t === 'oil' || a.t === 'wipe' || a.t === 'spray' || a.t === 'decide' || a.t === 'fixture') {
          const pulse = .5 + .5 * Math.sin(performance.now() / 180);
          list.forEach((m, j) => {
            const shown = u >= 0 && (per === 0 || j <= i || u >= 1);
            if (a.t === 'heat') { m.material.emissive.set(shown && live ? '#ff3b00' : m.userData.kind === 'job' ? '#3a1600' : '#000'); m.material.emissiveIntensity = shown && live ? .4 + .5 * pulse : 1; }
            if (a.t === 'oil' || a.t === 'wipe' || a.t === 'spray') { m.material.roughness = shown ? .15 : .6; m.material.metalness = shown ? .8 : .25; }
            if (a.t === 'decide') m.material.emissiveIntensity = live ? .5 + 1.5 * pulse : 1;
          });
        }
        if (S.tool) { S.tool.visible = live; if (live) { const c = (items[Math.min(i, K - 1)] || this.center).clone(); if (a.t === 'bore' || a.t === 'dial') { S.tool.rotation.z = u * Math.PI * 2; S.tool.position.z = (list[0]?.userData.ctr.z || 0) + Math.sin(u * Math.PI * 3) * 3; } else { S.tool.position.copy(c).add(new THREE.Vector3(Math.sin(performance.now() / 150) * 3, 4, 0)); if (a.t === 'spray') this.psparks.emit(S.tool.position, c.clone().sub(S.tool.position).normalize(), 4, 20); } } }
        if (mag) { mag.visible = live && pathsV.length > 0; if (mag.visible) { const kk = clamp01(u) * pathsV.length, pi = Math.min(pathsV.length - 1, Math.floor(kk)), ff = kk - pi; const p = pathsV[pi]; const q = p[Math.min(p.length - 1, Math.floor(ff * p.length))]; mag.position.copy(q).add(new THREE.Vector3(0, 3, 0)); mag.lookAt(this.cam.position); } checks.forEach((s, j) => s.visible = u >= 0 && (j < clamp01(u) * pathsV.length - .9 || u >= 1)); }
        if (qs) qs.visible = u >= 0;
        if (a.t === 'feeler' || a.t === 'shim') sprites.forEach((s, j) => { if (j === i && live) s.children[0].position.x = 3 - 3 * clamp01(f * 2); else s.children[0].position.x = 0; });
        S.sub = K > 1 && per ? `${Math.min(i + 1, K)} of ${K}` : '';
      };
      break; }
    }
    return S;
  }
  applyTime(force) {
    const t = this.t;
    for (const s of this.timeline) { const u = (t - s.start) / s.dur; s.upd(u); s.u = u; }
    // tell the UI which step is live
    const cur = this.timeline.findIndex(s => s.u >= 0 && s.u < 1);
    if (this.onStep) this.onStep(cur, this.timeline[cur]?.sub || '', t / this.T);
  }
  seek(frac) { this.t = clamp01(frac) * this.T; this.applyTime(); }
  seekStep(i) { const s = this.timeline[Math.max(0, Math.min(this.timeline.length - 1, i))]; if (s) { this.t = s.start + .001; this.applyTime(); } }
  loop(now) {
    requestAnimationFrame(t => this.loop(t));
    const dt = Math.min(.05, (now - this.last) / 1000); this.last = now;
    if (!this.active) return;
    if (this.camAnim) { const t = Math.min(1, (now - this.camAnim.t0) / 800), e = ease(t); this.ctl.target.lerpVectors(this.camAnim.ft, this.camAnim.tt, e); this.cam.position.lerpVectors(this.camAnim.fp, this.camAnim.tp, e); if (t >= 1) this.camAnim = null; }
    if (this.build) { if (this.build.onFrame) this.build.onFrame(dt); this.applyBuild(); }
    if (this.timeline.length && this.playing) { this.t += dt * this.speed; if (this.t > this.T) this.t = 0; this.applyTime(); }
    else if (this.timeline.length) this.applyTime();
    this.sparks.step(dt); this.gsparks.step(dt); this.psparks.step(dt);
    this.ctl.update(); this.renderer.render(this.scene, this.cam);
  }
  // still image of a job at the end of its animation (for lane cards)
  snapshot(viz, built, w = 360, h = 210) {
    const keep = {size: this.renderer.getSize(new THREE.Vector2()), cam: this.cam.position.clone(), tgt: this.ctl.target.clone(), aspect: this.cam.aspect};
    const keepBuild = this.build;
    this.cam.aspect = w / h; // showJob frames for the picture's shape, not the page's
    this.showJob(viz, built, {thumb: true, at: 1e9});
    this.t = this.T - .6; this.applyTime();
    this.renderer.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix();
    const bg = this.scene.background; this.scene.background = new THREE.Color('#eef2f6'); this.ground.visible = false;
    for (const m of this.meshes) if (m.userData.kind === 'ghost') m.material.opacity = .045;
    this.renderer.render(this.scene, this.cam); this.scene.background = bg; this.ground.visible = true;
    for (const m of this.meshes) if (m.userData.kind === 'ghost') m.material.opacity = .09;
    const url = this.canvas.toDataURL('image/jpeg', .8);
    this.renderer.setSize(keep.size.x, keep.size.y, false); this.cam.aspect = keep.aspect; this.cam.updateProjectionMatrix();
    this.camAnim = null; this.cam.position.copy(keep.cam); this.ctl.target.copy(keep.tgt);
    if (keepBuild) { this.clearJob(); this.build = keepBuild; this.applyBuild(); }
    return url;
  }
}
const ICONS = {welder: 'Welder', gas: 'Gas + wire', plug: 'Power plug', safety: 'Extinguishers, first aid, eyewash', grinder: 'Grinders + discs', gauge: 'Measuring kit', can: 'Consumables', wrench: 'Torque wrench', taps: 'Taps + drills', plasma: 'Plasma table', hoist: 'Hoist', fire: 'Hot-work zone', fan: 'Ventilation', sop: 'Sign the SOPs'};
const EMO = {welder: '⚡', gas: '🧯', plug: '🔌', safety: '⛑', grinder: '🪚', gauge: '📏', can: '🧴', wrench: '🔧', taps: '🔩', plasma: '🔥', hoist: '🏗', fire: '🔥', fan: '🌬', sop: '📋'};
