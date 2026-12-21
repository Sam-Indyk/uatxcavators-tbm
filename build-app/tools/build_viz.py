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
# Dec 20 no-lathe redesign: parts that left the model map to their nearest replacement so the
# (held) jobs that name them still show something. Replace those jobs when the new ones arrive.
ALIAS = {'SH-115': ['BOX-SLEEVE', 'SEAT-BOX'], 'CH-107': ['SP-BR'], 'CH-111': ['SP-BR'], 'KOYO-CONE': ['KOYO-23228'],
         'KOYO-CUP': ['SEAT-FRONT', 'SEAT-REAR'], 'CH-108': ['RETAINER-F'], 'CH-109': ['SEAL-CAP', 'SEAL-LIP'],
         'SEAL-5': ['SEAL-140'], 'ORING': ['SEAL-140'], 'SEAL-25': ['SEAL-140'], 'CH-112': ['CH-113']}
for _old, _new in ALIAS.items():
    if _old not in M.by_key:
        M.by_key[_old] = sorted(i for k in _new for i in M.by_key.get(k, []))
# stand-ins for parts not in the CAD get the indices the web viewer gives them (after the CAD bodies)
_n = len(M.bodies)
for k in ['COUPLING', 'MOUNT', 'MOTOR']:
    M.by_key[k] = [_n]; _n += 1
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

def mirror_y(a):
    """Add the mirror image (y -> -y) of every hole: the cutter blocks are drilled both ways, only half are used."""
    a['holes'] = a['holes'] + [[h[0], -h[1], h[2], h[3], -h[4], h[5], h[6]] for h in a['holes']]
    return a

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
LASER1 = 'SH-103 SH-112 SH-104 SH-117 SH-105 SH-116 SH-114 SH-106 SH-120 SH-108 CH-103 CH-110@layer CH-112'
HSS = 'SH-101 SH-119 SH-111'
STUBS = 'SH-109 SH-113 SH-122 SH-124'
BOX = 'SH-103 SH-112 SH-115 SH-119 SH-116 ' + STUBS + ' BRE-COUP'
TBOX = 'SH-104 SH-117 SH-111 SH-114 SH-106'
SOCK = 'SH-118'
FRAME = 'SH-101 SH-105'
HEAD = 'CH-101 CH-113 CH-103 CH-112'
CART = 'CH-106 CH-107 CH-111 KOYO-CONE'
ALLBOLTS = 'BOLT-HEAD BOLT-CAR BOLT-COV BOLT-CUT BOLT-WEDGE'

def cone_front(): return 'KOYO-CONE~z<19'
def cone_rear(): return 'KOYO-CONE~z>19'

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
# grate bars at the front of the outtake stub SH-109
sc = M.centre(M.select('SH-109')[0]); z0 = M.bbox(M.select('SH-109')[0])[0][2]
grate = []
for dx in (-1.4, 1.4):
    hy = math.sqrt(max(0.1, 3.9 ** 2 - dx ** 2))
    for sy in (-1, 1):
        grate.append(np.array([[sc[0] + dx - 0.3, sc[1] + sy * hy, z0 + 0.3], [sc[0] + dx + 0.3, sc[1] + sy * hy, z0 + 0.3]]))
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
# CH-111 end-plate screws: 6 on a circle at the spindle rear
e = M.centre(M.select('CH-111')[0])
endplate = [(np.array([4.4 * math.cos(a), 4.4 * math.sin(a), e[2] + 2.5]), np.array([0, 0, -1.]), 3.0) for a in np.radians(np.arange(0, 360, 60))]
# motor-mount bracket welds (approximate: 4 tubes at the mount plate station)
brk = []
for i in M.select('SH-101:l2,4,6,8'):
    c = M.centre(i); r = math.hypot(c[0], c[1]); u = -np.array([c[0], c[1], 0]) / r
    p0 = np.array([c[0], c[1], 57.0]) + u * 2.6
    brk.append(np.array([p0 + [0, 0, -2], p0 + [0, 0, 2]]))
# hose routes from the motor back to the thrust box
hoses = [np.array([[x, y, 68], [x * 1.4, y * 1.4, 75], [x * 1.6, y * 1.6, 92], [x * 1.6, y * 1.6, 110]]) for x, y in ((5, 5), (-5, 5), (0, -7))]

