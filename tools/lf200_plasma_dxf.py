"""LF-200 launch frame plates as plasma-cut DXF files, plus a slot test coupon.

The plates were drawn for SendCutSend's laser (0.005-0.010 in of play in each
slot). A lab plasma cutter is less exact, so every fit feature here takes its
play from one number, CLR (clearance per side, inches). Cut the test coupon
first, find the smallest CLR column that fits, then rerun with that value:

    python tools/lf200_plasma_dxf.py --clr 0.030 --out out/dxf/lf200_plasma

Fit features that get the clearance:
- tab slots in the 2 ring-slot side plates (strip tabs 2.0 x 0.5 go through),
- the slots in the cross-plate ears and the matching notches in the side plates
  (a half-lap: each part has a 0.75 in deep cut; both parts sit on the W6 flange),
- the rail seats in the 5 cross plates (seat bottom held where the model has it,
  so the rails and the 5 deg slope do not move).

Outlines come from Fusion "LF-200 Pit Launch Frame 5deg" v9 (LF-203 cross plates,
LF-205 side plates, strips and gussets). All parts are 1/2 in A36. Units: inches.
The DXF lines are the finished part edge: set kerf compensation in the CAM.
"""
import argparse
import math
import os

import ezdxf

T = 0.5                      # plate thickness (in)
COS5 = math.cos(math.radians(5.0))
SIN5 = math.sin(math.radians(5.0))

# Cross plates (model old frame: x across, z = height, y = along the axis).
# name: (front-face height of the original top, pad top, has ears, rail-seat centre z at that face)
CROSS = {
    "CP1": dict(top=-29.03, pad=-28.8, ears=True),
    "CP2": dict(top=-30.09, pad=-29.8662, ears=True),
    "CP3": dict(top=-31.16, pad=-30.9325, ears=True),
    "CP4": dict(top=-32.22, pad=-31.9987, ears=False),
    "CP5": dict(top=-33.29, pad=-33.0649, ears=False),
}
BOT = -36.0                  # cross plate bottom (in the W6 web line)
RAIL_X = 5.697               # rail centre line, each side
PAD_X = (5.1, 7.2)           # raised rail pads
RELIEF_X = 4.6               # centre relief half-width (pipe and sled runners)
RELIEF_D = 0.6               # relief depth below the original top
EAR = dict(riser=(13.0, 15.0), ear=(15.0, 17.2), ear_bot=-30.0, ear_top=-28.5,
           slot_c=16.45, slot_depth=0.75)
# Laser seat in v9: ellipse a = 0.755 across, b = 0.755/cos5 tall, 0.5219 in above the pad top.
SEAT_A0 = 0.755
SEAT_ZC_ABOVE_PAD = 0.5219

# Side plate (model: u = along the axis from its front end, v = height above the W6 flange).
SIDE_LEN = 33.8
SIDE_H_FRONT = 30.0 - 17.5909          # height at the front end (u = 0)
SIDE_H_REAR = 30.0 - 14.6337           # height at the rear end (u = 33.8)
NOTCH_U = [25.362 - 20.05, 37.543 - 20.05, 49.724 - 20.05]   # cross plates 3, 2, 1
# Tab slot centres (u, v) from the v9 model; slots are 2.0 x 0.5 nominal, turned 5 deg.
SLOT_C = [(25.5000 - 20.05, 30 - 18.3530), (37.0000 - 20.05, 30 - 17.3468), (48.6000 - 20.05, 30 - 16.3320),
          (25.5000 - 20.05, 30 - 24.1852), (37.0000 - 20.05, 30 - 23.1790), (48.6000 - 20.05, 30 - 22.1642)]
TAB_L, TAB_W = 2.0, 0.5

# Slot strip: 1.92 wide, 33.929 long (33.8 along the axis at 5 deg), 3 tabs 2.0 x 0.5 on one edge.
STRIP_L = 33.8 / COS5
STRIP_W = 1.92
STRIP_TABS = [4.4708, 16.0157, 27.6600]


def ellipse_pts(xc, zc, a, b, x0, x1, n=24):
    """Lower part of an ellipse from x0 to x1 (x0 < x1), as points."""
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        s = max(0.0, 1 - ((x - xc) / a) ** 2)
        pts.append((x, zc - b * math.sqrt(s)))
    return pts


