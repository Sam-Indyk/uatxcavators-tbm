"""Import a read-only mesh export of the Fusion master assembly into the build app.

Input: a folder with all.bin + all.json written by the Fusion export script
(tools/fusion_export_meshes.py, run through the Fusion MCP or the Scripts dialog).
all.bin holds, per body: uint32 nVert, uint32 nIdx, float32 xyz (cm, Fusion world), uint32 indices.
all.json holds, per body: path (component names), n (body name), col, ap (appearance), mat, kg, off, len.

Output: data/mesh.bin (int16 positions in 1/100 cm, then uint16 per-body indices) and the
`bodies` list of data/parts.json. Part cards and pins in parts.json are kept; new parts
get cards from tools/cards.py.

    python3 tools/import_fusion.py /path/to/export "Fusion SV-000 Rev I v22, Dec 22 2026"
"""
import json, sys, re
from pathlib import Path
import numpy as np
from cards import update_cards

HERE = Path(__file__).resolve().parent.parent
src, label = Path(sys.argv[1]), sys.argv[2]

# (leaf component or ancestor, body-name regex) -> part key; first match wins
RULES = [
    ('Frame Tube', None, 'SH-101'), ('Plate - Bulkhead Front', None, 'SH-103'), ('Plate - Bulkhead Rear', None, 'SH-112'),
    ('Outtake Stub', None, 'SH-109'), ('Nozzle Stub', None, 'SH-113'), ('Breather Stub', None, 'SH-122'),
    ('Box Rib', None, 'SH-116'), ('Box Strut - Bulkhead', None, 'SH-119'), ('Plate - Thrust Ring', None, 'SH-104'),
    ('Box Gusset', None, 'SH-106'), ('Box Strut', None, 'SH-111'), ('Box Band Segment', None, 'SH-114'),
    ('Plate - Thrust Box Rear', None, 'SH-117'), ('Socket Ring', None, 'SH-118'), ('Plate - Intermediate Ring', None, 'SH-105'),
    ('Belly Runner', None, 'SH-120'), ('Runner Screw - FHCS 1/4-20 x 1', None, 'SCREW-RUN'), ('Pressure Port Stub', None, 'SH-124'),
    ('Breather Check Valve - 2 in slip-in duckbill', None, 'BRE-DUCK'),
    ('Front Ring', None, 'SH-107'), ('Skin Panel', None, 'SH-108'), ('Skin Screw - BHCS 1/4-20 x 1/2', None, 'SCREW-SKIN'), ('Skin Spacer', None, 'SH-121'),
    ('Jacking Pipe', None, 'PJ-101'), ('Thrust Plate', None, 'PJ-111'), ('Spigot Ring', None, 'PJ-112'), ('Saddle Ear', None, 'PJ-114'),
    ('Saddle Pin', None, 'PJ-115'), ('Saddle Block', None, 'PJ-113'), ('Pin Bolt - HHCS 1-1/4-7 x 5 Gr 5', None, 'BOLT-PIN'), ('Pin Washer - F436 1-1/4', None, 'BOLT-PIN'),
    ('Cutterhead Bar', r'^CH-102', 'CH-102'), ('Cutterhead Bar', r'^CH-114', 'CH-114'), ('Cutterhead Bar', None, 'CH-101'), ('Mount Block', None, 'CH-103'),
    ('Cutter Mount Plate (CH-115)', None, 'CH-115'), ('Cutter Gap Blocks (CH-116)', None, 'CH-116'), ('Wedge Spacer (CH-117)', None, 'CH-117'),
    ('Cutter Bolt Nut 1/2-13', None, 'NUT-CUT'), ('Plate Bolts 7/16-14', None, 'BOLT-PLATE'), ('Wisdom Tooth Cutter', None, 'CUTTER'),
    ('Head Bolt M10x60 SHCS 12.9', None, 'BOLT-HEAD'), ('Washer F436 1/2', None, 'BOLT-CUT'), ('Cutter Bolt 1/2-13 x 2', None, 'BOLT-CUT'),
    ('Centre Wedge', None, 'CH-110'), ('Wedge Screw 1/2-13 x 2 FHCS', None, 'BOLT-WEDGE'),
    # Dec 20 no-lathe spindle and bearing seats
    ('Koyo 23228 front', None, 'KOYO-23228'), ('Koyo 23228 rear', None, 'KOYO-23228'), ('Koyo 29328N', None, 'KOYO-29328'),
    ('SP-000', r'V-ring', 'SEAL-VRING'), ('SH-125', None, 'SEAL-COVER'), ('Jet tip', None, 'JET-TIP'),
    ('SP-000', r'^CH-106', 'CH-106'), ('SP-000', r'^CH-113', 'CH-113'), ('SP-000', r'^BR ', 'SP-BR'), ('SP-000', r'lip seal', 'SEAL-140'),
    ('SH-121 Spindle', r'^BX-A', 'SEAT-BOX'), ('SH-121 Spindle', r'^FS ', 'SEAT-FRONT'), ('SH-121 Spindle', r'^RS ', 'SEAT-REAR'),
    ('SH-121 Spindle', r'^BX-T1', 'THRUST-DISC'), ('SH-121 Spindle', r'^BX-T2', 'THRUST-PLUG'), ('SH-121 Spindle', r'^Box sleeve', 'BOX-SLEEVE'),
    ('SH-121 Spindle', r'^FR ', 'RETAINER-F'), ('SH-121 Spindle', r'^RC2', 'SEAL-LIP'), ('SH-121 Spindle', r'^RC ', 'SEAL-CAP'),
    # Dec 22 direct drive and muck hose path (they sit in SV-000 itself)
    ('DR-000', r'^(Hub|Chain|Key)', 'COUPLING'), ('DR-000', r'^Bolt.*hub to rod', 'BOLT-HUB'), ('DR-000', r'^Bolt', 'BOLT-MOUNT'), ('DR-000', r'^(Plate|Bracket)', 'MOUNT'), ('DR-000', r'^Motor', 'MOTOR'),
    ('MH-000', None, 'MUCK-HOSE'),
    ('WH-000', r'^Bracket', 'WATER-BRKT'), ('WH-000', r'^Elbow', 'WATER-ELBOW'), ('WH-000', r'^(Manifold|Screw|Barb - 1 in)', 'WATER-MAN'), ('WH-000', r'^(Hose|Barb)', 'WATER-HOSE'),
]
# bearings are modelled twice in the same place: keep the catalogue model, whose rings and rollers the jobs use
SKIP = 'vendor STEP (3Dfindit'
# copies of shell parts that the PJ master also carries (same place): keep the SH-000 ones
DUP = [('PJ-000', 'Plate - Thrust Box Rear'), ('PJ-000', 'Socket Ring')]