# ================= jobs =================
# S: setup (no CAD parts)
for id, icon in [('S01', 'welder'), ('S02', 'gas'), ('S03', 'plug'), ('S04', 'safety'), ('S05', 'grinder'), ('S06', 'gauge'), ('S07', 'can'),
                 ('S08', 'wrench'), ('S09', 'taps'), ('S10', 'plasma'), ('S11', 'hoist'), ('S20', 'fire'), ('S21', 'fan'), ('S22', 'sop'), ('S23', 'welder')]:
    J(id, anims=[simple('setup', icon=icon)])
J('S25', anims=[wpath([np.array([[-6, 0, 0], [6, 0, 0]]), np.array([[-6, 3, 0], [6, 3, 0]])], label='Test beads on scrap')], props=['scrap'], view='scrap',
  note='Scrap coupons, not machine parts.')
# F: fixtures
J('F01', anims=[simple('measure', label='Straightedge and feelers across the table')], props=['table'], view='table')
J('F02', 'SH-103 SH-112', [simple('clamp', 'SH-103 SH-112', label='Clamp set for the box plates')], props=['table'])
J('F03', 'SH-115 SH-118@Socket', [simple('fixture', 'SH-115 SH-118@Socket', label='Plywood/steel discs that centre these rings')])
J('F04', FRAME + ' SH-104', [simple('fixture', FRAME, label='Stand and spacers that hold the ring plates')], props=['table'])
J('F05', HEAD, [simple('fixture', HEAD, label='Squaring fixture for the cutterhead')])
J('F06', 'CH-103', [simple('clamp', 'CH-103', label='Clamp that holds each 4-slice stack')])
J('F07', 'SH-108', [simple('fixture', 'SH-108', label='R 10.0 in template for checking the skin roll')])
# R: receiving and prep
J('R01', LASER1, [simple('deliver', LASER1, label='SendCutSend pallet, 370 lb')])
J('R02', LASER1, [simple('count', LASER1, label='Count against the DXF list'), simple('measure', 'SH-103 SH-112 SH-104 SH-117', label='Caliper thickness, straightedge flatness')])
J('R03', LASER1, [simple('mark', LASER1, label='Paint-marker part number, FRONT and 12 o\'clock')])
J('R04', HSS, [simple('deliver', HSS, label='24 HSS 2x2x1/4 pieces + bar')])
J('R05', 'SH-115 ' + STUBS + ' CH-109@Cup', [simple('deliver', 'SH-115 ' + STUBS + ' CH-109@Cup', label='Pipe pieces'), simple('mark', 'SH-115 ' + STUBS + ' CH-109@Cup', label='Tag with BOM number')])
J('R06', 'SH-115', [simple('measure', 'SH-115', label='ID at 12/3/6/9 at both ends, wall at 4 places')])
J('R07', 'CH-106 CH-107 CH-108 CH-109 CH-111', [simple('decide', 'CH-106 CH-107 CH-108 CH-109 CH-111', label='Job shop PO')])
J('R08', HSS, [simple('mark', HSS, label='Number tubes 1-8, B1-B8, S1-S8'), simple('square', HSS, label='Square check each end'), edges(HSS, label='Knock off saw burrs')])
J('R09', HSS, [simple('measure', HSS, label='Caliper 4 corners, write it on the piece')])
J('R10', 'SH-115', [simple('transport', 'SH-115', label='To the job shop for facing')])
J('R11', 'SH-115', [simple('deliver', 'SH-115', label='Back from the job shop, faced')])
J('R12', HSS, [grind(HSS, 'SH-103 SH-112 SH-104 SH-117', label='Flap disc 1 in back from both ends, 4 faces')])
J('R13', LASER1, [edges(LASER1, label='File/flap disc the dross off every edge and hole')])
J('R14', LASER1, [simple('wipe', LASER1, label='Acetone on both faces')])
J('R15', 'SH-103', [holes('BOLT-CAR', 'SH-112', op='tap', dia=0.375 * IN, length=1.6, back=-0.6, axis=[0, 0, 1], label='Tap 3/8-16, 12 holes')], view='front')
J('R16', 'SH-112', [holes('BOLT-COV', 'SH-103', op='tap', dia=0.25 * IN, length=1.6, back=-0.4, axis=[0, 0, 1], label='Tap 1/4-20, 8 holes')], view='rear')
J('R17', 'SH-103 SH-112', [holes('BOLT-CAR', 'SH-112', op='plug', dia=0.375 * IN, length=1.2, axis=[0, 0, 1]), holes('BOLT-COV', 'SH-103', op='plug', dia=0.25 * IN, length=1.2, axis=[0, 0, 1])])
J('R18', STUBS, [saw(STUBS, label='Saw stubs to length'), grind(STUBS, 'SH-103 SH-112', label='Grind weld zones bright')])
J('R19', 'SH-109', [simple('fixture', 'SH-109', label='Cut 2 grate bars to fit the 3.068 in bore')], props=['grate'])
J('R20', 'SH-103 SH-112 SH-116', [grind('SH-103 SH-112', 'SH-119 SH-116 SH-115 ' + STUBS, label='Strut footprints, rib lines, hub band, stub holes'), grind('SH-116', 'SH-103 SH-112 SH-115', label='Rib edges')])
J('R21', 'SH-115', [grind('SH-115', 'SH-103 SH-112 SH-116', label='OD bright 1 in from each end')])
J('R22', 'SH-103 SH-112', [scribe('SH-103 SH-112', 'SH-119 SH-116 SH-115', label='Scribe strut and rib positions')])
J('R23', TBOX + ' ' + SOCK, [grind('SH-104 SH-117', 'SH-111 SH-114 SH-106 SH-118@Socket', label='Strut footprints, band and gusset lines, socket circle'), grind('SH-114 SH-106', 'SH-104 SH-117', label='Welded edges')])
J('R24', 'SH-104 SH-117', [scribe('SH-104 SH-117', 'SH-111 SH-114 SH-106', label='Lay out struts, bands, gussets')])
# U: sub-welds
J('U01', 'SH-122', [hole_list([(np.array([0, 15.6, 38.91]), np.array([0, 1., 0]), 3.0)], dia=0.5 * IN, label='Ø0.50 flush-port hole')], view='below')
J('U02', 'SH-122 BRE-COUP', [fit('BRE-COUP', [0, -6, 0]), weld('BRE-COUP', 'SH-122', label='1/8 in seal weld all round')])
J('U03', 'SH-109', [simple('clamp', 'SH-109', label='Grate bars flush with the front, 0.856 in gaps')], props=['grate'])
J('U04', 'SH-109', [wpath(grate, label='Bar ends to the stub bore, both faces')], props=['grate'], view='front')
J('U05', 'SH-109', [hole_list([(port_c - port_d * 3, port_d, 4.0)], dia=0.62 * IN, label='Ø0.62 port at 45 deg (position approximate)')], props=['lateral'])
J('U06', 'SH-109', [wpath([circle(port_c, port_d, 1.15, 30)], label='Seal-weld the lateral all round')], props=['lateral'])
J('U07', 'SH-109 SH-122 BRE-COUP', [simple('inspect', 'SH-109 SH-122 BRE-COUP', ref=['U02', 'U06'], label='Wire-brush, fillet gauge, pinholes')], props=['lateral'])
# B: bulkhead box
J('B01', 'SH-112 SH-115 SH-119', [fit('SH-112', [0, 0, 25]), fit('SH-115', [0, 0, -25]), fit('SH-119', [0, 0, -25])], props=['table'], view='box')
J('B02', 'SH-103', [fit('SH-103', [0, 0, -30])], view='box')
J('B03', 'SH-119 SH-115', [feeler('SH-119 SH-115', 'SH-103', shim=True, label='Feeler, then stack 2x2 shims to bear')], view='box')
J('B04', 'SH-116 SH-115 SH-119', [reach('SH-116 SH-115 SH-119', 'SH-103 SH-112', label='Dry run: can the gun reach each joint?')], view='box')
J('B05', 'SH-119 SH-115', [weld('SH-119 SH-115', 'SH-103 SH-112', tack=True, label='Tacks, opposite pairs')], view='box')
J('B06', 'SH-119 SH-115', [feeler('SH-119 SH-115', 'SH-103', label='0.002 in must not enter')], view='box')
J('B07', 'SH-116', [fit('SH-116', None)], view='box')
J('B08', 'SH-116', [weld('SH-116', 'SH-115 SH-103 SH-112', tack=True, label='Tack the 16 ribs')], view='box')
for id, ln in [('B09', '1,5'), ('B10', '3,7'), ('B11', '2,6'), ('B12', '4,8')]:
    J(id, 'SH-116:l%s SH-115' % ln, [weld('SH-116:l%s' % ln, 'SH-115', label='Ribs on lines %s to the hub ring, 1/4 in' % ln.replace(',', ' and '))], view='box')
