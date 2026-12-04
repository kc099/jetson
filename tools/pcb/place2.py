"""Two-sided floorplan + greedy connectivity-driven placement for the JetsonPLC carrier (Rev 0.3, v2).

Top side: everything except the M.2 NVMe socket, its standoff and its passives (bottom side, under the SODIMM,
mirroring Antmicro's jetson-orin-baseboard arrangement). Board coordinates: mm, origin = board top-left, y down.
Bottom-side transform (verified in KiCad 10): local (x, y) -> rotate(x, -y, deg).
Output: placement2.json {ref: [x, y, rot, side]}.
"""
import json
import math
import sys

import numpy as np

D = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
P, NETS = D['parts'], D['nets']

W, H = 140.0, 128.0
CX, CY = 70.0, 80.0                        # SODIMM footprint origin (rot 180: pin 1 at left, module towards -y)
RES = 0.25
GX, GY = int(round(W / RES)), int(round(H / RES))
HOLES = [(4.0, 4.0), (W - 4.0, 4.0), (4.0, 89.0), (W - 4.0, 89.0)]   # M3, board-only; bottom pair sits above the RJ45s
# Jetson module standoffs: Antmicro offsets (rot-0 frame) (-31.79, +34.08) / (+31.82, +34.09) -> rot 180 here
STANDOFFS = {'H201': (CX + 31.79, CY - 34.08), 'H202': (CX - 31.82, CY - 34.09)}
# Module body above the board (69.6 x 45): keep top side free of parts, except the two standoffs
MODULE_TOP = [(CX - 34.8, CY - 30.0, CX + 34.8, CY - 6.0), (CX - 28.3, CY - 39.0, CX + 28.3, CY - 30.0)]
# M.2 Key M on the bottom: Antmicro J2 offset (+27.88, +2.73) from the SODIMM in rot-0 frame -> (-27.88, -2.73) here
J501_POS = (CX - 27.88, CY - 2.73)
H501_POS = (J501_POS[0] + 79.84, J501_POS[1])      # 2280 spacer (Antmicro SP8 distance)
CARD = (J501_POS[0] + 4.9, J501_POS[1] - 11.2, H501_POS[0] + 3.0, J501_POS[1] + 11.2)
GNDS = {'GND', 'FIELD_GND', 'CGND'}
RAILS = {n for n, v in NETS.items() if len(v) >= 7} | GNDS
BOTTOM_SHEETS = {'/NVMe/'}


def rot_pt(x, y, deg):
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[deg % 360]
    return x * c + y * s, -x * s + y * c


def tr(x, y, deg, side):
    return rot_pt(x, -y, deg) if side == 'B' else rot_pt(x, y, deg)


