"""Preview of the two-sided placement: top parts filled, bottom parts dashed outline."""
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

D = json.load(open(sys.argv[1]))
L = json.load(open(sys.argv[2]))
P = D['parts']
W, H = L['board']


def rot_pt(x, y, deg):
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[deg % 360]
    return x * c + y * s, -x * s + y * c


def rbbox(bb, deg, side):
    if side == 'B':
        bb = (bb[0], -bb[3], bb[2], -bb[1])
    pts = [rot_pt(bb[0], bb[1], deg), rot_pt(bb[2], bb[1], deg), rot_pt(bb[0], bb[3], deg), rot_pt(bb[2], bb[3], deg)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


COL = {'/': '#555555', '/Power/': '#d62728', '/System/': '#7f7f7f', '/USB/': '#2ca02c', '/HDMI/': '#9467bd',
       '/NVMe/': '#1f77b4', '/LAN1_GbE/': '#ff7f0e', '/LAN2_I210/': '#e6a100', '/ESP32/': '#17becf',
       '/IndustrialIO/': '#8c564b'}
fig, ax = plt.subplots(figsize=(15, 14))
ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=2, color='k'))
for r in L['module']:
    ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], alpha=0.08, color='b'))
ax.text(L['sodimm'][0], 58, 'Jetson module (top keep-out)', ha='center', color='b', fontsize=11)
c = L['card']
ax.add_patch(Rectangle((c[0], c[1]), c[2] - c[0], c[3] - c[1], fill=False, ls='--', lw=1.5, color='navy'))
ax.text((c[0] + c[2]) / 2, c[3] - 2, 'M.2 2280 SSD (BOTTOM side)', ha='center', color='navy', fontsize=10)
for hx, hy in L['holes']:
    ax.add_patch(Circle((hx, hy), 1.6, fill=False, color='k'))
    ax.add_patch(Circle((hx, hy), 3.0, fill=False, color='k', ls=':'))
for ref, (x, y, deg, side) in L['pos'].items():
    p = P[ref]
    bb = rbbox(p['crt'], deg, side)
    col = COL.get(p['sheet'], 'k')
    if side == 'B':
        ax.add_patch(Rectangle((x + bb[0], y + bb[1]), bb[2] - bb[0], bb[3] - bb[1], fill=False, ls='--', lw=1.0, color=col))
    else:
        ax.add_patch(Rectangle((x + bb[0], y + bb[1]), bb[2] - bb[0], bb[3] - bb[1], alpha=0.35, color=col, lw=0.5))
    big = (bb[2] - bb[0]) * (bb[3] - bb[1]) > 20
    ax.text(x + (bb[0] + bb[2]) / 2, y + (bb[1] + bb[3]) / 2, ref + ('*' if side == 'B' else ''), ha='center',
            va='center', fontsize=7 if big else 3.0)
for s, col in COL.items():
    ax.plot([], [], 's', color=col, label=s.strip('/') or 'root')
ax.plot([], [], ls='--', color='k', label='bottom side (*)')
ax.legend(loc='upper left', bbox_to_anchor=(1.0, 1.0))
ax.set_xlim(-4, W + 4)
ax.set_ylim(H + 4, -30)
ax.set_aspect('equal')
ax.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(sys.argv[3], dpi=100)
print('saved', sys.argv[3])