J('B13', 'SH-116 SH-115 SH-119 SH-112', [weld('SH-116', 'SH-112', label='1) Ribs to SH-112, 1/4 in both sides'), weld('SH-115', 'SH-112', label='2) Hub ring to SH-112, OD only, 200 F preheat'),
                                          weld('SH-119', 'SH-112', label='3) Struts to SH-112, 3/16 all round')], view='rear')
J('B14', BOX, [simple('flip', BOX, label='Flip the box front-plate down (2 people)')])
J('B15', 'SH-116 SH-115 SH-119 SH-103', [weld('SH-116', 'SH-103', label='Ribs to SH-103'), weld('SH-115', 'SH-103', label='Hub ring to SH-103'), weld('SH-119', 'SH-103', label='Struts to SH-103')], view='front')
J('B16', STUBS, [fit(STUBS, [0, 0, 40])], view='box')
J('B17', STUBS + ' SH-103 SH-112', [weld(STUBS, 'SH-103', label='Stubs at the front plate'), weld(STUBS, 'SH-112', label='Stubs at the rear plate')], view='box')
J('B18', BOX, [simple('inspect', BOX, ref=['B09', 'B10', 'B11', 'B12', 'B13', 'B15', 'B17'], label='Wire-brush and gauge every weld')])
J('B19', BOX, [simple('measure', BOX, label='Plate gap at 8 places, flatness, photos')])
J('B20', BOX, [simple('transport', BOX, label='To the job shop for the 250 mm bore')])
# G: wedge
J('G01', 'CH-110@Blade', [simple('deliver', 'CH-110@Blade', label='1/2 in AR400 plate')])
J('G02', 'CH-110@Blade', [plasma(blade_outline, label='Plasma the blade profile'), edges('CH-110@Blade', label='Hard wheel: 4 edge chamfers', t='grind')])
J('G03', 'CH-110@Base', [edges('CH-110@Base', label='Deburr, grind weld zones'), simple('clamp', 'CH-110@Base', label='Stack and pin in line')])
J('G04', 'CH-110', [simple('heat', 'CH-110', label='Preheat 200-300 F (check the sheet)', temp='250 F'), weld('CH-110@Blade', 'CH-110@Base', label='Both sides, full 7.5 in, end returns')])
J('G05', 'CH-110@Blade', [wpath([front_edge], label='Thin hardfacing passes on the chamfered edges')])
J('G06', 'CH-110', [simple('inspect', 'CH-110', ref=['G04', 'G05'], label='No cracks; FHCS sits flush')])
# T: thrust box
J('T01', 'SH-118@Pin', [saw('SH-118@Pin', label='Saw 2 blocks 2.50 in'), holes('BOLT-PIN#0,6', 'SH-117', op='annular', dia=1.3125 * IN, length=8.5, back=-3, axis=[0, 0, 1], label='Ø1-5/16 clearance, mag drill + annular cutter')], view='rear')
J('T02', 'SH-117', [fit('SH-117', None), holes('BOLT-PIN#0,6', 'SH-104', op='plug', dia=1.25 * IN, length=2.5, axis=[0, 0, -1], back=-1.5)], props=['nuts'], view='thrustin')
J('T03', 'SH-117', [wpath(nut_paths, label='Nuts to the inside face, around the flats')], props=['nuts'], view='thrustin')
J('T04', 'SH-117 SH-111 SH-104', [fit('SH-117', [0, 0, 25]), fit('SH-111', [0, 0, -20]), fit('SH-104', [0, 0, -25])], props=['table'], view='tbox')
J('T05', 'SH-111', [feeler('SH-111', 'SH-104', shim=True, label='Shim to 0.002 in')], view='tbox')
J('T06', 'SH-111', [weld('SH-111', 'SH-104 SH-117', tack=True, label='2 tacks per end, opposite pairs')], view='tbox')
J('T07', 'SH-111', [feeler('SH-111', 'SH-104', label='Re-feeler after tacking')], view='tbox')
J('T08', 'SH-111 SH-104 SH-117', [weld('SH-111', 'SH-104', label='Struts to SH-104, all round'), weld('SH-111', 'SH-117', label='Struts to SH-117')], view='tbox')
J('T09', 'SH-114 SH-106', [fit('SH-114', None), fit('SH-106', None)], view='tbox')
J('T10', 'SH-114 SH-106', [weld('SH-114', 'SH-104 SH-117', label='Bands to both plates'), weld('SH-106', 'SH-104 SH-117 SH-114', label='Gussets to plates and band')], view='tbox')
J('T11', 'SH-118@Socket PJ-101@Pipe SH-107', [simple('deliver', 'SH-118@Socket PJ-101@Pipe SH-107', label='Cierra: 14 pipes, socket ring')])
J('T12', 'SH-118@Socket', [simple('square', 'SH-118@Socket', label='Ends square within 1/32 in'), grind('SH-118@Socket', 'SH-117 SH-118@Pin', label='Grind OD and pin-block spots')])
J('T13', TBOX + ' ' + SOCK, [simple('flip', TBOX, label='Flip: SH-117 rear face up'), fit('SH-118', [0, 0, 25]), holes('BOLT-PIN#0,6', 'SH-104', op='plug', dia=1.25 * IN, length=6, axis=[0, 0, -1], back=-6)], view='rear')
J('T14', SOCK + ' SH-117', [weld('SH-118@Socket', 'SH-117', label='Ring OD to SH-117 all round'), weld('SH-118@Pin', 'SH-118@Socket SH-117', label='Pin blocks to the bore and plate')], view='rear')
J('T15', TBOX + ' ' + SOCK, [simple('inspect', TBOX + ' ' + SOCK, ref=['T03', 'T08', 'T10', 'T14'], label='Gauge every weld; bolts run in by hand')])
# K: seal carrier and rear cover
J('K01', 'CH-108 CH-109@End CH-109@Flange', [simple('deliver', 'CH-108 CH-109@End CH-109@Flange', label='Batch 2 weldment plates')])
J('K02', 'CH-109@Cup', [saw('CH-109@Cup', label='Saw 2.0 in off the 8 in pipe')])
J('K03', 'CH-108', [edges('CH-108', label='Deburr, degrease, grind'), fit('CH-108', [0, 0, -8])])
J('K04', 'CH-108', [simple('inspect', 'CH-108', label='On hold: rebuilt in the no-lathe redesign')], view='bench')
J('K05', 'CH-109', [fit('CH-109', [0, 0, 8])])
J('K06', 'CH-109', [weld('CH-109', 'CH-109', label='Both rings continuous')], view='bench')
J('K07', 'CH-108 CH-109', [simple('inspect', 'CH-108 CH-109', ref=['K04', 'K06'], label='Dye-penetrant / bright light'), simple('transport', 'CH-108 CH-109', label='To the job shop')])
# C: cutterhead
J('C01', 'CH-101 CH-113', [simple('deliver', 'CH-101 CH-113', label='Batch 2: bar laminations, paddles, gussets, hub rings')], note='Daniel\'s paddles and gussets are not in the CAD yet.')
J('C02', 'CH-101', [simple('decide', 'CH-101', label='Weld sizes from Daniel / Sam')])
J('C03', 'CH-101 CH-113', [simple('mark', 'CH-101 CH-113', label='Mark and prep batch 2'), edges('CH-101 CH-113', label='Deburr')])
J('C04', 'CH-101', [simple('laminate', 'CH-101', label='Lam A, A, B; pin the 12 holes; clamp every 4 in')])
J('C05', 'CH-101', [wpath(seams, label='Both lamination seams, full perimeter, alternating sides')], view='head')
J('C06', 'CH-113', [simple('laminate', 'CH-113', label='8 rings on the Ø5.000 mandrel'), fit('CH-113', [0, 0, 12])], view='head')
J('C07', 'CH-113 CH-101', [wpath(hub_seams, label='Ring-to-ring seams on the OD'), weld('CH-113', 'CH-101', label='Stack to bar')], view='head')
J('C08', 'CH-101 CH-113', [simple('fixture', 'CH-101 CH-113', label='4 paddle plates + 4 gussets on F5')], note='Daniel\'s paddles and gussets are not in the CAD yet, so they are not drawn.')
J('C09', 'CH-101 CH-113', [weld('CH-113', 'CH-101', label='Paddles + gussets to bar, gap fill to Z 3.5, tip returns')], note='The paddle welds are shown where the hub meets the bar; the paddles themselves are not in the CAD yet.', view='head')
J('C10', 'CH-103', [simple('laminate', 'CH-103', label='16 slices into 4 stacks in F6'), fit('CH-103', [0, 0, -10])], view='head')
J('C11', 'CH-103 CH-101', [weld('CH-103', 'CH-101', label='Outer faces full 4 in; gap faces 1.5 in centred only')], view='headfront')
J('C12', 'CH-112', [fit('CH-112', [0, 0, 10])], view='headrear')
J('C13', 'CH-112', [weld('CH-112', 'CH-101 CH-113', label='Pilot ring to the bar rear face')], view='headrear')
J('C14', HEAD, [simple('inspect', HEAD, ref=['C05', 'C07', 'C11', 'C13'], label='Inspect'), simple('measure', 'CH-101', label='Straightedge across the rear face')])
J('C15', 'CH-101 CH-103', [mirror_y(holes('BOLT-CUT@Washer', 'CH-101', op='drill', dia=27 / 64 * IN, length=5.0, back=1.0, label='Drill 27/64 at 27 deg through the slice gaps (16 holes, 2 setups of 8)')),
                           mirror_y(holes('BOLT-CUT@Washer', 'CH-101', op='tap', dia=0.5 * IN, length=5.0, back=1.0, label='Tap 1/2-13 (press as guide, finish by hand)'))], view='headfront')
