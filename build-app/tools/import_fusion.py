"""Import a read-only mesh export of the Fusion master assembly into the build app.

Input: a folder with all.bin + all.json written by the Fusion export script
(tools/fusion_export_meshes.py, run through the Fusion MCP or the Scripts dialog).
all.bin holds, per body: uint32 nVert, uint32 nIdx, float32 xyz (cm, Fusion world), uint32 indices.
all.json holds, per body: path (component names), n (body name), col, ap (appearance), mat, kg, off, len.

Output: data/mesh.bin (int16 positions in 1/100 cm, then uint16 per-body indices) and the
`bodies` list of data/parts.json. Part cards, steps and pins in parts.json are kept; new parts
get cards from NEW_CARDS below.

    python3 tools/import_fusion.py /path/to/export "Fusion SV-000 As-Ordered v6, Dec 20 2026"
"""
import json, sys, re
from pathlib import Path
import numpy as np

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
    ('Breather Check Valve - 2 in slip-in duckbill', None, 'BRE-DUCK'), ('Breather Flush Port - 1/2 NPT half coupling', None, 'BRE-COUP'),
    ('Front Ring', None, 'SH-107'), ('Skin Panel', None, 'SH-108'), ('Skin Screw - BHCS 1/4-20 x 1/2', None, 'SCREW-SKIN'), ('Skin Spacer', None, 'SH-121'),
    ('Jacking Pipe', None, 'PJ-101'), ('Thrust Plate', None, 'PJ-111'), ('Spigot Ring', None, 'PJ-112'), ('Saddle Ear', None, 'PJ-114'),
    ('Saddle Pin', None, 'PJ-115'), ('Saddle Block', None, 'PJ-113'), ('Pin Bolt - HHCS 1-1/4-7 x 5 Gr 5', None, 'BOLT-PIN'), ('Pin Washer - F436 1-1/4', None, 'BOLT-PIN'),
    ('Cutterhead Bar', None, 'CH-101'), ('Mount Block', None, 'CH-103'), ('Wisdom Tooth Cutter', None, 'CUTTER'),
    ('Head Bolt M10x60 SHCS 12.9', None, 'BOLT-HEAD'), ('Washer F436 1/2', None, 'BOLT-CUT'), ('Cutter Bolt 1/2-13 x 1.75', None, 'BOLT-CUT'),
    ('Centre Wedge', None, 'CH-110'), ('Wedge Screw 1/2-13 x 1.5 FHCS', None, 'BOLT-WEDGE'), ('Paddle', None, 'CH-102'),
    # Dec 20 no-lathe spindle and bearing seats
    ('Koyo 23228 front', None, 'KOYO-23228'), ('Koyo 23228 rear', None, 'KOYO-23228'), ('Koyo 29328N', None, 'KOYO-29328'),
    ('SP-000', r'^CH-106', 'CH-106'), ('SP-000', r'^CH-113', 'CH-113'), ('SP-000', r'^BR ', 'SP-BR'), ('SP-000', r'lip seal', 'SEAL-140'),
    ('SH-121 Spindle', r'^BX-A', 'SEAT-BOX'), ('SH-121 Spindle', r'^FS ', 'SEAT-FRONT'), ('SH-121 Spindle', r'^RS ', 'SEAT-REAR'),
    ('SH-121 Spindle', r'^BX-T1', 'THRUST-DISC'), ('SH-121 Spindle', r'^BX-T2', 'THRUST-PLUG'), ('SH-121 Spindle', r'^Box sleeve', 'BOX-SLEEVE'),
    ('SH-121 Spindle', r'^FR ', 'RETAINER-F'), ('SH-121 Spindle', r'^RC2', 'SEAL-LIP'), ('SH-121 Spindle', r'^RC ', 'SEAL-CAP'),
]
# copies of shell parts that the PJ master also carries (same place): keep the SH-000 ones
DUP = [('PJ-000', 'Plate - Thrust Box Rear'), ('PJ-000', 'Socket Ring')]

