"""Mesh helpers for build_viz.py: decode the Fusion body meshes, select bodies,
find weld lines between touching parts, and read hole axes from fastener bodies.

Units are cm (the mesh stores int16 hundredths of a cm). Machine axis is +z
(front of the cutterhead at z < 0, thrust box at z ~ 90). Seen from the front,
12 o'clock is +y and the clock runs toward -x.
"""
import json, math
import numpy as np
from scipy.spatial import cKDTree

class Model:
    def __init__(self, parts_json, mesh_bin):
        d = json.load(open(parts_json))
        self.d = d
        raw = open(mesh_bin, 'rb').read()
        self.pos = np.frombuffer(raw, dtype='<i2', count=d['nVert'] * 3).reshape(-1, 3).astype(np.float64) / 100.0
        self.idx = np.frombuffer(raw, dtype='<u2', count=d['nIdx'], offset=d['posBytes']).astype(np.int64)
        self.bodies = d['bodies']
        self.by_key = {}
        for i, b in enumerate(self.bodies):
            self.by_key.setdefault(b['k'], []).append(i)
        self._tri = {}

    # ---------- geometry of one body ----------
    def tris(self, i):
        if i not in self._tri:
            b = self.bodies[i]
            ix = self.idx[b['io']:b['io'] + b['in']] + b['vo']
            self._tri[i] = self.pos[ix].reshape(-1, 3, 3)
        return self._tri[i]

    def verts(self, i):
        b = self.bodies[i]
        return self.pos[b['vo']:b['vo'] + b['vn']]

    def centre(self, i):
        return np.array(self.bodies[i]['c'])

    def sample(self, i, spacing=0.25, box=None):
        """Area-weighted surface samples (points, normals)."""
        T = self.tris(i)
        if box is not None:
            lo, hi = box
            tmin, tmax = T.min(1), T.max(1)
            keep = np.all(tmax >= lo, 1) & np.all(tmin <= hi, 1)
            T = T[keep]
        if not len(T):
            return np.zeros((0, 3)), np.zeros((0, 3))
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        cr = np.cross(e1, e2)
        area = np.linalg.norm(cr, axis=1) / 2
        ok = area > 1e-9
        T, e1, e2, cr, area = T[ok], e1[ok], e2[ok], cr[ok], area[ok]
        nrm = cr / (2 * area[:, None])
        n = np.maximum(1, np.round(area / (spacing * spacing)).astype(int))
        rep = np.repeat(np.arange(len(T)), n)
        rng = np.random.default_rng(7)
        u, v = rng.random(len(rep)), rng.random(len(rep))
        flip = u + v > 1
        u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
        p = T[rep, 0] + e1[rep] * u[:, None] + e2[rep] * v[:, None]
        return p, nrm[rep]

    def bbox(self, i):
        b = self.bodies[i]['bb']
        return np.array([b[0], b[2], b[4]]), np.array([b[1], b[3], b[5]])

    # ---------- selection ----------
    def select(self, spec):
        """'KEY' all bodies; 'KEY:l1,5' bodies on tube lines; 'KEY#0,2' by order;
        'KEY@text' body name contains text; 'KEY~z<20' by centre z; combine with spaces."""
        out = []
        for tok in spec.split():
            if '@' in tok:
                k, txt = tok.split('@', 1)
                out += [i for i in self.by_key.get(k, []) if txt.lower() in self.bodies[i]['n'].lower()]
            elif ':l' in tok:
                k, ls = tok.split(':l')
                want = [int(x) for x in ls.split(',')]
                for i in self.by_key.get(k, []):
                    c = self.bodies[i]['c']
                    if math.hypot(c[0], c[1]) < 3:
                        continue
                    ang = math.degrees(math.atan2(-c[0], c[1])) % 360  # clockwise from 12 seen from the front
                    line = min(range(1, 9), key=lambda L: abs(((ang - (L * 45 - 22.5)) + 180) % 360 - 180))
                    if line in want:
                        out.append(i)
            elif '#' in tok:
                k, ns = tok.split('#')
                lst = self.by_key.get(k, [])
                out += [lst[int(x)] for x in ns.split(',') if int(x) < len(lst)]
            elif '~' in tok:
                k, cond = tok.split('~')
                ax = 'xyz'.index(cond[0]); op = cond[1]; val = float(cond[2:])
                for i in self.by_key.get(k, []):
                    c = self.bodies[i]['c'][ax]
                    if (op == '<' and c < val) or (op == '>' and c > val):
                        out.append(i)
            else:
                out += self.by_key.get(tok, [])
        seen = set(); res = []
        for i in out:
            if i not in seen:
                seen.add(i); res.append(i)
        return res

    # ---------- weld lines ----------
    def contact(self, A, B, tol=0.32, spacing=0.22):
        """Points on the surfaces of bodies A that sit next to bodies B, on faces
        that meet B at an angle (where a fillet goes). Returns list of ordered paths."""
        pts = []
        for a in A:
            lo, hi = self.bbox(a)
            for b in B:
                if a == b:
                    continue
                blo, bhi = self.bbox(b)
                if np.any(lo - tol > bhi) or np.any(blo - tol > hi):
                    continue
                pa, na = self.sample(a, spacing, (blo - tol, bhi + tol))
                pb, nb = self.sample(b, spacing, (lo - tol, hi + tol))
                if not len(pa) or not len(pb):
                    continue
                tr = cKDTree(pb)
                dist, j = tr.query(pa, distance_upper_bound=tol)
                hit = np.isfinite(dist)
                if not hit.any():
                    continue
                dots = np.abs(np.einsum('ij,ij->i', na[hit], nb[j[hit]]))
                sel = pa[hit][dots < 0.55]
                if len(sel):
                    pts.append(sel)
        if not pts:
            return []
        P = np.vstack(pts)
        return paths_from_cloud(P)

    # ---------- holes from fastener bodies ----------
    def holes_from(self, spec, toward=None, axis=None):
        """One (point, unit dir) per fastener body. Bolt bodies: long axis; washers: thin axis.
        Direction points toward the 'toward' point/body centroid."""
        out = []
        for i in self.select(spec):
            V = self.verts(i)
            c = V.mean(0)
            if axis is not None:
                d = np.array(axis, float)
            else:
                w, vecs = np.linalg.eigh(np.cov((V - c).T))
                name = self.bodies[i]['n'].lower()
                d = vecs[:, 0] if 'washer' in name else vecs[:, 2]
            d = d / np.linalg.norm(d)
            if toward is not None:
                t = np.array(toward, float) if not isinstance(toward, str) else np.mean([self.centre(k) for k in self.select(toward)], 0)
                if np.dot(t - c, d) < 0:
                    d = -d
            out.append((c, d, i))
        return out


