"""Measure component heights from a component-only binary STL (KiCad export, user origin = board top-left)."""
import json
import sys

import numpy as np

stl, parts_json, place_json = sys.argv[1:4]
P = json.load(open(parts_json))['parts']
L = json.load(open(place_json))
W, H = L['board']

head = open(stl, 'rb').read(5)
if head == b'solid':
    vals = [ln.split()[1:4] for ln in open(stl, encoding='ascii', errors='ignore') if ln.lstrip().startswith('vertex')]
    V = np.array(vals, dtype=float)
    n = len(V) // 3
else:
    with open(stl, 'rb') as f:
        f.read(80)
        n = int(np.frombuffer(f.read(4), np.uint32)[0])
        rec = np.frombuffer(f.read(n * 50), dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    V = rec['v'].reshape(-1, 3)
x, y, z = V[:, 0], V[:, 1], V[:, 2]
print('triangles', n, 'x', x.min(), x.max(), 'y', y.min(), y.max(), 'z', z.min(), z.max())
# KiCad 3D: y axis points up -> board y = -Y
by = -y if y.max() <= 1 else y
T = 1.67   # board thickness from stackup (general thickness)


def rot_pt(px, py, deg):
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[deg % 360]
    return px * c + py * s, -px * s + py * c


def rbbox(bb, deg, side):
    if side == 'B':
        bb = (bb[0], -bb[3], bb[2], -bb[1])
    pts = [rot_pt(bb[0], bb[1], deg), rot_pt(bb[2], bb[1], deg), rot_pt(bb[0], bb[3], deg), rot_pt(bb[2], bb[3], deg)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# detect board top surface z: smallest z of the top-side 0402 resistor bodies' bottoms is ~ board top
out = {}
for ref, (px, py, deg, side) in L['pos'].items():
    bb = rbbox(P[ref]['crt'], deg, side)
    sel = (x >= px + bb[0]) & (x <= px + bb[2]) & (by >= py + bb[1]) & (by <= py + bb[3])
    if not sel.any():
        continue
    out[ref] = (float(z[sel].max()), float(z[sel].min()), side)
zr = [v[1] for r, v in out.items() if r.startswith('R') and v[2] == 'F']
print('0402 resistor body bottoms (should equal board top):', np.median(zr))
top = np.median(zr)
bottom_face = top - T
res = {}
for ref, (zmax, zmin, side) in out.items():
    res[ref] = {'above_top': round(zmax - top, 2), 'below_bottom': round(bottom_face - zmin, 2), 'side': side}
json.dump({'board_top_z': float(top), 'parts': res}, open(sys.argv[4], 'w'), indent=1)
for ref in sorted(res, key=lambda r: -res[r]['above_top'])[:25]:
    print(f"{ref:7s} {res[ref]['side']}  above top {res[ref]['above_top']:6.2f} mm   below bottom {res[ref]['below_bottom']:6.2f} mm  ({P[ref]['value']})")
print('max protrusion below the board:', sorted(((v['below_bottom'], r) for r, v in res.items()), reverse=True)[:12])