J('C16', 'CH-101 CH-110', [holes('BOLT-WEDGE', 'CH-101', op='drill', dia=27 / 64 * IN, length=6.5, back=1.0, axis=[0, 0, 1], label='Spot through the wedge, drill 27/64 through'),
                           holes('BOLT-WEDGE', 'CH-101', op='tap', dia=0.5 * IN, length=6.5, back=1.0, axis=[0, 0, 1], label='Tap 1/2-13 through')], view='headfront')
J('C17', 'CUTTER', [simple('spray', 'CUTTER', label='Anti-stick coating')])
# J: job shop return
J('J01', BOX + ' CH-106 CH-107 CH-111', [simple('deliver', BOX + ' CH-106 CH-107 CH-111', label='Back from the job shop')])
J('J02', 'CH-108 CH-109', [simple('deliver', 'CH-108 CH-109', label='Back from the job shop')])
J('J03', 'SH-115', [simple('bore', 'SH-115', label='250 mm bore: 3 depths x 2 angles')], view='front')
J('J04', 'SH-115', [simple('oil', 'SH-115', label='Thin oil film, cover with plastic')])
J('J05', 'CH-106 CH-107 CH-111', [simple('measure', 'CH-106 CH-107 CH-111', label='Seats, collar, taps, keyseat')], view='bench')
J('J06', 'CH-108 CH-109', [simple('measure', 'CH-108 CH-109', label='Seal bores, spigot, hole patterns')], view='bench')
# M: frame
J('M01', 'SH-105#0', [plasma(notch1, label='Plasma Ø3.75 notch at 6 o\'clock'), edges('SH-105#0', label='Grind the cut edge smooth', t='grind')], view='front')
J('M02', 'SH-105#1', [simple('decide', 'SH-105#1', label='Ring 2 notch size (gearbox decision)')])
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
J('M15', 'SH-115', [simple('bore', 'SH-115', label='Re-check the 250 mm bore')], view='front')
# A: cartridge and head
J('A01', CART + ' SH-115', [simple('wipe', 'CH-106 CH-107 CH-111 SH-115', label='Solvent + lint-free rags (not the bearings)')], view='bench')
J('A02', 'SH-115 KOYO-CUP', [simple('bore', 'SH-115', label='Bearing bay depth'), simple('shimstack', 'KOYO-CUP~z>19', label='Rear-cup shim (~2.1 mm in CAD)')], view='front')
J('A03', 'CH-106 ' + cone_front(), [simple('heat', cone_front(), temp='90 C', label='Heat dry to 90 C (never over 120 C)'), fit(cone_front(), [0, 0, 40])], view='bench')
J('A04', 'CH-107 ' + cone_rear(), [fit('CH-107', [0, 0, 40]), simple('heat', cone_rear(), temp='90 C', label='Rear cone to 90 C'), fit(cone_rear(), [0, 0, 40])], view='bench')
J('A05', 'CH-111', [fit('CH-111', [0, 0, 10]), hole_list(endplate, op='bolt', dia=0.5 * IN, label='6 x 1/2-13 SHCS')], view='bench')
J('A06', 'KOYO-CONE', [simple('grease', 'KOYO-CONE', label='Grease-pack both cones')], view='bench')
J('A07', 'CH-101 CH-112 CH-106', [holes('BOLT-HEAD', 'CH-106', op='drill', dia=0.413 * IN, length=5.2, back=1.5, axis=[0, 0, 1], label='Ø10.5 mm through the bar + pilot ring, 12 holes'),
                                  bolts('BOLT-HEAD', label='Trial-bolt, then take the head off again')], view='headfront')
