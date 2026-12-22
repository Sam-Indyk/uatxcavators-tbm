"""Draw the SH-107 front ring as the 5 laser-cut pieces that were delivered.

The Fusion mesh export still has the ring as one body. The ordered DXFs (SendCutSend batch 1)
are plain rings with one outside diameter and four bores, so they are drawn here from their radii.
import_fusion.py calls split_front_ring() after each import. To patch the current data:

    python3 tools/front_ring.py
"""
import json, math
from pathlib import Path
import numpy as np

IN = 2.54
OD_R = 9.9402  # in
# name, bore radius (in), thickness (in), front to rear
LAYERS = [
    ('Layer 1 front piece, 1/4 in', 9.50525, 0.25),
    ('Layer 1 rear piece, 1/4 in', 9.50525, 0.25),
    ('Layer 2, 1/2 in', 9.1303, 0.50),
    ('Layer 3, 1/2 in', 8.75535, 0.50),
    ('Layer 4, 1/2 in', 8.3804, 0.50),
]
KG_PER_IN3 = 7.85e-6 * 25.4 ** 3


def ring_mesh(ri, ro, z0, z1, n=96):
    """Vertices (cm) and outward-facing triangle indices of a flat ring."""
    a = 2 * np.pi * np.arange(n) / n
    v = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z)] for r, z in ((ri, z0), (ro, z0), (ro, z1), (ri, z1))])
    t = []
    for k in range(4):  # front face, OD, rear face, bore
        p, q = k * n, (k + 1) % 4 * n
        for i in range(n):
            j = (i + 1) % n
            t += [p + i, p + j, q + j, p + i, q + j, q + i]
    t = np.array(t).reshape(-1, 3)
    # the four corners run clockwise in the (r, z) plane, so flip if the first normal points inwards
    c = np.cross(v[t[0, 1]] - v[t[0, 0]], v[t[0, 2]] - v[t[0, 0]])
    return v, (t if c[2] < 0 else t[:, ::-1]).ravel()


def split_front_ring(P, pos, idx):
    """Replace the single SH-107 body: piece 1 takes its place in the list, the rest go at the end."""
    at = [i for i, b in enumerate(P['bodies']) if b['k'] == 'SH-107']
    if len(at) != 1:
        return pos, idx
    pos, idx, z = [pos], [idx], 0.0
    vo, io = P['nVert'], P['nIdx']
    for n, (name, ri, t) in enumerate(LAYERS):
        v, ix = ring_mesh(ri * IN, OD_R * IN, z * IN, (z + t) * IN)
        r = round(OD_R * IN, 2)
        b = dict(k='SH-107', n=name, comp='Front Ring', mat='Steel ASTM A36',
                 kg=round(math.pi * (OD_R ** 2 - ri ** 2) * t * KG_PER_IN3, 3),
                 vo=vo, vn=len(v), io=io, c=[0.0, 0.0, round((z + t / 2) * IN, 2)],
                 bb=[-r, r, -r, r, round(z * IN, 2), round((z + t) * IN, 2)])
        b['in'] = len(ix)
        pos.append(np.round(v * 100).astype('<i2').ravel()); idx.append(ix.astype('<u2'))
        vo += len(v); io += len(ix); z += t
        if n == 0:
            P['bodies'][at[0]] = b
        else:
            P['bodies'].append(b)
    pos, idx = np.concatenate(pos), np.concatenate(idx)
    P.update(posBytes=int(pos.nbytes), nVert=int(vo), nIdx=int(io))
    return pos, idx


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    pj, mb = root / 'data/parts.json', root / 'data/mesh.bin'
    P, raw = json.loads(pj.read_text()), mb.read_bytes()
    pos = np.frombuffer(raw, '<i2', P['nVert'] * 3)
    idx = np.frombuffer(raw, '<u2', P['nIdx'], P['posBytes'])
    pos, idx = split_front_ring(P, pos, idx)
    mb.write_bytes(pos.tobytes() + idx.tobytes())
    pj.write_text(json.dumps(P, separators=(',', ':')))
    print(sum(b['k'] == 'SH-107' for b in P['bodies']), 'front ring pieces,', len(P['bodies']), 'bodies')