def rbbox(bb, deg, side='F'):
    if side == 'B':
        bb = (bb[0], -bb[3], bb[2], -bb[1])
    pts = [rot_pt(bb[0], bb[1], deg), rot_pt(bb[2], bb[1], deg), rot_pt(bb[0], bb[3], deg), rot_pt(bb[2], bb[3], deg)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


occ = {'F': np.zeros((GY, GX), np.uint8), 'B': np.zeros((GY, GX), np.uint8)}


def mark(sides, x0, y0, x1, y1):
    ix0, iy0 = max(0, int(math.floor(x0 / RES))), max(0, int(math.floor(y0 / RES)))
    ix1, iy1 = min(GX, int(math.ceil(x1 / RES))), min(GY, int(math.ceil(y1 / RES)))
    if ix1 > ix0 and iy1 > iy0:
        for s in sides:
            occ[s][iy0:iy1, ix0:ix1] = 1


pos, pad_abs = {}, {}


def side_of(ref):
    return 'B' if P[ref]['sheet'] in BOTTOM_SHEETS else 'F'


def gap_of(ref):
    n = len(P[ref]['padnets'])
    if ref.startswith('J'):
        return 0.5
    return 0.8 if n >= 5 else 0.3


def put(ref, x, y, deg, side=None):
    side = side or side_of(ref)
    p = P[ref]
    pos[ref] = (round(x, 3), round(y, 3), deg, side)
    bb = rbbox(p['crt'], deg, side)
    g = gap_of(ref)
    mark(('F', 'B') if p['tht'] else (side,), x + bb[0] - g, y + bb[1] - g, x + bb[2] + g, y + bb[3] + g)
    pad_abs[ref] = [(num, x + tr(px, py, deg, side)[0], y + tr(px, py, deg, side)[1], net) for num, px, py, net in p['padnets']]


OUTWARD = {'top': (0, -1), 'bottom': (0, 1), 'left': (-1, 0), 'right': (1, 0)}


def edge_place(ref, edge, along, mouth):
    p = P[ref]
    deg = [d for d in (0, 90, 180, 270) if tuple(round(v) for v in rot_pt(mouth[0], mouth[1], d)) == OUTWARD[edge]][0]
    fb, cb = rbbox(p['fab'] or p['crt'], deg), rbbox(p['crt'], deg)
    if edge == 'bottom':
        x, y = along - (cb[0] + cb[2]) / 2, H - fb[3]
    elif edge == 'top':
        x, y = along - (cb[0] + cb[2]) / 2, -fb[1]
    elif edge == 'right':
        x, y = W - fb[2], along - (cb[1] + cb[3]) / 2
    else:
        x, y = -fb[0], along - (cb[1] + cb[3]) / 2
    put(ref, x, y, deg)


# ------------------------------------------------------------------ keepouts
m = int(0.5 / RES)
for s in ('F', 'B'):
    occ[s][:m, :] = occ[s][-m:, :] = 1
    occ[s][:, :m] = occ[s][:, -m:] = 1
for hx, hy in HOLES:
    mark(('F', 'B'), hx - 4.5, hy - 4.5, hx + 4.5, hy + 4.5)
for r in MODULE_TOP:
    mark(('F',), *r)
mark(('B',), *CARD)

# ------------------------------------------------------------------ fixed parts
FIXED_EDGE = [  # bottom edge = data I/O (order follows the SODIMM pin order), top edge = all wiring terminals
    ('J801', 'bottom', 10.9, (1, 0)), ('J311', 'bottom', 32.7, (0, 1)), ('J401', 'bottom', 53.15, (1, 0)),
    ('J321', 'bottom', 69.65, (0, 1)), ('J341', 'bottom', 86.45, (-1, 0)), ('J301', 'bottom', 107.2, (0, 1)),
    ('J701', 'bottom', 129.0, (1, 0)),
    ('J1001', 'top', 20.8, (0, 1)), ('J1002', 'top', 50.3, (0, 1)), ('U901', 'top', 92.3, (0, -1)),
    ('J101', 'top', 124.7, (0, -1)),
]
for ref, edge, along, mouth in FIXED_EDGE:
    edge_place(ref, edge, along, mouth)
put('J1', CX, CY, 180, 'F')
for ref, (x, y) in STANDOFFS.items():
    put(ref, x, y, 0, 'F')
put('J501', J501_POS[0], J501_POS[1], 270, 'B')     # card runs towards +x (verified transform)
put('H501', H501_POS[0], H501_POS[1], 0, 'B')

# ------------------------------------------------------------------ regions per sheet
R = {
    '/IndustrialIO/': [(0.5, 11, 67, 41), (0.5, 41, 35, 52)],
    '/ESP32/': [(67, 27, 118, 41)],
    '/Power/': [(105, 12, 139.5, 94)],
    '/System/': [(0.5, 41, 35, 72), (67, 27, 118, 41)],
    '/USB/': [(22, 93, 118.5, 109.1), (64.5, 93, 75, 121.5), (43.5, 93, 63, 114.3)],
    '/HDMI/': [(43.5, 93, 64.5, 114.3), (22, 93, 43.5, 109)],
    '/LAN1_GbE/': [(109.5, 84, 139.5, 94), (116, 93, 119, 109)],
    '/LAN2_I210/': [(0.5, 41, 31, 94), (20.8, 93, 24, 109)],
    '/NVMe/': [(10, 54, 47, 100)],
}
masks = {}


def region_mask(sheet):
    if sheet not in masks:
        mk = np.zeros((GY, GX), bool)
        for x0, y0, x1, y1 in R.get(sheet, [(0, 0, W, H)]):
            mk[int(y0 / RES):int(y1 / RES), int(x0 / RES):int(x1 / RES)] = True
        masks[sheet] = mk
    return masks[sheet]


def find_spot(ref, deg, target, sheet, side, anywhere=False):
    p = P[ref]
    bb = rbbox(p['crt'], deg, side)
    g = gap_of(ref)
    wc, hc = int(math.ceil((bb[2] - bb[0] + 2 * g) / RES)), int(math.ceil((bb[3] - bb[1] + 2 * g) / RES))
    grid = (occ['F'] | occ['B']) if p['tht'] else occ[side]
    S = np.zeros((GY + 1, GX + 1), np.int32)
    S[1:, 1:] = grid.astype(np.int32).cumsum(0).cumsum(1)
    win = S[hc:, wc:] - S[:-hc, wc:] - S[hc:, :-wc] + S[:-hc, :-wc]
    iy, ix = np.nonzero(win == 0)
    if len(iy) == 0:
        return None
    cx, cy = (ix + wc / 2) * RES, (iy + hc / 2) * RES
    if not anywhere:
        ok = region_mask(sheet)[np.clip((cy / RES).astype(int), 0, GY - 1), np.clip((cx / RES).astype(int), 0, GX - 1)]
        if not ok.any():
            return None
        cx, cy = cx[ok], cy[ok]
    d2 = (cx - target[0]) ** 2 + (cy - target[1]) ** 2
    k = int(np.argmin(d2))
    return cx[k] - (bb[0] + bb[2]) / 2, cy[k] - (bb[1] + bb[3]) / 2, math.sqrt(d2[k])


net_pads = {}
for ref, p in P.items():
    for num, x, y, net in p['padnets']:
        if net:
            net_pads.setdefault(net, []).append(ref)


def placed_pts(net, exclude):
    return [(X, Y) for r in set(net_pads.get(net, [])) if r in pos and r != exclude for num, X, Y, n in pad_abs[r] if n == net]


decap_count = {}


def anchor_target(ref):
    p = P[ref]
    best = None
    for net in [n for _, _, _, n in p['padnets'] if n and n not in GNDS]:
        for r in set(net_pads.get(net, [])):
            if r == ref or r not in pos or P[r]['sheet'] != p['sheet']:
                continue
            for num, X, Y, n in pad_abs[r]:
                if n == net:
                    key = (len(P[r]['padnets']) < 5, decap_count.get((r, num), 0), -len(P[r]['padnets']))
                    if best is None or key < best[0]:
                        best = (key, (r, num), (X, Y))
    if best:
        decap_count[best[1]] = decap_count.get(best[1], 0) + 1
        return best[2]
    return None


def signal_target(ref):
    means = []
    for num, x, y, net in P[ref]['padnets']:
        if not net or net in RAILS or net.startswith('unconnected'):
            continue
        pts = placed_pts(net, ref)
        if pts:
            means.append((sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)))
    if means:
        return (sum(q[0] for q in means) / len(means), sum(q[1] for q in means) / len(means)), len(means)
    return None, 0