def seat(xc, pad, clr):
    """Rail seat cut into a pad top at x = xc: returns (x_left, x_right, points)."""
    b0 = SEAT_A0 / COS5
    zc0 = pad + SEAT_ZC_ABOVE_PAD
    bottom = zc0 - b0                       # keep the seat bottom where the model has it
    a = 0.75 + clr
    b = a / COS5
    zc = bottom + b
    h = a * math.sqrt(max(0.0, 1 - ((pad - zc) / b) ** 2))
    if xc - h < PAD_X[0] - 0.0 or xc + h > PAD_X[1]:
        raise SystemExit(f"rail seat {2*h:.3f} wide does not fit on the pad at clr {clr}")
    return xc - h, xc + h, ellipse_pts(xc, zc, a, b, xc - h, xc + h)


def cross_plate(p, clr):
    """Outline of one cross plate, counter-clockwise, in model x/z."""
    top, pad = p["top"], p["pad"]
    rd = top - RELIEF_D
    pts = []
    # right half, from the centre relief outward, then back along the left half (mirrored)
    right = [(RELIEF_X, rd), (RELIEF_X, top), (PAD_X[0], top), (PAD_X[0], pad)]
    xl, xr, sp = seat(RAIL_X, pad, clr)
    right += [(xl, pad)] + sp[1:-1] + [(xr, pad), (PAD_X[1], pad), (PAD_X[1], top)]
    if p["ears"]:
        sw = TAB_W / 2 + clr
        sd = EAR["slot_depth"] + clr
        r0, r1 = EAR["riser"]
        e1 = EAR["ear"][1]
        et, eb = EAR["ear_top"], EAR["ear_bot"]
        sc = EAR["slot_c"]
        right += [(r0, top), (r0, et), (sc - sw, et), (sc - sw, et - sd), (sc + sw, et - sd),
                  (sc + sw, et), (e1, et), (e1, eb), (r1, eb), (r1, BOT)]
    else:
        right += [(15.0, top), (15.0, BOT)]
    left = [(-x, z) for (x, z) in reversed(right)]
    # walk: bottom-right corner is right[-1]; go relief -> right side -> bottom -> left side
    pts = right + left
    return pts


def side_plate(clr):
    """Ring-slot side plate outline and tab slots, in u (along) / v (height)."""
    nw = TAB_W / 2 + clr
    nd = EAR["slot_depth"] + clr
    out = [(0.0, 0.0)]
    for u in NOTCH_U:
        out += [(u - nw, 0.0), (u - nw, nd), (u + nw, nd), (u + nw, 0.0)]
    out += [(SIDE_LEN, 0.0), (SIDE_LEN, SIDE_H_REAR), (0.0, SIDE_H_FRONT)]
    slots = []
    hl, hw = TAB_L / 2 + clr, TAB_W / 2 + clr
    for (u, v) in SLOT_C:
        c = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
        slots.append([(u + x * COS5 - y * SIN5, v + x * SIN5 + y * COS5) for (x, y) in c])
    return out, slots


def strip():
    out = [(0.0, 0.0)]
    for s in STRIP_TABS:
        out += [(s, 0.0), (s, -TAB_W), (s + TAB_L, -TAB_W), (s + TAB_L, 0.0)]
    out += [(STRIP_L, 0.0), (STRIP_L, STRIP_W), (0.0, STRIP_W)]
    return out


def gusset():
    return [(0.0, 0.0), (4.0, 0.0), (0.0, 6.0)]