S = "Spindle cartridge"
NEW_CARDS = {
    'CH-102': dict(name="Paddles and struts (Daniel)", grp="Cutterhead", qty=2, what="The two 1 in paddles (2 x 1/2 in plates each) with the struts that brace them to the bar.", stock="1/2 in A36 plate", bom="", supplier="SendCutSend batch 2", make="Laser cut.", work="Stitch each plate pair, weld to the bar.", joins="Welded to the cutterhead bar and the hub stack."),
    'KOYO-23228': dict(name="Radial bearings Koyo 23228 (donated)", grp=S, qty=2, what="Spherical roller bearings, 140 x 250 x 88 mm. Front one locates, rear one floats.", stock="Koyo 23228, donated by JTEKT", bom="BOM-021", supplier="Koyo (sponsor)", make="Purchased (on hand).", work="Slip fit on the rod with Loctite 641; outer rings in the laser seat stacks.", joins="Inner ring on CH-106, outer ring in SEAT-FRONT / SEAT-REAR."),
    'KOYO-29328': dict(name="Thrust bearing Koyo 29328N (donated)", grp=S, qty=1, what="Spherical roller thrust bearing, 140 x 240 x 60 mm. Carries the cutterhead thrust into the box.", stock="Koyo 29328N, donated by JTEKT", bom="BOM-347", supplier="Koyo (sponsor)", make="Purchased (on hand; a spare is in the box).", work="Shaft washer against the backing ring, housing washer on the thrust disc.", joins="Between SP-BR and THRUST-DISC."),
    'SP-BR': dict(name="Backing ring", grp=S, qty=1, what="1/4 in ring, 190 x 140.5 mm, that the thrust bearing shaft washer bears on.", stock="1/4 in plate", bom="", supplier="Laser cut", make="Laser cut.", work="Deburr.", joins="Slips on CH-106 behind the front bearing."),
    'SEAL-140': dict(name="Rear lip seal 140 x 170 x 15", grp="Seals and covers", qty=1, what="Keeps grease in at the rear seal cap.", stock="Catalogue lip seal", bom="", supplier="TBD", make="Purchased.", work="Press into the seal cap.", joins="In SEAL-CAP on CH-106."),
    'SEAT-BOX': dict(name="Box seat rings (BX-A, 3 layers)", grp=S, qty=3, what="Laser-cut rings with a 250.15 mm bore that hold the bearing outer rings in the bulkhead box.", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut ring stack, bolted or welded + Loctite 660.", work="Stack, align on a mandrel, weld.", joins="Welded inside the box sleeve."),
    'SEAT-FRONT': dict(name="Front seat rings (FS, 3 layers)", grp=S, qty=3, what="Ring stack, 250.15 mm bore, for the front 23228 outer ring.", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut ring stack.", work="Stack and weld.", joins="Front of the box."),
    'SEAT-REAR': dict(name="Rear seat rings (RS, 7 layers)", grp=S, qty=7, what="Ring stack, 250.15 mm bore, for the rear 23228 outer ring (floats axially).", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut ring stack.", work="Stack and weld.", joins="Rear of the box."),
    'THRUST-DISC': dict(name="Thrust disc BX-T1", grp=S, qty=1, what="9.70 in OD x 150 mm bore x 1/2 in disc the thrust bearing housing washer sits on.", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut, flat as cut.", work="Weld into the box.", joins="Behind the 29328N."),
    'THRUST-PLUG': dict(name="Thrust plug BX-T2", grp=S, qty=1, what="219.6 mm OD x 150 mm bore x 1/2 in plug in the rear plate bore, CJP welded.", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut.", work="CJP weld into the rear bulkhead plate bore.", joins="SH-112 rear plate."),
    'BOX-SLEEVE': dict(name="Box sleeve (10 NPS XH, BOM-007)", grp=S, qty=1, what="3.067 in cut of 10 in XH pipe around the seat stack (replaces the old hub ring).", stock="10 NPS XH pipe", bom="BOM-007", supplier="On hand", make="Band saw cut.", work="Grind weld zones.", joins="Welded between the bulkhead plates."),
    'RETAINER-F': dict(name="Front retainer FR", grp=S, qty=1, what="1/4 in ring, 230 mm bore, bolted over the front seat; shims under it set the end play.", stock="1/4 in plate", bom="", supplier="Laser cut", make="Laser cut.", work="Drill and tap per the redesign.", joins="Bolted to the front of the box."),
    'SEAL-CAP': dict(name="Rear seal cap RC", grp="Seals and covers", qty=1, what="1/2 in cap, 170 mm bore, that holds the rear lip seal.", stock="1/2 in plate", bom="", supplier="Laser cut", make="Laser cut.", work="—", joins="Rear of the box."),
    'SEAL-LIP': dict(name="Rear seal lip ring RC2", grp="Seals and covers", qty=1, what="1/4 in ring, 150 mm bore, retains the rear lip seal.", stock="1/4 in plate", bom="", supplier="Laser cut", make="Laser cut.", work="—", joins="On the seal cap."),
}
UPDATE_CARDS = {
    'SH-107': {'stock': '4 laser-cut A36 layers from SendCutSend batch 1 (2.00 in thick in all, OD 19.88 in). Sam switched back from the 2 in pipe cut on Dec 21.', 'bom': 'BOM-233', 'supplier': 'SendCutSend (received)', 'make': 'Stack the 4 layers, biggest hole at the front, clamp and stitch-weld at the inside step corners (Z02, Z10).', 'work': 'Inside steps form the cutting bevel; break the sharp front edge. 12 radial 1/4-20 taps at Z 1.75 (10 skin + 2 runner screws), drilled through the skin at fit-up.', 'joins': 'Skin laps over its OD (sealant bead) and is screwed into it with 10 screws; 2 runner screws.', 'weldTo': [], 'status': 'Laser layers received (batch 1)', 'notes': 'Pipe-ring version dropped Dec 21.'},
    'SH-108': {'joins': 'Bolted: 1/4-20 x 1/2 button head screws over SH-121 spacers. Runs the full 35.5 in from Z 0 and laps over the front ring OD (10 screws into the ring).', 'weldTo': []},
    'CH-106': dict(name="Spindle (140 mm chrome rod)", what="One-diameter rotating shaft: 140 mm induction-hardened chrome rod, 16.6 in long. No lathe work.", stock="140 mm chrome rod", bom="", supplier="TBD (rod quote)", make="Saw to length. No turning.", work="Bearings and hub slip on with retaining compound.", joins="Cutterhead hub CH-113 at the front; bearings; drive flange at the rear.", status="Dec 20 redesign"),
    'CH-113': dict(name="Cutterhead hub (ring stack)", what="10 x 1/2 in laser rings, 6.5 in OD x 140.5 mm bore, welded into a hub that slips over the rod.", stock="1/2 in plate", bom="", supplier="SendCutSend batch 2 (resized)", make="Laser cut.", work="Stack on a mandrel, weld to the bar.", status="Dec 20 redesign"),
}
GONE = ['SH-115', 'CH-107', 'CH-111', 'KOYO-CONE', 'KOYO-CUP', 'CH-108', 'CH-109', 'SEAL-5', 'ORING', 'SEAL-25', 'BOLT-CAR', 'BOLT-COV', 'CH-112']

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
    k = key_for(m)
    if not k: miss.append(' / '.join(m['path']) + ' :: ' + m['n']); continue
    b = raw[m['off']:m['off'] + m['len']]; nv, ni = np.frombuffer(b[:8], '<u4')
    co = np.frombuffer(b[8:8 + 12 * nv], '<f4').reshape(-1, 3); ix = np.frombuffer(b[8 + 12 * nv:], '<u4')
    assert nv < 65536
    q = np.clip(np.round(co * 100), -32767, 32767).astype('<i2')
    pos_all.append(q.ravel()); idx_all.append(ix.astype('<u2'))
    lo, hi = co.min(0), co.max(0)
    col = m['col'] if (m['ap'] or '').startswith('UATX') and not k.startswith('SH-1') else None
    if col and col[0] > 180 and col[1] < 150 and col[2] < 90:  # orange means 'being worked on' in the app: use bronze
        col = [176, 122, 74]
    bodies.append(dict(k=k, n=m['n'], comp=m['path'][-1], mat=m['mat'], kg=m['kg'], vo=vo, vn=int(nv), io=io, **{'in': int(ni)},
                       c=[round(float(x), 2) for x in (lo + hi) / 2], bb=[round(float(lo[0]), 2), round(float(hi[0]), 2), round(float(lo[1]), 2), round(float(hi[1]), 2), round(float(lo[2]), 2), round(float(hi[2]), 2)],
                       **({'col': col} if col else {})))
    vo += int(nv); io += int(ni)
if miss:
    print('UNMAPPED', len(miss)); [print('  ', x) for x in sorted(set(miss))]; sys.exit(1)

pos = np.concatenate(pos_all); idx = np.concatenate(idx_all)
(HERE / 'data/mesh.bin').write_bytes(pos.tobytes() + idx.tobytes())
pj = HERE / 'data/parts.json'; P = json.loads(pj.read_text())
P.update(bodies=bodies, posBytes=int(pos.nbytes), nVert=int(vo), nIdx=int(io), source=label)
for k, c in NEW_CARDS.items():
    P['parts'][k] = dict(dict(key=k, weldTo=[], status="Dec 20 redesign", notes="", pending=False), **c)
for k, c in UPDATE_CARDS.items(): P['parts'][k].update(c)
for k in GONE:
    if k in P['parts']:
        P['parts'][k]['gone'] = True
        P['parts'][k]['notes'] = "Not in the Dec 20 no-lathe design (replaced). Kept for reference."
pj.write_text(json.dumps(P, separators=(',', ':')))
print(len(bodies), 'bodies', vo, 'verts', io, 'idx', (HERE / 'data/mesh.bin').stat().st_size, 'bytes')