J('A08', 'KOYO-CUP~z>19', [fit('KOYO-CUP~z>19', [0, 0, -45])], view='front', note='The rear cup goes in from the FRONT (rear bore 220 < cup 250).')
J('A09', CART, [fit(CART, [0, 0, -60])], view='front')
J('A10', 'KOYO-CUP~z<19', [fit('KOYO-CUP~z<19', [0, 0, -40])], view='front')
J('A11', 'CH-108 SEAL-5 ORING BOLT-CAR', [simple('grease', 'SEAL-5', label='Seals greased'), fit('CH-108 SEAL-5 ORING', [0, 0, -20]), bolts('BOLT-CAR', label='12 x 3/8-16')], view='front')
J('A12', 'CH-106', [simple('dial', 'CH-106', label='End play with a dial indicator')], view='front')
J('A13', 'CH-109 SEAL-25 BOLT-COV', [fit('CH-109 SEAL-25', [0, 0, 20]), bolts('BOLT-COV', label='8 x 1/4-20'), simple('grease', 'CH-109', label='Grease fill')], view='rear')
J('A14', 'BRE-DUCK', [fit('BRE-DUCK', [0, 0, 15])], view='rear')
J('A15', HEAD + ' BOLT-HEAD', [fit(HEAD, [0, 0, -40]), bolts('BOLT-HEAD', label='12 x M10 x 60, blue threadlocker, star pattern')], view='headfront')
J('A16', 'CH-110 BOLT-WEDGE', [fit('CH-110', [0, 0, -15]), bolts('BOLT-WEDGE', label='4 x 1/2-13 FHCS')], view='headfront')
J('A17', 'CUTTER BOLT-CUT', [fit('CUTTER', [0, 0, -12]), bolts('BOLT-CUT', label='8 cutter bolts, anti-seize')], view='headfront')
# D: drive bay
J('D01', 'MOTOR COUPLING', [simple('decide', 'MOTOR COUPLING', label='Gearbox? Coupler?')])
J('D02', 'MOUNT', [simple('decide', 'MOUNT', label='Design the mount plate + brackets')])
J('D03', 'MOUNT', [simple('fixture', 'MOUNT', label='Cut and prep 4 angle brackets (not in CAD)')])
J('D04', 'SH-101:l2,4,6,8', [wpath(brk, label='Brackets to the tubes (positions approximate)')], view='frame')
J('D05', 'COUPLING MOUNT MOTOR', [fit('COUPLING', [0, 0, 20]), fit('MOUNT', [0, 0, 25]), fit('MOTOR', [0, 0, 35])], view='rear')
J('D06', 'MOTOR', [simple('deliver', 'MOTOR', label='Hoses, fittings, HPU power')])
J('D07', 'MOTOR SH-122 SH-113', [dict(t='hose', paths=paths_out(hoses), label='Motor hoses, water, breather, pressure lines')], view='rear')
# Z: close the shell
J('Z01', 'SH-107', [simple('decide', 'SH-107', label='Cancelled: no pipe cut')])
J('Z02', 'SH-107', [edges('SH-107', label='Grind the inside step corners'), simple('fit', 'SH-107', label='Stack 4 layers, line up ODs, clamp', frm=[0, 0, -20])])
def ring_stitches(seams, per=8, L=1.0 * IN):
    """1 in stitch arcs at the inside of the front-ring layer seams, staggered seam to seam."""
    out = []
    for n, (z, r) in enumerate(seams):
        for k in range(per):
            a0 = 2 * np.pi * (k + 0.5 * (n % 2)) / per
            a = a0 + np.linspace(0, L / r, 6)
            out.append(np.c_[r * np.cos(a), r * np.sin(a), np.full(6, z)])
    return out