# Simple flat parts read from the LF-200 model (Dec 29, v12): (key, file stem, qty, W, H, holes, note).
# Holes are (x, y, dia) from the lower-left corner, in. They go on layer HOLES: 11/16 in in 1/2 plate is
# near the smallest hole a hand plasma cuts cleanly, so cut them only if the test coupon looks good,
# otherwise centre-punch and drill 11/16.
HB = 0.6875
FLAT = [
    ("LF-201-EC", "end-cap", 8, 8.000, 7.995, [(4.000, 5.998, HB)],
     "LF-201 beam end cap, 1/2 A36, qty 8 (2 per beam). Hole 2.0 in below the top edge as installed"),
    ("LF-203F-RB", "foot-rib", 4, 7.500, 3.442, [],
     "LF-203F wall foot rib, 1/2 A36, qty 4"),
    ("LF-208-TC", "kicker-top-clip", 2, 5.000, 6.400, [(1.25, 4.92, HB), (3.75, 4.92, HB)],
     "LF-208 kicker top clip, 1/2 A36, qty 2 (L and R are the same)"),
    ("LF-208-BC", "kicker-bottom-clip", 2, 5.000, 12.000,
     [(0.75, 1.2, HB), (4.25, 1.2, HB), (0.75, 10.8, HB), (4.25, 10.8, HB)],
     "LF-208 kicker bottom clip, 1/2 A36, qty 2 (L and R are the same)"),
    ("LF-209-PD", "jack-pad", 2, 2.000, 2.000, [],
     "LF-209 leveling jack pad, 1/2 A36, qty 2"),
]
MODEL_FLAT = {"LF-201-EC": 63.589, "LF-203F-RB": 25.814, "LF-208-TC": 31.258, "LF-208-BC": 58.515, "LF-209-PD": 4.000}


def flat_area(W, H, holes):
    return W * H - sum(math.pi * d * d / 4 for (_, _, d) in holes)


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def shift(pts):
    x0 = min(p[0] for p in pts)
    y0 = min(p[1] for p in pts)
    return [(x - x0, y - y0) for (x, y) in pts], (x0, y0)


def write(path, outer, holes=(), note="", circles=()):
    doc = ezdxf.new("R2010", setup=False)
    doc.header["$INSUNITS"] = 1          # inches
    doc.header["$MEASUREMENT"] = 0
    msp = doc.modelspace()
    outer_s, (x0, y0) = shift(outer)
    msp.add_lwpolyline(outer_s, close=True, dxfattribs={"layer": "CUT"})
    for h in holes:
        msp.add_lwpolyline([(x - x0, y - y0) for (x, y) in h], close=True, dxfattribs={"layer": "CUT"})
    for (cx, cy, d) in circles:
        msp.add_circle((cx - x0, cy - y0), d / 2, dxfattribs={"layer": "HOLES"})
    if note:
        msp.add_text(note, height=0.15, dxfattribs={"layer": "NOTES"}).set_placement((0, -0.5))
    doc.saveas(path)