def paths_from_cloud(P, link=0.7, step=0.35, min_len=0.8):
    """Split a point cloud into connected joints, order each into a path, thin it."""
    if len(P) > 40000:
        P = P[np.random.default_rng(1).choice(len(P), 40000, replace=False)]
    # thin first
    tr = cKDTree(P)
    keep = np.ones(len(P), bool)
    for i in range(len(P)):
        if keep[i]:
            for j in tr.query_ball_point(P[i], step * 0.6):
                if j != i:
                    keep[j] = False
    P = P[keep]
    tr = cKDTree(P)
    pairs = tr.query_pairs(link, output_type='ndarray')
    parent = np.arange(len(P))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, b in pairs:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for i in range(len(P)):
        groups.setdefault(find(i), []).append(i)
    paths = []
    for g in groups.values():
        Q = P[g]
        if len(Q) < 3:
            continue
        span = np.ptp(Q, 0).max()
        if span < min_len:
            continue
        paths.append(order_path(Q))
    paths.sort(key=lambda p: (-len(p)))
    return paths


def order_path(Q):
    """Nearest-neighbour chain from one end (the point farthest from the centroid)."""
    c = Q.mean(0)
    start = int(np.argmax(np.linalg.norm(Q - c, axis=1)))
    n = len(Q); used = np.zeros(n, bool); order = [start]; used[start] = True
    tr = cKDTree(Q)
    cur = start
    for _ in range(n - 1):
        k = min(n, 12)
        while True:
            d, j = tr.query(Q[cur], k=k)
            j = np.atleast_1d(j); cand = [x for x in j if x < n and not used[x]]
            if cand or k >= n:
                break
            k = min(n, k * 3)
        if not cand:
            break
        nxt = cand[0]
        used[nxt] = True; order.append(nxt); cur = nxt
    return Q[order]


def circle(c, normal, r, n=40, a0=0.0, sweep=360.0):
    c = np.array(c, float); nz = np.array(normal, float); nz /= np.linalg.norm(nz)
    ref = np.array([0, 1, 0.]) if abs(nz[1]) < 0.9 else np.array([1, 0, 0.])
    u = np.cross(nz, ref); u /= np.linalg.norm(u); v = np.cross(nz, u)
    t = np.radians(a0 + np.linspace(0, sweep, n))
    return c + r * (np.outer(np.cos(t), u) + np.outer(np.sin(t), v))
