"""Build data/viz.json: for every job in jobs.py, which CAD bodies it touches and
what animation shows the work (drill into these holes, weld along these lines...).

Run from build-app/:  python tools/build_viz.py
Needs numpy and scipy. Reads data/parts.json + data/mesh.bin (Fusion export) and
data/jobs.json (python tools/jobs.py > data/jobs.json).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geom import Model, circle, order_path

ROOT = os.path.dirname(HERE)
M = Model(os.path.join(ROOT, 'data/parts.json'), os.path.join(ROOT, 'data/mesh.bin'))
# stand-ins for parts not in the CAD get the indices the web viewer gives them (after the CAD bodies)
_n = len(M.bodies)
M.by_key['CYL'] = list(range(_n, _n + 2 * len(M.d['pins'])))
JOBS = json.load(open(os.path.join(ROOT, 'data/jobs.json')))['jobs']
IN = 2.54

def R(a):
    return [round(float(x), 2) for x in np.asarray(a).ravel()]

def paths_out(paths, maxpts=160):
    out = []
    for p in paths:
        p = np.asarray(p)
        if len(p) > maxpts:
            p = p[np.linspace(0, len(p) - 1, maxpts).astype(int)]
        out.append(R(p))
    return out

# ---------------- animation builders ----------------
def weld(A, B, tack=False, label=None, tol=0.32):
    ps = M.contact(M.select(A), M.select(B), tol=tol)
    if tack:  # 2 short tacks per joint
        t = []
        for p in ps:
            n = len(p)
            if n < 4:
                continue
            L = max(2, min(5, n // 6))
            for s in (0, n // 2):
                t.append(p[s:s + L])
        ps = t
    return dict(t='tack' if tack else 'weld', paths=paths_out(ps), label=label)

def wpath(paths, tack=False, label=None):
    return dict(t='tack' if tack else 'weld', paths=paths_out(paths), label=label)

def grind(A, B, label=None):
    return dict(t='grind', paths=paths_out(M.contact(M.select(A), M.select(B), tol=0.4), 60), label=label)

def scribe(A, B, label=None):
    return dict(t='scribe', paths=paths_out(M.contact(M.select(A), M.select(B), tol=0.4), 80), label=label)

def reach(A, B, label=None):
    return dict(t='reach', paths=paths_out(M.contact(M.select(A), M.select(B)), 40), label=label)

def edges(sel, n=10, label=None, t='deburr'):
    """Short routes along the edges of each body (mesh vertices sit on edges)."""
    out = []
    for i in M.select(sel):
        V = M.verts(i)
        if len(V) < 6:
            continue
        rng = np.random.default_rng(i)
        pick = V[rng.choice(len(V), min(len(V), 40), replace=False)]
        out.append(order_path(pick)[:n])
    return dict(t=t, paths=paths_out(out, 12), label=label)

def holes(spec, toward, op='drill', dia=0.43 * IN, length=2.5, back=0.0, axis=None, label=None, flip=False):
    hs = []
    for c, d, i in M.holes_from(spec, toward=toward, axis=axis):
        if flip:
            d = -d
        s = c - d * back
        hs.append(R(list(s) + list(d) + [length]))
    return dict(t=op, holes=hs, dia=round(dia, 2), label=label)

def hole_list(pts, op='drill', dia=1.0, label=None):
    return dict(t=op, holes=[R(list(p[0]) + list(p[1] / np.linalg.norm(p[1])) + [p[2]]) for p in pts], dia=round(dia, 2), label=label)

def simple(t, sel=None, label=None, **kw):
    d = dict(t=t, label=label)
    if sel is not None:
        d['on'] = M.select(sel)
    d.update(kw)
    return d

def fit(sel, frm=None, label=None):
    return simple('fit', sel, label, frm=frm)

def saw(sel, z=None, axis='z', label=None):
    """Band-saw cut: a blade plane through the bodies at the given coordinate (default: their end)."""
    ids = M.select(sel)
    cuts = []
    for i in ids:
        lo, hi = M.bbox(i)
        ax = 'xyz'.index(axis)
        at = z if z is not None else hi[ax]
        cuts.append(R(list((lo + hi) / 2) + [ax, at, float(np.max(hi - lo))]))
    return dict(t='saw', on=ids, cuts=cuts, label=label)

def plasma(paths, label=None):
    return dict(t='plasma', paths=paths_out(paths), label=label)

def bolts(spec, label=None, tool='wrench'):
    ids = M.select(spec)
    hs = []
    for c, d, i in M.holes_from(spec):
        if 'washer' in M.bodies[i]['n'].lower():
            continue
        hs.append(R(list(c) + list(d)))
    return dict(t='bolt', on=ids, holes=hs, tool=tool, label=label)

def feeler(A, B, shim=False, label=None):
    ps = M.contact(M.select(A), M.select(B), tol=0.4)
    pts = [R(p[len(p) // 2]) for p in ps if len(p) > 6][:24]
    return dict(t='shim' if shim else 'feeler', pts=pts, label=label)

# ---------------- body groups ----------------
LASER1 = 'SH-103 SH-112 SH-104 SH-117 SH-105 SH-116 SH-114 SH-106 SH-120 SH-108 SH-107 CH-103 CH-110@Base'
HSS = 'SH-101 SH-119 SH-111'
STUBS = 'SH-109 SH-113 SH-122 SH-124'
CORE = 'BOX-SLEEVE SEAT-BOX'
BOX = 'SH-103 SH-112 ' + CORE + ' THRUST-PLUG SH-119 SH-116 ' + STUBS
SEATS = 'RETAINER-F SEAT-FRONT SEAT-BOX THRUST-DISC THRUST-PLUG SEAT-REAR SEAL-LIP SEAL-CAP SP-BR'
TBOX = 'SH-104 SH-117 SH-111 SH-114 SH-106'
SOCK = 'SH-118'
FRAME = 'SH-101 SH-105'
HEAD = 'CH-101 CH-113 CH-102 CH-114'
MOUNTS = 'CH-103 CH-115 CH-116 NUT-CUT BOLT-PLATE'
PLATES = 'CH-103 CH-115 CH-116'  # the 2 bolt-on cutter plates
RING = 'PJ-111 PJ-112 PJ-113 PJ-114'
ROD = 'CH-106'
ALLBOLTS = 'BOLT-HEAD BOLT-CUT BOLT-WEDGE BOLT-PLATE'
WEDGE = 'CH-110 CH-117'
SPIN = HEAD + ' ' + MOUNTS + ' ' + WEDGE + ' CUTTER SEAL-VRING ' + ALLBOLTS
LF_NOTE = 'The launch frame (LF-200) is not in this 3D model.'

def br_front(): return 'KOYO-23228~z<19'
def br_rear(): return 'KOYO-23228~z>19'

V = {}
def J(id, hl='', anims=(), note='', props=(), view=None):
    V[id] = dict(hl=M.select(hl) if hl else [], anims=[a for a in anims if a], note=note, props=list(props), view=view)

# ---------- synthetic geometry ----------
# CH-101 bar lamination seams: outline of the bar front face, moved to each seam plane
bar = M.select('CH-101')[0]
BV = M.verts(bar)
zmin = BV[:, 2].min()
face = BV[np.abs(BV[:, 2] - zmin) < 0.05]
face = face[np.hypot(face[:, 0], face[:, 1]) > 7.5]  # outer outline only (skip hub holes)
ang = np.arctan2(face[:, 1], face[:, 0]); face = face[np.argsort(ang)]
seams = []
for zz in (zmin + 1.27, zmin + 2.54):
    s = face.copy(); s[:, 2] = zz; seams.append(np.vstack([s, s[:1]]))
# CH-113 hub stack ring seams on the OD
h = M.bbox(M.select('CH-113')[0])
hub_seams = [circle([0, 0, z], [0, 0, 1], 8.25, 36) for z in np.arange(h[0][2] + 1.27, h[1][2] - 0.1, 1.27)]
# socket-ring nuts inside SH-117 (front face z = 90.81), 1-1/4-7 heavy hex ~2 in across flats
nut_paths = [circle([x, 0, 90.75], [0, 0, 1], 2.7, 7) for x in (21.1, -21.1)]
sc = M.centre(M.select('SH-109')[0])
# intake-jet lateral port on SH-109 (45 deg), position approximate
port_c = np.array([sc[0] + 4.4 * math.cos(math.radians(-45)), sc[1] + 4.4 * math.sin(math.radians(-45)), 36.0])
port_d = np.array([sc[0], sc[1], 36.0]) - port_c; port_d /= np.linalg.norm(port_d)
# intermediate ring notches (Ø3.75 at (0,-6.92) in)
r1, r2 = M.select('SH-105')
notch1 = [circle([0, -6.92 * IN, M.centre(r1)[2] - 0.7], [0, 0, 1], 3.75 / 2 * IN, 48, -30, 240)]
notch2 = [circle([0, -6.92 * IN, M.centre(r2)[2] - 0.7], [0, 0, 1], 3.75 / 2 * IN, 48, -30, 240)]
# wedge blade outline (x ~ 0 plane)
blade = M.select('CH-110@Blade')[0]
BLV = M.verts(blade); BLV = BLV[BLV[:, 0] < BLV[:, 0].min() + 0.05]
bc = BLV.mean(0); BLV = BLV[np.argsort(np.arctan2(BLV[:, 2] - bc[2], BLV[:, 1] - bc[1]))]
blade_outline = [np.vstack([BLV, BLV[:1]]) + [-0.7, 0, 0]]
front_edge = BLV[BLV[:, 2] < BLV[:, 2].min() + 0.8]; front_edge = front_edge[np.argsort(front_edge[:, 1])] + [-0.65, 0, -0.1]
# bearing seat bolts (hole positions from the SH-121 laser DXFs, inches) and the rod's 8 rear holes
def ring_bolts(xy, z, d, length=1.6):
    return [(np.array([x * IN, y * IN, z - d * 0.6]), np.array([0, 0, float(d)]), length) for x, y in xy]
FRONT12 = [(5.51 * math.cos(a), 5.51 * math.sin(a)) for a in np.radians(np.arange(15, 375, 30))]
REAR8 = [(5.08, 2.1), (2.1, 5.08), (-2.1, 5.08), (-5.08, 2.1), (-5.08, -2.1), (-2.1, -5.08), (1.42, -5.31), (5.08, -2.1)]
ZF = M.bbox(M.select('SH-103')[0])[0][2]; ZR = M.bbox(M.select('SH-112')[0])[1][2]
ROD_Z = M.bbox(M.select('CH-106')[0])[1][2]
HUB8 = [(2.0 * math.cos(a), 2.0 * math.sin(a)) for a in np.radians(np.arange(0, 360, 45))]
HEAD12 = [(1.875 * math.cos(a), 1.875 * math.sin(a)) for a in np.radians(np.arange(0, 360, 30))]
ROD_F = M.bbox(M.select('CH-106')[0])[0][2]
WEDGE4 = [(2.85, 1.25), (2.85, -1.25), (-2.85, 1.25), (-2.85, -1.25)]
# front seal cover screws in FR
COVER6 = [(4.85 * math.cos(a), 4.85 * math.sin(a)) for a in np.radians(np.arange(0, 360, 60))]
# BX-T2 plug seam in the rear plate bore, and the seams of the BX-A rings
plug_seam = [circle([0, 0, z], [0, 0, 1], 11.0, 48) for z in (M.bbox(M.select('SH-112')[0])[0][2], ZR)]
_b = M.bbox(M.select('SEAT-BOX')[0])
_z0 = min(M.bbox(i)[0][2] for i in M.select('SEAT-BOX')); _z1 = max(M.bbox(i)[1][2] for i in M.select('SEAT-BOX'))
seat_seams = [circle([0, 0, z], [0, 0, 1], 13.7, 48) for z in np.linspace(_z0, _z1, 7)[1:]]
# RS stack: 6 seams on the 12 in OD and the weld to the rear plate, open at the pipe notch (6 o'clock)
rear_seams = [circle([0, 0, ZR + 1.27 * k], [0, 0, 1], 15.3, 60, 104, 332) for k in range(1, 7)]
rear_stitch = [circle([0, 0, ZR + 1.27 * k], [0, 0, 1], 15.3, 8, a0, 19) for k in (4, 5, 6) for a0 in np.linspace(104, 417, 8)]
rear_base = [circle([0, 0, ZR + 0.3], [0, 0, 1], 15.6, 60, 104, 332)]
# hose routes from the motor back to the thrust box
hoses = [np.array([[x, 8.5, 62], [x * 2, 12.5, 72], [x * 2.4, 13.5, 92], [x * 2.4, 13.5, 110]]) for x in (3.5, -3.5)]

# ================= jobs =================
# S: setup (no CAD parts)
for id, icon in [('S01', 'welder'), ('S02', 'gas'), ('S03', 'plug'), ('S04', 'safety'), ('S05', 'grinder'), ('S06', 'gauge'), ('S07', 'can'),
                 ('S08', 'wrench'), ('S09', 'taps'), ('S10', 'plasma'), ('S11', 'hoist'), ('S13', 'hoist'), ('S20', 'fire'), ('S21', 'fan'), ('S22', 'sop'), ('S23', 'welder')]:
    J(id, anims=[simple('setup', icon=icon)])
J('S25', anims=[wpath([np.array([[-6, 0, 0], [6, 0, 0]]), np.array([[-6, 3, 0], [6, 3, 0]])], label='Test beads on scrap')], props=['scrap'], view='scrap',
  note='Scrap coupons, not machine parts.')
# F: fixtures
J('F01', anims=[simple('measure', label='Straightedge and feelers across the table')], props=['table'], view='table')
J('F02', 'SH-103 SH-112', [simple('clamp', 'SH-103 SH-112', label='Clamp set for the box plates')], props=['table'])
J('F03', 'SEAT-BOX SH-118@Socket', [simple('fixture', 'SEAT-BOX SH-118@Socket', label='Plywood discs that centre the bearing seat and the socket ring')])
J('F04', FRAME + ' SH-104', [simple('fixture', FRAME, label='Stand and spacers that hold the ring plates')], props=['table'])
J('F05', HEAD, [simple('fixture', HEAD, label='Squaring fixture and wooden hub mandrel')])
J('F06', 'CH-103', [simple('clamp', 'CH-103', label='Clamp that holds each 4-slice stack')])
J('F07', 'SH-108', [simple('fixture', 'SH-108', label='R 10.0 in template for checking the skin roll')])
# R: receiving and prep
J('R01', LASER1, [simple('deliver', LASER1, label='SendCutSend pallet, 370 lb')])
J('R02', LASER1, [simple('count', LASER1, label='Count against the DXF list'), simple('measure', 'SH-103 SH-112 SH-104 SH-117', label='Caliper thickness, straightedge flatness')])
J('R03', LASER1, [simple('mark', LASER1, label='Paint-marker part number, FRONT and 12 o\'clock')])
J('R25', HSS + ' SH-118@Pin', [simple('deliver', HSS + ' SH-118@Pin', label='Speedy: tubes, flat bar, 58 blocks')])
J('R04', HSS, [simple('count', HSS, label='24 HSS 2x2x1/4 pieces + 58 blocks')])
J('R05', 'BOX-SLEEVE ' + STUBS, [simple('mark', 'BOX-SLEEVE ' + STUBS, label='Tag with BOM number')])
J('R06', 'BOX-SLEEVE', [simple('measure', 'BOX-SLEEVE', label='ID at 12/3/6/9 at both ends, wall at 4 places')])
J('R08', HSS, [simple('mark', HSS, label='Number tubes 1-8, B1-B8, S1-S8'), simple('square', HSS, label='Square check each end'), edges(HSS, label='Knock off saw burrs')])
J('R09', HSS, [simple('measure', HSS, label='Caliper 4 corners, write it on the piece')])
J('R12', HSS, [grind(HSS, 'SH-103 SH-112 SH-104 SH-117', label='Flap disc 1 in back from both ends, 4 faces')])
J('R13', LASER1, [simple('inspect', LASER1, label='Feel both faces for leftover burrs')])
J('R14', LASER1, [simple('wipe', LASER1, label='Acetone on both faces')])
J('R15', 'SH-103', [hole_list(ring_bolts(FRONT12, ZF, 1), op='tap', dia=0.375 * IN, label='Tap 3/8-16, 12 holes')], view='front')
J('R29', SEATS, [simple('count', SEATS, label='22 seat rings: count and mark'), simple('inspect', SEATS, label='Check for leftover burrs'), simple('measure', SEATS, label='Stack heights, try the bearing')], view='bench', note='BX-A is drawn as 3 rings of 1/2 in; the real parts are 6 rings of 1/4 in.')
J('R31', 'RETAINER-F', [hole_list(ring_bolts(COVER6, ZF - 4.4, 1), op='drill', dia=0.201 * IN, label='6 x #7 drill'), hole_list(ring_bolts(COVER6, ZF - 4.4, 1), op='tap', dia=0.25 * IN, label='Tap 1/4-20')])
J('R27', 'SEAT-REAR SEAL-LIP SEAL-CAP', [edges('SEAT-REAR', label='Bevel the outside edges', t='deburr'), hole_list(ring_bolts(REAR8, ZR + 10.8, -1), op='drill', dia=0.53 * IN, label='Seal parts: open the 8 holes to 17/32')], view='rear')
J('R28', 'SH-124', [simple('deliver', 'SH-124', label='1/4 in pipe nipple')])
J('R17', 'SH-103 SH-112', [hole_list(ring_bolts(FRONT12, ZF, 1, 1.2), op='plug', dia=0.375 * IN, label='Front seat holes')])
J('R32', 'SH-109', [simple('measure', 'SH-109', label='Check 3.50 in outside, 0.216 in wall'), saw('SH-109', label='Cut 10-1/4 in off the long pipe'), grind('SH-109', 'SH-103 SH-112', label='Grind weld zones bright')])
SMALL = 'SH-122 SH-124'
J('R18', SMALL, [saw(SMALL, label='Saw stubs to length'), grind(SMALL, 'SH-103 SH-112', label='Grind weld zones bright')])
J('R20', 'SH-103 SH-112 SH-116', [grind('SH-103 SH-112', 'SH-119 SH-116 ' + CORE + ' ' + STUBS, label='Strut footprints, rib lines, sleeve band, stub holes'), grind('SH-116', 'SH-103 SH-112 ' + CORE, label='Rib edges')])
J('R26', 'BOX-SLEEVE', [saw('BOX-SLEEVE', label='Cut to longest strut minus the BX-A stack (~3.150 in)'), simple('measure', 'BOX-SLEEVE', label='Check against the longest strut')])
J('R21', CORE, [grind(CORE, 'SH-103 SH-112 SH-116', label='Bevel the sleeve rear end, V on the ring edges')])
J('R22', 'SH-103 SH-112', [scribe('SH-103 SH-112', 'SH-119 SH-116 ' + CORE, label='Scribe strut and rib positions')])
J('R23', TBOX + ' ' + SOCK, [grind('SH-104 SH-117', 'SH-111 SH-114 SH-106 SH-118@Socket', label='Strut footprints, band and gusset lines, socket circle'), grind('SH-114 SH-106', 'SH-104 SH-117', label='Welded edges')])
J('R24', 'SH-104 SH-117', [scribe('SH-104 SH-117', 'SH-111 SH-114 SH-106', label='Lay out struts, bands, gussets')])
# U: sub-welds
NOZ = [M.centre(i) for i in M.select('SH-113')]
noz_front = [(np.array([c[0], c[1], ZF]), np.array([0, 0, 1.0]), 0.75 * IN) for c in NOZ]
J('R34', 'SH-113', [simple('deliver', 'SH-113', label='6 Sch 80 nipples, 4 hex plugs, tap and drill')])
J('R35', 'JET-TIP@Body', [simple('deliver', 'JET-TIP@Body', label='Fan spray tips')])
J('R33', 'SH-113', [saw('SH-113', label='Cut one threaded end off, 7-1/4 in left'), hole_list(noz_front, op='drill', dia=37 / 64 * IN, label='37/64 drill, 3/4 deep'), hole_list(noz_front, op='tap', dia=0.675 * IN, label='Tap 3/8-18 NPT'), grind('SH-113', 'SH-103 SH-112', label='Grind weld zones bright')])
J('A27', 'JET-TIP SH-113 SH-103', [fit('JET-TIP', [0, 0, -12], label='2 fan tips on top, 2 sweep plugs below'), hole_list(noz_front, op='bolt', dia=0.675 * IN, label='Screw in 2 fan tips and 2 sweep plugs')], view='front')
J('U05', 'SH-109', [hole_list([(port_c - port_d * 3, port_d, 4.0)], dia=11 / 64 * IN, label='11/64 in jet hole at 45 deg (position approximate)')], props=['lateral'])
J('U06', 'SH-109', [wpath([circle(port_c, port_d, 1.15, 30)], label='Seal-weld the lateral all round')], props=['lateral'])
J('U07', 'SH-109', [simple('inspect', 'SH-109', ref=['U06'], label='Wire-brush, fillet gauge, pinholes')], props=['lateral'])
# B: bulkhead box
J('B21', 'THRUST-PLUG SEAT-BOX', [simple('decide', 'THRUST-PLUG SEAT-BOX', label='Weld sizes approved Dec 21')])
J('R30', 'THRUST-DISC', [simple('count', 'THRUST-DISC', label='Shim ring 8.75 x 9.25 in, goes behind BX-T1')], note='The shim ring is not in the 3D model.')
J('B22', 'THRUST-PLUG SH-112', [fit('THRUST-PLUG', [0, 0, -20], label='Plug into the bore, flush both faces')], props=['table'], view='front')
J('B23', 'THRUST-PLUG SH-112', [wpath(plug_seam, label='Plug to the bore, both faces, short opposite runs')], view='rear')
J('B24', 'SH-112 BOX-SLEEVE', [fit('BOX-SLEEVE', [0, 0, -25], label='Sleeve on the rear plate, bevel down')], props=['table'], view='box')
J('B25', 'SH-112 BOX-SLEEVE', [weld('BOX-SLEEVE', 'SH-112', label='Outside: fill the bevel, then 1/4 in fillet'), wpath([circle([0, 0, M.bbox(M.select('SH-112')[0])[0][2]], [0, 0, 1], 12.38, 48)], label='Inside: 3/16 in fillet all round')], view='box')
J('B26', 'SH-112 ' + CORE, [fit('SEAT-BOX', [0, 0, -30], label='Stack the rings on the sleeve'), wpath(seat_seams, label='Seams, 1/8 in groove, ground flush')], view='box')
J('B01', 'SH-112 SH-119 ' + CORE, [fit('SH-119', [0, 0, -25], label='8 struts onto their footprints')], props=['table'], view='box')
J('B02', 'SH-103', [fit('SH-103', [0, 0, -30])], view='box')
J('B03', 'SH-119 ' + CORE, [feeler('SH-119 ' + CORE, 'SH-103', shim=True, label='Feeler, then stack 2x2 shims to bear')], view='box')
J('B04', 'SH-116 ' + CORE + ' SH-119', [reach('SH-116 ' + CORE + ' SH-119', 'SH-103 SH-112', label='Dry run: can the gun reach each joint?')], view='box')
J('B05', 'SH-119 SEAT-BOX', [weld('SH-119 SEAT-BOX', 'SH-103 SH-112', tack=True, label='Tacks, opposite pairs')], view='box')
J('B06', 'SH-119 ' + CORE, [feeler('SH-119 ' + CORE, 'SH-103', label='0.002 in must not enter')], view='box')
J('B07', 'SH-116', [fit('SH-116', None)], view='box')
J('B08', 'SH-116', [weld('SH-116', CORE + ' SH-103 SH-112', tack=True, label='Tack the 16 ribs')], view='box')
for id, ln in [('B09', '1,5'), ('B10', '3,7'), ('B11', '2,6'), ('B12', '4,8')]:
    J(id, 'SH-116:l%s BOX-SLEEVE SEAT-BOX' % ln, [weld('SH-116:l%s' % ln, CORE, label='Ribs on lines %s to the sleeve and seat rings, 1/4 in' % ln.replace(',', ' and '))], view='box')
J('B13', 'SH-116 SH-119 SH-112 ' + CORE, [weld('SH-116', 'SH-112', label='1) Ribs to SH-112, 1/4 in both sides'),
                                          weld('SH-119', 'SH-112', label='2) Struts to SH-112, 3/16 all round')], view='rear')
J('B14', BOX, [simple('flip', BOX, label='Flip the box front-plate down (2 people)')])
J('B15', 'SH-116 SH-119 SH-103 ' + CORE, [weld('SH-116', 'SH-103', label='Ribs to SH-103'), weld('SEAT-BOX', 'SH-103', label='Front seat ring to SH-103'), weld('SH-119', 'SH-103', label='Struts to SH-103')], view='front')
J('B27', 'SEAT-REAR', [fit('SEAT-REAR', [0, 0, 25], label='Stack the 7 rings, line up the bores, clamp')], props=['table'], view='rear')
J('B28', 'SEAT-REAR', [wpath(rear_seams[:3], label='Seams 1 to 3, all round except the notch'), wpath(rear_stitch, label='Seams 4 to 6, 8 stitches x 2 in')], view='rear')
J('B29', 'SEAT-REAR', [simple('bore', 'SEAT-REAR', label='Try the bearing, dress the bore'), hole_list(ring_bolts(REAR8, ZR + 8.9, -1), op='drill', dia=0.4219 * IN, label='Drill 27/64, 1-1/8 in deep'), hole_list(ring_bolts(REAR8, ZR + 8.9, -1), op='tap', dia=0.5 * IN, label='Tap 1/2-13')], view='rear')
J('B30', 'SEAT-REAR SH-112', [fit('SEAT-REAR', [0, 0, 25], label='Stack on the rear plate, notch at 6 o\'clock'), wpath(rear_base, label='3/8 in fillet, 1/2 in beside the notch')], view='rear')
J('B16', STUBS, [fit(STUBS, [0, 0, 40])], view='box')
J('B17', STUBS + ' SH-103 SH-112', [weld(STUBS, 'SH-103', label='Stubs at the front plate'), weld(STUBS, 'SH-112', label='Stubs at the rear plate')], view='box')
J('B18', BOX, [simple('inspect', BOX, ref=['B23', 'B25', 'B26', 'B09', 'B10', 'B11', 'B12', 'B13', 'B15', 'B28', 'B30', 'B17'], label='Wire-brush and gauge every weld')])
J('B19', BOX, [simple('bore', 'SEAT-BOX', label='Try the real bearing in the seat'), simple('measure', BOX, label='Plate gap at 8 places, flatness, photos')], view='front')
# G: wedge
J('G01', 'CH-110@Blade', [simple('decide', 'CH-110@Blade', label='Blade not cut: pick how')])
J('G02', 'CH-110@Blade', [plasma(blade_outline, label='Plasma the profile (skip for a laser blank)'), edges('CH-110@Blade', label='Hard wheel: 4 edge chamfers', t='grind')])
J('G03', 'CH-110@Base', [edges('CH-110@Base', label='Grind weld zones'), simple('clamp', 'CH-110@Base', label='Stack and pin in line')])
J('G04', 'CH-110', [simple('heat', 'CH-110', label='Preheat ~300 F (check the sheet)', temp='300 F'), weld('CH-110@Blade', 'CH-110@Base', label='Both sides, full 7.5 in, end returns')])
J('G07', 'CH-110@Blade', [simple('deliver', 'CH-110@Blade', label='Hardfacing wire or rod')])
J('G05', 'CH-110@Blade', [wpath([front_edge], label='Thin hardfacing passes on the chamfered edges')])
J('G06', 'CH-110', [simple('inspect', 'CH-110', ref=['G04', 'G05'], label='No cracks; FHCS sits flush')])
# T: thrust box
J('T01', 'SH-118@Pin', [edges('SH-118@Pin', label='Deburr, mark the pipe side'), holes('BOLT-PIN#0,6', 'SH-117', op='annular', dia=1.3125 * IN, length=8.5, back=-3, axis=[0, 0, 1], label='Ø1-5/16 clearance, mag drill + annular cutter')], view='rear')
J('T16', 'BOLT-PIN#0,6', [simple('deliver', 'BOLT-PIN#0,6', label='4 heavy hex nuts, 2 bolts 1-1/4-7')])
J('T02', 'SH-117', [fit('SH-117', None), holes('BOLT-PIN#0,6', 'SH-104', op='plug', dia=1.25 * IN, length=2.5, axis=[0, 0, -1], back=-1.5)], props=['nuts'], view='thrustin')
J('T03', 'SH-117', [wpath(nut_paths, label='Nuts to the inside face, around the flats')], props=['nuts'], view='thrustin')
J('T04', 'SH-117 SH-111 SH-104', [fit('SH-117', [0, 0, 25]), fit('SH-111', [0, 0, -20]), fit('SH-104', [0, 0, -25])], props=['table'], view='tbox')
J('T05', 'SH-111', [feeler('SH-111', 'SH-104', shim=True, label='Shim to 0.002 in')], view='tbox')
J('T06', 'SH-111', [weld('SH-111', 'SH-104 SH-117', tack=True, label='2 tacks per end, opposite pairs')], view='tbox')
J('T07', 'SH-111', [feeler('SH-111', 'SH-104', label='Re-feeler after tacking')], view='tbox')
J('T08', 'SH-111 SH-104 SH-117', [weld('SH-111', 'SH-104', label='Struts to SH-104, all round'), weld('SH-111', 'SH-117', label='Struts to SH-117')], view='tbox')
J('T09', 'SH-114 SH-106', [fit('SH-114', None), fit('SH-106', None)], view='tbox')
J('T10', 'SH-114 SH-106', [weld('SH-114', 'SH-104 SH-117', label='Bands to both plates'), weld('SH-106', 'SH-104 SH-117 SH-114', label='Gussets to plates and band')], view='tbox')
J('T11', 'SH-118@Socket PJ-101@Pipe', [simple('deliver', 'SH-118@Socket PJ-101@Pipe', label='Cierra: 14 pipes, socket ring')])
J('T12', 'SH-118@Socket', [simple('square', 'SH-118@Socket', label='Ends square within 1/32 in'), grind('SH-118@Socket', 'SH-117 SH-118@Pin', label='Grind OD and pin-block spots')])
J('T13', TBOX + ' ' + SOCK, [simple('flip', TBOX, label='Flip: SH-117 rear face up'), fit('SH-118', [0, 0, 25]), holes('BOLT-PIN#0,6', 'SH-104', op='plug', dia=1.25 * IN, length=6, axis=[0, 0, -1], back=-6)], view='rear')
J('T14', SOCK + ' SH-117', [weld('SH-118@Socket', 'SH-117', label='Ring OD to SH-117 all round'), weld('SH-118@Pin', 'SH-118@Socket SH-117', label='Pin blocks to the bore and plate')], view='rear')
J('T15', TBOX + ' ' + SOCK, [simple('inspect', TBOX + ' ' + SOCK, ref=['T03', 'T08', 'T10', 'T14'], label='Gauge every weld; bolts run in by hand')])
# C: cutterhead
B2 = HEAD + ' ' + SEATS + ' PJ-112'
J('C01', B2, [simple('deliver', B2, label='SK637269: cutterhead, seat rings, spigot')])
J('C02', HEAD, [simple('decide', HEAD, label='Weld sizes approved Dec 21')])
J('C18', 'NUT-CUT BOLT-CUT BOLT-PLATE BOLT-WEDGE', [simple('deliver', 'NUT-CUT BOLT-CUT BOLT-PLATE BOLT-WEDGE', label='Nuts, cutter screws, 7/16 bolts, wedge screws')])
J('C20', 'CH-116', [simple('deliver', 'CH-116', label='1/2 x 3/4 flat bar for the gap blocks')])
J('C03', HEAD, [simple('mark', HEAD, label='Mark lam1 / lam2 / lam3 and the rest'), edges(HEAD, label='Check for burrs, grind weld zones')])
J('C04', 'CH-101', [simple('laminate', 'CH-101', label='lam1 front, lam2, lam3 rear; pin the holes; clamp every 4 in')])
J('C05', 'CH-101', [wpath(seams, label='Both layer seams, 5/16 V, all round, alternating sides')], view='head')
J('C06', 'CH-113', [simple('laminate', 'CH-113', label='10 rings on the wooden mandrel'), fit('CH-113', [0, 0, 12])], view='head')
J('C07', 'CH-113 CH-101', [wpath(hub_seams, label='9 ring seams, 3/16 V, flush'), weld('CH-113', 'CH-101', label='Hub to bar: 1/4 groove outside, 1/4 fillet in front')], view='head')
J('C08', 'CH-102', [fit('CH-102', [0, 0, 15], label='4 paddle plates on F5, gussets later')], view='head')
J('C09', 'CH-102 CH-114 CH-101 CH-113', [weld('CH-102', 'CH-101', label='Paddles to bar, 1/4 groove both sides'), weld('CH-102', 'CH-113', label='Paddles to hub, 1/4 groove', tol=0.6), fit('CH-114', [0, 0, 15], label='4 gussets'), weld('CH-114', 'CH-101 CH-102 CH-113', label='Gussets: 5/16 groove to bar, 1/4 fillet to paddle, 1/2 fillet to hub', tol=0.6)], view='head')
J('C19', 'CH-116', [simple('fixture', 'CH-116', label='Saw and slot 8 gap blocks at 27 deg')])
J('C10', PLATES, [simple('laminate', 'CH-103', label='8 slices + 4 gap blocks per plate in F6'), fit('CH-103 CH-116', [0, 0, -10])], view='headfront')
J('C11', PLATES, [weld('CH-103', 'CH-115', label='Gaps: 1.1 in away from the nut slot; plate ends: 4 in groove')], view='headfront')
J('C21', PLATES + ' CUTTER NUT-CUT', [simple('inspect', PLATES, ref=['C11'], label='Plate flat, nuts and cutter bolts fit')], view='headfront')
J('C14', HEAD, [simple('inspect', HEAD, ref=['C05', 'C07', 'C09'], label='Inspect'), simple('measure', 'CH-101', label='Straightedge inside the hub')])
J('C16', 'CH-101', [hole_list(ring_bolts(WEDGE4, zmin, 1, 3.0), op='tap', dia=0.5 * IN, label='Chase 27/64, tap 1/2-13, about 1 in deep')], view='headfront')
J('C22', MOUNTS + ' CH-101', [fit('NUT-CUT', [0, 0, -12], label='Nuts in the pockets'), fit(PLATES, [0, 0, -12], label='Plates on'), bolts('BOLT-PLATE@bolt', label='8 x 7/16-14 x 2-1/2')], view='headfront')
J('C23', 'CUTTER', [simple('decide', 'CUTTER', label='Pick the anti-stick coating')])
J('C17', 'CUTTER', [simple('spray', 'CUTTER', label='Anti-stick coating')])
# J: spindle rod
J('J11', ROD, [simple('deliver', ROD, label='140 mm chrome rod, 17 in, ~115 lb')])
J('J12', ROD, [simple('deliver', ROD, label='M10 taps + 8.5 mm bits')])
J('J13', ROD, [simple('measure', ROD, label='OD at 6 places'), simple('square', ROD, label='Pick the squarer end as the front')], view='bench')
J('J14', ROD, [hole_list([(a, b, 3.4) for a, b, _ in ring_bolts(HEAD12, ROD_F, 1)], dia=0.85, label='12 x 8.5 mm, 1.1 in deep, head as the guide')], view='bench')
J('J15', ROD, [hole_list([(a, b, 2.8) for a, b, _ in ring_bolts(HEAD12, ROD_F, 1)], op='tap', dia=1.0, label='Tap M10 x 1.5, 22 mm deep')], view='bench')
J('J16', ROD, [hole_list([(a, b, 3.2) for a, b, _ in ring_bolts(HUB8, ROD_Z, -1)], dia=27 / 64 * IN, label='8 x 27/64 on a 4.0 in circle'), hole_list([(a, b, 3.0) for a, b, _ in ring_bolts(HUB8, ROD_Z, -1)], op='tap', dia=0.5 * IN, label='Tap 1/2-13')], view='bench')
J('J17', ROD + ' SP-BR CH-113 KOYO-23228 KOYO-29328', [simple('wipe', ROD, label='Deburr and clean'), fit('KOYO-23228 KOYO-29328 SP-BR', [0, 0, 40], label='Dry-fit every ring and bearing')], view='bench')
# M: frame
J('M01', 'SH-105#0', [plasma(notch1, label='Plasma Ø3.75 notch at 6 o\'clock'), edges('SH-105#0', label='Grind the cut edge smooth', t='grind')], view='front')
J('M02', 'SH-105#1', [simple('decide', 'SH-105#1', label='Ring 2 notch size (motor mount)')])
J('M03', 'SH-105#1', [plasma(notch2, label='Notch ring 2 (size from M02)')], view='front')
J('M04', 'SH-105', [edges('SH-105', label='Deburr'), simple('wipe', 'SH-105', label='Degrease')])
J('M05', 'SH-101 SH-105', [fit('SH-101', [0, 0, -30]), fit('SH-105', [0, 30, 0])], props=['table'], view='frame')
J('M06', 'SH-101', [feeler('SH-101', 'SH-104 SH-112', shim=True, label='Shim the tubes to 0.006 in')], view='frame')
J('M07', 'SH-101', [weld('SH-101', 'SH-104 SH-112', tack=True, label='Tack the 8 tubes')], view='frame')
J('M08', 'SH-101', [feeler('SH-101', 'SH-104 SH-112', label='Re-feeler')], view='frame')
for id, ln in [('M09', '1,5'), ('M10', '3,7'), ('M11', '2,6'), ('M12', '4,8')]:
    J(id, 'SH-101:l' + ln, [weld('SH-101:l' + ln, 'SH-104 SH-112', label='Tubes %s, both ends, 3/16 all round' % ln.replace(',', ' and '))], view='frame')
J('M13', 'SH-105', [weld('SH-105', 'SH-101', label='Ring plates to the tubes')], view='frame')
J('M14', FRAME, [simple('inspect', FRAME, ref=['M09', 'M10', 'M11', 'M12', 'M13'], label='Inspect frame welds')])
J('M15', 'SEAT-BOX', [simple('bore', 'SEAT-BOX', label='Try the bearing in the seat again')], view='front')
# A: spindle and head
J('A18', 'SEAL-140 RETAINER-F SEAL-CAP', [simple('deliver', 'SEAL-140 RETAINER-F SEAL-CAP', label='Rear seal, Loctite 641 + 660, seat bolts')])
J('A25', 'SEAL-COVER SEAL-VRING', [simple('deliver', 'SEAL-COVER SEAL-VRING', label='Seal cover, 2 V-rings, RTV')])
J('A19', 'BRE-DUCK', [simple('deliver', 'BRE-DUCK', label='Duckbill valve')])
J('A01', ROD + ' ' + SEATS, [simple('wipe', ROD + ' ' + SEATS, label='Solvent + lint-free rags (not the bearings)')], view='bench')
J('A02', 'SEAT-FRONT RETAINER-F ' + br_front(), [simple('dial', ROD, label='Dry stack: end play 0.004 to 0.008 in'), simple('shimstack', 'RETAINER-F', label='Shims under the front retainer')], view='front')
J('A20', 'THRUST-DISC KOYO-29328', [fit('THRUST-DISC', [0, 0, -40], label='Shim ring and BX-T1 onto the rear plate, then the thrust bearing outer ring')], view='front')
J('A21', ROD + ' SP-BR KOYO-29328 ' + br_front(), [simple('oil', ROD, label='Loctite 641 on the rod'), fit(br_front(), [0, 0, 40], label='Front bearing, one hub length from the end'), fit('SP-BR', [0, 0, 40], label='Backing ring'), fit('KOYO-29328', [0, 0, 40], label='Thrust bearing inner ring + rollers')], view='bench')
J('A22', 'KOYO-29328 ' + br_front(), [simple('grease', 'KOYO-29328 ' + br_front(), label='Grease both bearings')], view='bench')
J('A09', ROD + ' SP-BR KOYO-29328 ' + br_front(), [fit(ROD + ' SP-BR KOYO-29328 ' + br_front(), [0, 0, -60], label='Lower into the box from the front')], view='front')
J('A23', 'SEAT-FRONT RETAINER-F', [fit('SEAT-FRONT', [0, 0, -30]), fit('RETAINER-F', [0, 0, -30], label='Shims, then the retainer'), hole_list(ring_bolts(FRONT12, ZF - 4.4, 1), op='bolt', dia=0.375 * IN, label='12 x 3/8-16 x 2-1/4')], view='front')
J('A12', ROD, [simple('dial', ROD, label='End play with a dial indicator')], view='front')
J('A26', 'SEAL-COVER ' + br_front(), [simple('grease', br_front(), label='Pack grease in front of the bearing'), fit('SEAL-COVER', [0, 0, -30], label='Seal cover on a bead of RTV'), hole_list(ring_bolts(COVER6, ZF - 4.4, 1), op='bolt', dia=0.25 * IN, label='6 x 1/4-20, cut to 3/8 in')], view='front')
J('A24', 'SEAL-LIP SEAL-CAP SEAL-140 ' + br_rear(), [fit(br_rear(), [0, 0, 25], label='Rear bearing, free to float'), fit('SEAL-LIP SEAL-CAP SEAL-140', [0, 0, 25], label='Lip ring, cap and seal'), hole_list(ring_bolts(REAR8, ZR + 10.8, -1), op='bolt', dia=0.5 * IN, label='8 x 1/2-13 x 1-3/4')], view='rear')
J('A14', 'BRE-DUCK', [fit('BRE-DUCK', [0, 0, 15])], view='rear')
J('A15', HEAD + ' ' + MOUNTS + ' SEAL-VRING BOLT-HEAD', [fit('SEAL-VRING', [0, 0, 15], label='V-ring onto the hub'), fit(HEAD + ' SEAL-VRING ' + MOUNTS, [0, 0, -40]), bolts('BOLT-HEAD', label='12 x M10 x 60, blue threadlocker, star pattern')], view='headfront')
J('A16', WEDGE + ' BOLT-WEDGE', [fit('CH-117', [0, 0, -15], label='Spacer CH-117'), fit('CH-110', [0, 0, -15], label='Wedge'), bolts('BOLT-WEDGE', label='4 x 1/2-13 x 2 flat heads')], view='headfront')
J('A17', 'CUTTER BOLT-CUT', [fit('CUTTER', [0, 0, -12]), bolts('BOLT-CUT', label='8 cutter screws into the trapped nuts, anti-seize')], view='headfront')
# D: drive bay
J('D01', 'MOTOR COUPLING', [simple('deliver', 'MOTOR COUPLING', label='Chain coupling delivered')])
J('D02', 'MOUNT BOLT-MOUNT', [simple('deliver', 'MOUNT BOLT-MOUNT', label='Plate steel, angle, bolts and nuts')])
J('D03', 'MOUNT@Bracket', [simple('fixture', 'MOUNT@Bracket', label='Cut and prep 4 angle brackets')])
J('D04', 'MOUNT@Bracket SH-101:l1,3,5,7 SH-101:l2,4,6,8', [weld('MOUNT@Bracket', 'SH-101', label='4 brackets to the tubes')], view='frame')
J('D05', 'COUPLING BOLT-HUB MOUNT BOLT-MOUNT MOTOR', [fit('COUPLING@spindle BOLT-HUB', [0, 0, 20], label='Hub on the rod face, 8 x 1/2-13'), fit('MOUNT@Plate', [0, 0, 25], label='Mount plate'), fit('COUPLING@motor MOTOR', [0, 0, 35], label='Motor with its hub'), bolts('BOLT-MOUNT', label='8 x 1/2-13 bolts and nuts'), fit('COUPLING@chain', [0, 25, 0], label='Wrap the chain, grease it')], view='rear')
J('D08', 'MOTOR', [simple('deliver', 'MOTOR', label='Motor on site')])
J('U08', 'SH-109', [simple('deliver', 'SH-109', label='Elbow on hand')])
J('D09', 'SH-113', [simple('deliver', 'SH-113', label='Manifold, hoses, elbows, barbs, clamps')])
J('D06', 'MOTOR', [simple('deliver', 'MOTOR', label='Hoses, fittings, HPU power')])
# Dec 22: 5 nozzle hoses from the manifold at (3.36, 3.36, 27.9) in, and the 1 in supply hose; centrelines in cm
water = [np.array(p) for p in [[[14.8, 14.8, 34.3], [14.5, 12.3, 36.8], [14.3, 10.4, 38.7], [14.1, 9.0, 40.2], [13.9, 8.0, 41.9], [13.4, 7.4, 44.0], [13.0, 7.1, 46.1], [12.5, 7.1, 47.9], [12.1, 7.3, 49.2], [11.8, 7.5, 50.3], [11.5, 7.7, 51.2], [11.2, 7.8, 52.2], [10.9, 7.8, 53.3], [10.7, 7.9, 54.3], [10.4, 8.0, 55.4], [10.0, 8.2, 56.6], [9.4, 8.3, 58.1], [8.9, 8.4, 59.8], [8.6, 8.5, 61.6], [8.5, 8.5, 63.5], [8.5, 8.5, 68.1]], [[-14.8, 14.8, 34.3], [-12.3, 14.7, 36.8], [-10.4, 14.6, 38.7], [-9.0, 14.5, 40.2], [-7.9, 14.4, 41.9], [-7.0, 14.4, 43.8], [-6.3, 14.3, 45.8], [-5.7, 14.4, 47.4], [-5.1, 14.5, 48.8], [-4.4, 14.7, 50.3], [-3.7, 14.8, 52.2], [-2.8, 14.9, 54.4], [-2.1, 15.1, 56.4], [-1.6, 15.3, 57.9], [-1.1, 15.5, 59.3], [-0.4, 15.6, 60.8], [0.5, 15.4, 62.6], [1.6, 15.0, 64.5], [2.8, 14.2, 66.0], [4.0, 13.1, 67.2], [6.8, 10.2, 69.5]], [[-20.9, 0.0, 34.3], [-19.0, 1.6, 36.8], [-17.5, 2.8, 38.7], [-16.4, 3.6, 40.2], [-15.6, 4.2, 42.1], [-14.9, 4.6, 44.5], [-14.3, 5.0, 47.1], [-13.6, 5.6, 49.5], [-13.0, 6.2, 51.7], [-12.5, 6.4, 53.6], [-12.2, 6.4, 55.7], [-12.2, 6.6, 58.2], [-12.3, 7.7, 61.5], [-12.1, 10.1, 65.6], [-11.3, 13.1, 70.0], [-9.1, 15.6, 73.6], [-5.6, 16.6, 75.8], [-1.7, 16.3, 76.5], [1.5, 15.0, 76.0], [3.8, 13.2, 74.7], [6.8, 10.2, 72.3]], [[20.9, 0.0, 34.3], [19.8, -2.2, 36.8], [18.9, -3.9, 38.7], [18.1, -5.2, 40.3], [16.3, -6.4, 42.6], [13.6, -7.6, 45.9], [11.2, -8.3, 49.5], [10.0, -8.6, 52.9], [10.1, -8.5, 55.7], [10.5, -8.7, 58.2], [10.5, -9.6, 60.7], [10.5, -10.7, 63.5], [11.0, -11.5, 66.5], [12.4, -11.3, 69.7], [14.5, -9.9, 72.7], [16.0, -7.3, 74.9], [16.5, -3.9, 76.2], [15.9, -0.6, 76.4], [14.7, 2.0, 75.8], [13.2, 3.9, 74.6], [10.2, 6.8, 72.3]], [[6.1, -15.1, 31.6], [9.4, -13.6, 31.6], [11.8, -12.5, 31.6], [14.1, -11.2, 31.6], [16.1, -9.0, 31.6], [17.6, -5.8, 32.1], [18.2, -2.3, 33.7], [17.7, 0.6, 36.7], [16.4, 2.3, 40.8], [15.0, 2.9, 44.9], [14.3, 2.6, 48.2], [14.4, 1.6, 50.8], [14.8, 0.5, 52.9], [15.1, -0.6, 55.1], [15.3, -1.2, 57.6], [15.5, -1.1, 60.1], [15.4, -0.3, 62.4], [15.1, 1.0, 64.3], [14.4, 2.5, 65.9], [13.1, 3.9, 67.1], [10.2, 6.8, 69.5]], [[8.5, 8.5, 73.7], [8.5, 8.5, 79.2], [8.8, 8.8, 86.4], [10.7, 10.7, 99.1], [13.2, 13.2, 114.3], [13.5, 13.5, 142.2]]]]
J('D07', 'MUCK-HOSE MOTOR SH-113', [fit('MUCK-HOSE', [0, 0, 30], label='3 in muck hose through the ring notches'), dict(t='hose', paths=paths_out(hoses), label='Motor hoses (routes approximate)'), dict(t='hose', paths=paths_out(water), label='Water manifold: 1 in hose in, 5 hoses out to the jets')], view='rear')
# Z: close the shell
J('Z02', 'SH-107', [edges('SH-107', label='Grind the inside step corners'), fit('SH-107@4,', [0, 0, -8], label='Smallest hole at the rear')] + [fit('SH-107@' + s, [0, 0, -20], label=t) for s, t in (('3,', 'Next 1/2 in ring'), ('2,', 'Next 1/2 in ring'), ('rear', 'First 1/4 in ring'), ('front', 'Second 1/4 in ring, line up the outsides, clamp'))])
def ring_stitches(seams, per=8, L=1.0 * IN):
    """1 in stitch arcs at the inside of the front-ring layer seams, staggered seam to seam."""
    out = []
    for n, (z, r) in enumerate(seams):
        for k in range(per):
            a0 = 2 * np.pi * (k + 0.5 * (n % 2)) / per
            a = a0 + np.linspace(0, L / r, 6)
            out.append(np.c_[r * np.cos(a), r * np.sin(a), np.full(6, z)])
    return out
# (z, radius) of the seam between the two 1/4 in rings, then the 3 step corners
_ZS = [(0.25 * IN, 9.505 * IN - 0.05)] + [(z * IN - 0.12, r * IN - 0.12) for z, r in ((0.5, 9.505), (1.0, 9.130), (1.5, 8.755))]
J('Z10', 'SH-107', [wpath([p[:2] for p in ring_stitches(_ZS)], tack=True, label='Tack each stitch spot'), wpath(ring_stitches(_ZS), label='1 in stitches at the 4 inside seams, staggered')])
J('Z04', 'SH-108', [simple('decide', 'SH-108', label='Find a shop to roll to R 10 in')])
J('Z05', 'SH-120', [holes('SCREW-RUN', [0, 0, 45], op='csk', dia=0.5 * IN, length=2.0, back=2.0, label='82 deg countersinks'), edges('SH-120', label='Deburr')], view='below')
J('Z07', 'MOTOR COUPLING MOUNT', [simple('inspect', 'MOTOR COUPLING MOUNT', label='Final drive-bay check')], view='rear')
J('Z08', 'SH-108 SH-121 SH-107', [fit('SH-107', [0, 0, -20]), fit('SH-121', None), fit('SH-108', [0, 30, 0]), holes('SCREW-SKIN', [0, 0, 47], op='drill', dia=0.201 * IN, length=4.0, back=2.5, label='Drill #7 at 46 stations'),
                                  holes('SCREW-SKIN', [0, 0, 47], op='tap', dia=0.25 * IN, length=4.0, back=2.5, label='Tap 1/4-20'), bolts('SCREW-SKIN', label='1/4-20 BHCS')], view='side')
J('Z09', 'SH-120 SCREW-RUN', [fit('SH-120', [0, -15, 0]), bolts('SCREW-RUN', label='Runner screws')], view='below')
# N: thrust ring
J('N01', 'PJ-111', [simple('decide', 'PJ-111', label='2.5 in plate: find a shop, get a quote')])
J('N02', 'PJ-113 PJ-114', [simple('decide', 'PJ-113 PJ-114', label='Saddle blocks and ears: no supplier')])
J('N03', 'PJ-112', [edges('PJ-112', label='Grind the inside edges, 12 segments (4 layers of 1/4 in)')])
J('N08', 'PJ-113 PJ-114', [simple('laminate', 'PJ-114', label='Ear layers in line on a pin, 1/8 V stitches'), simple('laminate', 'PJ-113', label='2 block slices side by side, 1/4 V seams')])
J('N04', RING, [scribe('PJ-111', 'PJ-112 PJ-113 PJ-114', label='Lay out spigot and saddles'), fit('PJ-112', [0, 0, -15]), fit('PJ-113 PJ-114', [0, 0, 15])], note='Drawn from the Dec 20 model: the saddles are now turned so the pins run left to right.')
J('N05', 'PJ-112 PJ-111', [weld('PJ-112', 'PJ-111', label='Layer seams 1/8 V, then 3/16 fillet to the plate, inside edge')])
J('N06', 'PJ-113 PJ-114 PJ-111', [weld('PJ-113 PJ-114', 'PJ-111', label='Blocks 3/8 fillet, ears 5/16 fillet')], note='Drawn from the Dec 20 model: the saddles are now turned so the pins run left to right.')
J('N07', RING + ' PJ-115 CYL', [simple('inspect', RING, ref=['N05', 'N06'], label='Gauge every weld'), fit(RING, [0, 40, 0], label='Hang the ring on the 4 cylinders')])
# L: launch frame (not in the 3D model)
J('L01', anims=[simple('setup', icon='can')], note=LF_NOTE)
J('L02', anims=[simple('setup', icon='sop')], note=LF_NOTE)
J('L03', anims=[simple('setup', icon='grinder')], note=LF_NOTE)
for id in ('L04', 'L05', 'L06', 'L07'):
    J(id, anims=[wpath([np.array([[-6, 0, 0], [6, 0, 0]]), np.array([[-6, 3, 0], [6, 3, 0]])], label='Launch frame welds')], props=['scrap'], view='scrap', note=LF_NOTE)
J('L08', anims=[simple('setup', icon='gauge')], note=LF_NOTE)
J('L09', 'CYL', [simple('fixture', 'CYL', label='Frame bolted up, cylinders pinned')], note=LF_NOTE)
# X: dry tests
J('X01', 'CYL', [simple('deliver', 'CYL', label='Thrust cylinders, plumbed')])
J('X02', ALLBOLTS, [bolts(ALLBOLTS, tool='torque', label='Torque and paint-mark every bolt')])
J('X03', HEAD + ' CUTTER CH-110', [simple('spin', SPIN, label='Spin test')], view='headfront')
J('X04', 'CYL PJ-101', [simple('thrust', 'CYL', label='Dead-head at the 1,700 psi relief')])
J('X05', HEAD + ' CUTTER', [simple('spin', SPIN, label='Torque reaction', stall=True)], view='headfront')
J('X06', 'SH-113 SH-109', [simple('flow', 'SH-113', label='Conditioning water out of the nozzles')], view='headfront')
J('X07', HEAD + ' CUTTER', [simple('spin', SPIN, label='E-stop: head stops', estop=True)], view='headfront')
J('X08', BOX + ' ' + TBOX + ' ' + FRAME, [simple('inspect', BOX + ' ' + TBOX + ' ' + FRAME, ref=['B13', 'B15', 'T08', 'M09', 'M13'], label='Re-inspect welds'), simple('dial', ROD, label='Re-check the end play')])
# P: jacking pipes
J('P07', 'PJ-101@Pin', [simple('deliver', 'PJ-101@Pin', label='Tap, drill and tap wrench')])
J('P01', 'PJ-101@Pin', [edges('PJ-101@Pin', label='Deburr, mark the pipe side, 56 blocks')])
J('P06', 'PJ-101@Pipe', [simple('deliver', 'PJ-101@Pipe', label='1/4 in MDF')])
J('P02', 'PJ-101@front', [holes('PJ-101@front', [0, 0, 300], op='annular', dia=1.3125 * IN, length=8.5, back=1.5, axis=[0, 0, 1], label='Ø1.3125 through, 28 blocks')])
J('P03', 'PJ-101@rear', [holes('PJ-101@rear', [0, 0, 300], op='tap', dia=1.25 * IN, length=8.0, back=1.5, axis=[0, 0, 1], label='Tap 1-1/4-7, 28 blocks')])
J('P04', 'PJ-101@Pipe#0', [simple('fixture', 'PJ-101@Pipe#0', label='Jig F8 holds the 4 blocks in line')])
J('P05', 'PJ-101@Pipe', [simple('fixture', 'PJ-101@Pipe', label='Glue 1/4 in MDF packers')], props=['packer'])
pipes = M.select('PJ-101@Pipe')
for n in range(1, 15):
    p = pipes[(n - 1) % len(pipes)]
    lo, hi = M.bbox(p)
    blocks = [i for i in M.select('PJ-101@Pin') if lo[2] - 2 <= M.centre(i)[2] <= hi[2] + 2]
    sel = ' '.join('PJ-101#%d' % M.by_key['PJ-101'].index(i) for i in blocks)
    J('P1%02d' % n, 'PJ-101#%d %s' % (M.by_key['PJ-101'].index(p), sel),
      [weld(sel, 'PJ-101#%d' % M.by_key['PJ-101'].index(p), label='Pipe %d: 4 pin blocks' % n)], note='Every pipe is drawn the same; the CAD has 2 of the 14.', view='pipe')

# inspect refs -> copy the referenced weld paths
for id, v in V.items():
    for a in v['anims']:
        if a.get('ref'):
            ps = []
            for r in a['ref']:
                for b in V.get(r, {}).get('anims', []):
                    if b['t'] in ('weld', 'tack'):
                        ps += b['paths']
            a['paths'] = [p[:30] for p in ps][:40]
            del a['ref']

missing = [j['id'] for j in JOBS if j['id'] not in V]
extra = [k for k in V if k not in {j['id'] for j in JOBS}]
assert not missing and not extra, (missing, extra)
print('jobs', len(JOBS), 'mapped', len(V), 'missing', missing, 'extra', extra)
empty = [k for k, v in V.items() if any(a['t'] in ('weld', 'tack', 'grind', 'scribe') and not a.get('paths') for a in v['anims'])]
print('anims with no geometry:', empty)
json.dump(dict(source='build_viz.py from the data/parts.json meshes: ' + M.d['source'], jobs=V), open(os.path.join(ROOT, 'data/viz.json'), 'w'), separators=(',', ':'))
print('viz.json', os.path.getsize(os.path.join(ROOT, 'data/viz.json')) // 1024, 'KB')