RING_NAMES = {'Layer 1a': 'Layer 1 front piece, 1/4 in', 'Layer 1b': 'Layer 1 rear piece, 1/4 in',
              'Layer 2': 'Layer 2, 1/2 in', 'Layer 3': 'Layer 3, 1/2 in', 'Layer 4': 'Layer 4, 1/2 in'}

meta = json.loads((src / 'all.json').read_text()); raw = (src / 'all.bin').read_bytes()

def key_for(m):
    path, n = m['path'], m['n']
    for comp, rx, k in RULES:
        if any(p == comp or p.startswith(comp) for p in path) and (rx is None or re.search(rx, n)):
            return k
    return None

bodies, pos_all, idx_all, vo, io, miss = [], [], [], 0, 0, []
for m in meta:
    if any(m['path'][0].startswith(a) and b in m['path'] for a, b in DUP):
        continue
    if any(SKIP in p for p in m['path']):
        continue
    k = key_for(m)
    if k == 'SH-107':  # the jobs pick the front-ring pieces by these names
        m['n'] = next(v for a, v in RING_NAMES.items() if m['n'].startswith(a))
    if not k: miss.append(' / '.join(m['path']) + ' :: ' + m['n']); continue
    b = raw[m['off']:m['off'] + m['len']]; nv, ni = np.frombuffer(b[:8], '<u4')
    co = np.frombuffer(b[8:8 + 12 * nv], '<f4').reshape(-1, 3); ix = np.frombuffer(b[8 + 12 * nv:], '<u4')
    assert nv < 65536
    q = np.clip(np.round(co * 100), -32767, 32767).astype('<i2')
    pos_all.append(q.ravel()); idx_all.append(ix.astype('<u2'))
    lo, hi = co.min(0), co.max(0)
    col = m['col'] if (m['ap'] or '').startswith(('UATX', 'DR ', 'Hose')) and not k.startswith('SH-1') else None
    if k == 'WATER-HOSE' and m['n'].startswith('Hose -'): col = m['col']  # blue water hoses
    if col and col[0] > 180 and col[1] < 150 and col[2] < 90:  # orange means 'being worked on' in the app: use bronze
        col = [176, 122, 74]
    bodies.append(dict(k=k, n=m['n'], comp=m['path'][-1], mat=m['mat'], kg=m['kg'], vo=vo, vn=int(nv), io=io, **{'in': int(ni)},
                       c=[round(float(x), 2) for x in (lo + hi) / 2], bb=[round(float(lo[0]), 2), round(float(hi[0]), 2), round(float(lo[1]), 2), round(float(hi[1]), 2), round(float(lo[2]), 2), round(float(hi[2]), 2)],
                       **({'col': col} if col else {})))
    vo += int(nv); io += int(ni)
if miss:
    print('UNMAPPED', len(miss)); [print('  ', x) for x in sorted(set(miss))]; sys.exit(1)

pos = np.concatenate(pos_all); idx = np.concatenate(idx_all)
pj = HERE / 'data/parts.json'; P = json.loads(pj.read_text())
P.update(bodies=bodies, posBytes=int(pos.nbytes), nVert=int(vo), nIdx=int(io), source=label)
(HERE / 'data/mesh.bin').write_bytes(pos.tobytes() + idx.tobytes())
update_cards(P['parts'])
pj.write_text(json.dumps(P, separators=(',', ':')))
print(len(P['bodies']), 'bodies', P['nVert'], 'verts', P['nIdx'], 'idx', (HERE / 'data/mesh.bin').stat().st_size, 'bytes')