def coupon(clrs):
    """Test plate 10 x 4 in: open half-lap slots on top, closed tab slots in the middle,
    rail seats on the bottom, one column per clearance (left to right). A 1/4 in corner
    notch marks the top-left corner. Plus a separate 2.0 x 4 in tab to try in the closed slots."""
    W, H = 10.0, 4.0
    col = [W * (i + 0.5) / len(clrs) for i in range(len(clrs))]
    out = [(0.0, 0.0)]
    # bottom edge: rail seats, round (the coupon has no 5 deg tilt), depth 0.5 in
    for x, c in zip(col, clrs):
        r = 0.75 + c
        d = 0.5
        h = math.sqrt(r * r - (r - d) ** 2)
        zc = d - r
        pts = [(x - h, 0.0)]
        for i in range(1, 24):
            xx = x - h + 2 * h * i / 24
            pts.append((xx, -(zc + math.sqrt(max(0, r * r - (xx - x) ** 2))) + 0))
        pts.append((x + h, 0.0))
        # seat goes INTO the plate (upward from the bottom edge)
        out += [(px, -py) for (px, py) in pts]
    out += [(W, 0.0), (W, H)]
    # top edge: half-lap slots 0.75 + c deep, right to left
    for x, c in reversed(list(zip(col, clrs))):
        w = TAB_W / 2 + c
        out += [(x + w, H), (x + w, H - 0.75 - c), (x - w, H - 0.75 - c), (x - w, H)]
    out += [(0.25, H), (0.25, H - 0.25), (0.0, H - 0.25)]
    holes = []
    for x, c in zip(col, clrs):
        hl, hw = TAB_L / 2 + c, TAB_W / 2 + c
        y = H / 2
        holes.append([(x - hw, y - hl), (x + hw, y - hl), (x + hw, y + hl), (x - hw, y + hl)])
    return out, holes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clr", type=float, default=0.030, help="clearance per side, in (default 0.030)")
    ap.add_argument("--out", default="out/dxf/lf200_plasma")
    ap.add_argument("--check", action="store_true", help="print areas at the laser clearance vs the v9 model")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.check:
        model = {"CP1": 212.144, "CP2": 184.558, "CP3": 156.754, "CP4": 108.452, "CP5": 76.368}
        for k, p in CROSS.items():
            # v9 seats: a = 0.755 (clr 0.005); ear slots 0.51 wide (clr 0.005), 0.75 deep
            EAR["slot_depth"] = 0.75
            ar = abs(area(cross_plate(p, 0.005))) - 2 * 0.005 * 0  # ear depth in model has no clr
            print(f"{k}: {ar:8.3f}  model {model[k]:8.3f}")
        o, s = side_plate(0.005)
        ar = abs(area(o)) - sum(abs(area(h)) for h in s)
        print(f"side plate: {ar:8.3f}  model 461.955 (model slots 2.02 x 0.52, notches 0.51 x 0.75)")
        print(f"strip: {abs(area(strip())):8.3f}  model 68.144")
        print(f"gusset: {abs(area(gusset())):8.3f}  model 12.000")
        for k, _, _, W, H, holes, _ in FLAT:
            print(f"{k}: {flat_area(W, H, holes):8.3f}  model {MODEL_FLAT[k]:8.3f}")
        return

    c = a.clr
    tag = f"clr {c:.3f} in/side"
    parts = []
    for k, p in CROSS.items():
        pts = cross_plate(p, c)
        name = {"CP1": "LF-203-CP1", "CP2": "LF-203-CP2", "CP3": "LF-203-CP3",
                "CP4": "LF-203-CP4", "CP5": "LF-203-CP5"}[k]
        fn = f"{name}_cross-plate_qty1_A36-0.50.dxf"
        write(os.path.join(a.out, fn), pts, note=f"{name} cross plate, 1/2 A36, qty 1, {tag}")
        parts.append((fn, 1, abs(area(pts))))
    o, s = side_plate(c)
    fn = "LF-205-SP_side-plate_qty2_A36-0.50.dxf"
    write(os.path.join(a.out, fn), o, s, note=f"LF-205 ring-slot side plate, 1/2 A36, qty 2 (L and R), {tag}")
    parts.append((fn, 2, abs(area(o)) - sum(abs(area(h)) for h in s)))
    fn = "LF-205-ST_slot-strip_qty4_A36-0.50.dxf"
    write(os.path.join(a.out, fn), strip(), note="LF-205 slot strip, 1/2 A36, qty 4, tabs nominal 2.0 x 0.5")
    parts.append((fn, 4, abs(area(strip()))))
    fn = "LF-205-GU_end-gusset_qty4_A36-0.50.dxf"
    write(os.path.join(a.out, fn), gusset(), note="LF-205 end gusset, 1/2 A36, qty 4")
    parts.append((fn, 4, abs(area(gusset()))))
    for k, stem, q, W, H, holes, note in FLAT:
        fn = f"{k}_{stem}_qty{q}_A36-0.50.dxf"
        write(os.path.join(a.out, fn), [(0, 0), (W, 0), (W, H), (0, H)], note=note, circles=holes)
        parts.append((fn, q, flat_area(W, H, holes)))
    clrs = [0.015, 0.030, 0.045, 0.060]
    o, h = coupon(clrs)
    write(os.path.join(a.out, "TEST-COUPON_slot-fit_qty1_A36-0.50.dxf"), o, h,
          note="Test coupon, 1/2 A36. Columns left to right (corner notch = top left): clr 0.015 / 0.030 / 0.045 / 0.060 in per side")
    write(os.path.join(a.out, "TEST-COUPON_tab-2.0x4_qty1_A36-0.50.dxf"),
          [(0, 0), (2.0, 0), (2.0, 4.0), (0, 4.0)], note="Test tab 2.0 x 4, 1/2 A36: try it in the closed slots")
    tot = 0.0
    for fn, q, ar in parts:
        lb = ar * T * q * 0.2836
        tot += lb
        print(f"{fn:48s} qty {q}  {ar:7.2f} in2 each  {lb:6.1f} lb total")
    print(f"total {tot:.1f} lb of 1/2 in plate (before kerf and scrap); clearance {c:.3f} in per side")


if __name__ == "__main__":
    main()