def wirelen(ref, x, y, deg, side):
    tot = 0.0
    for num, px, py, net in P[ref]['padnets']:
        if not net or net in GNDS or net.startswith('unconnected'):
            continue
        pts = placed_pts(net, ref)
        if not pts:
            continue
        ax, ay = x + tr(px, py, deg, side)[0], y + tr(px, py, deg, side)[1]
        if net in RAILS:
            tot += min(math.hypot(ax - qx, ay - qy) for qx, qy in pts)
        else:
            tot += math.hypot(ax - sum(q[0] for q in pts) / len(pts), ay - sum(q[1] for q in pts) / len(pts))
    return tot


def place_best(ref, target, anywhere_first=False):
    sheet, side = P[ref]['sheet'], side_of(ref)
    choice = None
    for deg in (0, 90, 180, 270):
        s = (None if anywhere_first else find_spot(ref, deg, target, sheet, side)) or \
            find_spot(ref, deg, target, sheet, side, anywhere=True)
        if not s:
            continue
        x, y, dist = s
        cost = wirelen(ref, x, y, deg, side) + 0.5 * dist + (0.05 if deg else 0)
        if choice is None or cost < choice[0]:
            choice = (cost, x, y, deg, dist)
    if choice is None:
        raise SystemExit(f'no room for {ref}')
    put(ref, choice[1], choice[2], choice[3], side)
    return choice[4]


PRESEED = [  # power chain J101 (top edge) -> TVS -> ideal diode -> eFuse -> bulk -> SODIMM VDD_IN end; buck; buttons
    ('D101', (125, 16)), ('Q101', (125, 23)), ('U101', (117, 23)), ('U102', (118, 31)),
    ('C107', (129, 31)), ('C108', (129, 37)), ('C109', (112, 82)), ('C110', (112, 89)),
    ('U103', (125, 50)), ('L101', (133, 50)),
    ('SW101', (135, 60)), ('SW102', (135, 68)), ('SW103', (135, 76)),
]
for ref, hint in PRESEED:
    place_best(ref, hint, anywhere_first=True)

unplaced = [r for r in P if r not in pos]
log = []
while unplaced:
    best = None
    for r in unplaced:
        t, n = signal_target(r)
        rail_only = n == 0 and any(net and net in RAILS and net not in GNDS for _, _, _, net in P[r]['padnets'])
        has_anchor = rail_only and any(rr in pos and rr != r and P[rr]['sheet'] == P[r]['sheet']
                                       for _, _, _, net in P[r]['padnets'] if net and net not in GNDS
                                       for rr in net_pads.get(net, []))
        score = n + (1.5 if has_anchor else 0) + 0.002 * len(P[r]['padnets'])
        if best is None or score > best[0]:
            best = (score, r, t, has_anchor)
    _, ref, t, has_anchor = best
    if t is None and has_anchor:
        t = anchor_target(ref)
    if t is None:
        x0, y0, x1, y1 = R.get(P[ref]['sheet'], [(0, 0, W, H)])[0]
        t = ((x0 + x1) / 2, (y0 + y1) / 2)
    log.append((ref, P[ref]['sheet'], round(place_best(ref, t), 1)))
    unplaced.remove(ref)

print('placed', len(pos), '| bottom side:', sorted(r for r, v in pos.items() if v[3] == 'B'))
print('farthest from target:', sorted(log, key=lambda r: -r[2])[:12])
json.dump({'board': [W, H], 'holes': HOLES, 'module': MODULE_TOP, 'card': CARD, 'sodimm': [CX, CY],
           'pos': pos}, open(OUT, 'w'), indent=1)