_ZS = [(z, float(np.interp(z, [0, 4.19, 5.08], [25.09, 23.72, 21.28])) + 0.05) for z in (1.27, 2.54, 3.81)]
J('Z10', 'SH-107', [wpath([p[:2] for p in ring_stitches(_ZS)], tack=True, label='Tack each stitch spot'), wpath(ring_stitches(_ZS), label='1 in stitches at the 3 inside seams, staggered')])
J('Z03', 'SH-108', [saw('SH-108', z=5.08, label='Trim 2 in off the front edge')])
J('Z04', 'SH-108', [simple('deliver', 'SH-108', label='Rolled to R 10 in')])
J('Z05', 'SH-120', [holes('SCREW-RUN', [0, 0, 45], op='csk', dia=0.5 * IN, length=2.0, back=2.0, label='82 deg countersinks'), edges('SH-120', label='Deburr')], view='below')
J('Z06', 'SH-107', [simple('decide', 'SH-107', label='Cancelled: held by skin screws')])
J('Z07', 'MOTOR COUPLING MOUNT', [simple('inspect', 'MOTOR COUPLING MOUNT', label='Final drive-bay check')], view='rear')
J('Z08', 'SH-108 SH-121 SH-107', [fit('SH-107', [0, 0, -20]), fit('SH-121', None), fit('SH-108', [0, 30, 0]), holes('SCREW-SKIN', [0, 0, 47], op='drill', dia=0.201 * IN, length=4.0, back=2.5, label='Drill #7 at 46 stations'),
                                  holes('SCREW-SKIN', [0, 0, 47], op='tap', dia=0.25 * IN, length=4.0, back=2.5, label='Tap 1/4-20'), bolts('SCREW-SKIN', label='1/4-20 BHCS')], view='side')
J('Z09', 'SH-120 SCREW-RUN', [fit('SH-120', [0, -15, 0]), bolts('SCREW-RUN', label='Runner screws')], view='below')
# X: dry tests
J('X01', 'CYL', [simple('deliver', 'CYL', label='Thrust cylinders, plumbed')])
J('X02', ALLBOLTS, [bolts(ALLBOLTS, tool='torque', label='Torque and paint-mark every bolt')])
J('X03', HEAD + ' CUTTER CH-110', [simple('spin', HEAD + ' CUTTER CH-110 BOLT-CUT BOLT-WEDGE BOLT-HEAD', label='Spin test')], view='headfront')
J('X04', 'CYL PJ-101', [simple('thrust', 'CYL', label='Dead-head at the 1,700 psi relief')])
J('X05', HEAD + ' CUTTER', [simple('spin', HEAD + ' CUTTER CH-110 BOLT-CUT BOLT-WEDGE BOLT-HEAD', label='Torque reaction', stall=True)], view='headfront')
J('X06', 'SH-113 SH-109', [simple('flow', 'SH-113', label='Conditioning water out of the nozzles')], view='headfront')
J('X07', HEAD + ' CUTTER', [simple('spin', HEAD + ' CUTTER CH-110 BOLT-CUT BOLT-WEDGE BOLT-HEAD', label='E-stop: head stops', estop=True)], view='headfront')
J('X08', BOX + ' ' + TBOX + ' ' + FRAME, [simple('inspect', BOX + ' ' + TBOX + ' ' + FRAME, ref=['B13', 'B15', 'T08', 'M09', 'M13'], label='Re-inspect welds'), simple('bore', 'SH-115', label='Re-gauge the bore')])
# P: jacking pipes
J('P01', 'PJ-101@Pin', [saw('PJ-101@Pin', label='Saw 56 blocks')])
J('P02', 'PJ-101@front', [holes('PJ-101@front', [0, 0, 300], op='annular', dia=1.3125 * IN, length=8.5, back=1.5, axis=[0, 0, 1], label='Ø1.3125 through, 28 blocks')])
J('P03', 'PJ-101@rear', [holes('PJ-101@rear', [0, 0, 300], op='tap', dia=1.25 * IN, length=8.0, back=1.5, axis=[0, 0, 1], label='Thread the 28 rear blocks')])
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
print('jobs', len(JOBS), 'mapped', len(V), 'missing', missing, 'extra', extra)
empty = [k for k, v in V.items() if any(a['t'] in ('weld', 'tack', 'grind', 'scribe') and not a.get('paths') for a in v['anims'])]
print('anims with no geometry:', empty)
json.dump(dict(source='build_viz.py from Fusion SV-000 v45 + SH-000 v36 meshes', jobs=V), open(os.path.join(ROOT, 'data/viz.json'), 'w'), separators=(',', ':'))
print('viz.json', os.path.getsize(os.path.join(ROOT, 'data/viz.json')) // 1024, 'KB')
