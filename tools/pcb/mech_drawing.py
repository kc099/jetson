"""Dimensioned mechanical drawing of the JetsonPLC carrier for enclosure design (top view + height notes)."""
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

P = json.load(open(sys.argv[1]))['parts']
L = json.load(open(sys.argv[2]))
HT = json.load(open(sys.argv[3]))['parts']
out_pdf, out_png = sys.argv[4], sys.argv[5]
W, H = L['board']
CX, CY = L['sodimm']


def rot_pt(x, y, deg):
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[deg % 360]
    return x * c + y * s, -x * s + y * c


def body(ref):
    x, y, d, s = L['pos'][ref]
    bb = P[ref]['fab'] or P[ref]['crt']
    if s == 'B':
        bb = (bb[0], -bb[3], bb[2], -bb[1])
    pts = [rot_pt(bb[0], bb[1], d), rot_pt(bb[2], bb[1], d), rot_pt(bb[0], bb[3], d), rot_pt(bb[2], bb[3], d)]
    return (x + min(p[0] for p in pts), y + min(p[1] for p in pts), x + max(p[0] for p in pts), y + max(p[1] for p in pts))


# heights above PCB top (mm): measured from KiCad 3D models, else datasheet (~ = approximate, verify)
HEIGHT = {r: f"{v['above_top']:.1f}" for r, v in HT.items()}
HEIGHT.update({'J311': '~7', 'J301': '~7', 'J341': '~16', 'J321': '~3', 'J101': '~12', 'J801': '13.9', 'J701': '13.9'})
EDGE = [('J801', 'LAN2 RJ45'), ('J311', 'USB3 CAM2'), ('J401', 'HDMI'), ('J321', 'Micro-B (recovery)'),
        ('J341', '2x USB2'), ('J301', 'USB3 CAM1'), ('J701', 'LAN1 RJ45'),
        ('J1001', '24V + DI plug (6p 3.5)'), ('J1002', 'DO + TRIG plug (8p 3.5)'), ('J101', '5V 10A screw term.')]

fig = plt.figure(figsize=(16.5, 11.7))     # A3 landscape
ax = fig.add_axes([0.04, 0.06, 0.62, 0.9])
ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle='round,pad=0,rounding_size=2', fill=False, lw=2))
# module + SODIMM + SSD
ax.add_patch(Rectangle((CX - 34.8, CY - 39), 69.6, 45, fill=True, alpha=0.07, color='b', ls='--'))
ax.text(CX, CY - 27, 'Jetson Orin module 69.6 x 45 (above board)\nmodule PCB 6.5 mm above PCB top; SODIMM socket 9.2 mm',
        ha='center', fontsize=8, color='b')
c = L['card']
ax.add_patch(Rectangle((c[0], c[1]), c[2] - c[0], c[3] - c[1], fill=False, ls=':', lw=1.5, color='navy'))
ax.text((c[0] + c[2]) / 2 + 6, c[3] - 3, 'M.2 2280 SSD - BOTTOM side (lowest point ~4.8 mm below PCB)', ha='center', fontsize=7.5, color='navy')
for ref in ('J1', 'J501'):
    b = body(ref)
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, lw=0.8, color='gray', ls='-' if ref == 'J1' else ':'))
# mounting holes
for i, (hx, hy) in enumerate(L['holes'], 1):
    ax.add_patch(Circle((hx, hy), 1.6, fill=False, lw=1.5))
    ax.add_patch(Circle((hx, hy), 3.0, fill=False, lw=0.6, ls=':'))
    ax.text(hx + (4 if hx < W / 2 else -4), hy + (1.5 if hy < H / 2 else -2.5), f'MH{i} M3 ({hx:g}, {hy:g})', fontsize=7.5,
            ha='left' if hx < W / 2 else 'right', va='top' if hy < H / 2 else 'bottom')
for ref in ('H201', 'H202'):
    x, y = L['pos'][ref][:2]
    ax.add_patch(Circle((x, y), 2.6, fill=False, color='b'))
    ax.text(x, y + 5.5, f'{ref} module standoff\nM2.5 x 6.5 ({x:.1f}, {y:.1f})', ha='center', fontsize=7, color='b')
x, y = L['pos']['H501'][:2]
ax.add_patch(Circle((x, y), 2.2, fill=False, color='navy', ls=':'))
ax.text(x, y - 4.5, f'H501 SSD standoff (bottom)\n({x:.1f}, {y:.1f})', ha='center', fontsize=7, color='navy')
# edge connectors
for ref, name in EDGE:
    b = body(ref)
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=True, alpha=0.25, color='tab:orange'))
    cxx = (b[0] + b[2]) / 2
    top = b[1] < 1
    ax.text(cxx, (b[3] + 2.5) if top else (b[1] - 2), f'{ref} {name}\nc={cxx:.1f}  w={b[2] - b[0]:.1f}  h={HEIGHT.get(ref, "?")}',
            ha='center', va='top' if top else 'bottom', fontsize=6.6, rotation=0 if top else 90 if (b[2] - b[0]) < 10 else 0)
# operator items
for ref, label in (('SW101', 'POWER'), ('SW102', 'RESET'), ('SW103', 'RECOVERY'), ('D104', 'PWR LED (green)'),
                   ('D901', 'ESP32 LED (blue)'), ('J202', 'debug UART hdr'), ('J901', 'ESP32 prog hdr'),
                   ('J102', 'RTC batt lead'), ('J201', 'fan hdr')):
    b = body(ref)
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=True, alpha=0.4, color='tab:green'))
    left = (b[0] + b[2]) / 2 > W * 0.72
    dy = {'D901': 4.0, 'J102': -3.0}.get(ref, 0.0)
    ax.text(b[0] - 0.8 if left else b[2] + 0.8, (b[1] + b[3]) / 2 + dy,
            f'{label} ({(b[0] + b[2]) / 2:.1f}, {(b[1] + b[3]) / 2:.1f})',
            fontsize=6.3, va='center', ha='right' if left else 'left')
b = body('U901')
ax.add_patch(Rectangle((b[0] - 15, -1.5), b[2] - b[0] + 30, 9, fill=False, color='m', ls='--', lw=0.8))
ax.text((b[0] + b[2]) / 2, 9.5, 'ESP32 antenna: no metal wall here if Wi-Fi/BT is used', ha='center', fontsize=6.5, color='m')
# dimensions
ax.annotate('', xy=(0, H + 9), xytext=(W, H + 9), arrowprops=dict(arrowstyle='<->'))
ax.text(W / 2, H + 11.5, f'{W:g} mm', ha='center', fontsize=10)
ax.annotate('', xy=(-9, 0), xytext=(-9, H), arrowprops=dict(arrowstyle='<->'))
ax.text(-11, H / 2, f'{H:g} mm', va='center', rotation=90, fontsize=10)
ax.text(1, -4, 'TOP EDGE: field wiring (24 V I/O, 5 V input)', fontsize=9, weight='bold')
ax.text(1, H + 4.5, 'BOTTOM EDGE: data I/O (connector fronts flush with PCB edge)', fontsize=9, weight='bold')
ax.text(0, H + 16, 'Origin (0,0) = PCB top-left corner, x right, y down; corners R2. KiCad page offset (50, 40). c = centre along edge, w = width, h = height above PCB top (mm; ~ = datasheet estimate, verify).',
        fontsize=7.5)
ax.set_xlim(-14, W + 6)
ax.set_ylim(H + 19, -8)
ax.set_aspect('equal')
ax.axis('off')

tx = fig.add_axes([0.68, 0.06, 0.3, 0.9])
tx.axis('off')
spec = [
    ('JetsonPLC carrier - enclosure interface', 12, 'bold'),
    ('Rev 0.3, placement v2, 29 Nov 2026', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('PCB', 10, 'bold'),
    (f'{W:g} x {H:g} mm, corner radius 2 mm, 6-layer, ~1.6-1.7 mm thick', 8.5, 'normal'),
    ('4x M3 mounting holes (3.2 mm, 6 mm pad) - see drawing', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('Below the PCB (bottom side)', 10, 'bold'),
    ('Contents: M.2 2280 SSD on 2.5 mm standoff (card + parts', 8.5, 'normal'),
    ('  ~4.8 mm), 1 tantalum cap 3.2 mm, through-hole leads <= 1.9 mm', 8.5, 'normal'),
    ('Boss / standoff height: MIN 7 mm, RECOMMENDED 10 mm', 8.5, 'normal'),
    ('  (Antmicro Orin baseboard uses 6.5 mm with the same layout;', 8.5, 'normal'),
    ('  10 mm leaves room for an SSD heat-spreader or a 3-5 mm', 8.5, 'normal'),
    ('  thermal pad from the SSD to a metal floor)', 8.5, 'normal'),
    ('Optional support posts under H201/H202 (no fixing; recess for', 8.5, 'normal'),
    ('  the M2.5 screw tip) to carry heatsink weight / vibration', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('Above the PCB (top side)', 10, 'bold'),
    ('Tallest connectors: stacked USB2 ~16, RJ45 13.9-15, terminal ~12', 8.5, 'normal'),
    ('Jetson module: standoffs 6.5 mm, SODIMM socket 9.2 mm', 8.5, 'normal'),
    ('Heatsink + fan: NOT CHOSEN YET. Placeholder: >= 45 mm free', 8.5, 'normal'),
    ('  above the PCB over the module, >= 20 mm elsewhere', 8.5, 'normal'),
    ('Vents: fan inlet/outlet over the module area', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('Walls', 10, 'bold'),
    ('Inner wall 0.5 mm from PCB edge; connector fronts are flush', 8.5, 'normal'),
    ('Cut-outs = connector body + 0.5 mm per side (use vendor STEP)', 8.5, 'normal'),
    ('Top wall: pluggable Phoenix MC 1,5 plugs + 5 V screw terminal', 8.5, 'normal'),
    ('  -> leave plug/wire access; field wiring separate from data', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('Operator access', 10, 'bold'),
    ('Buttons SW101-103 are top-actuated tact switches: lid plungers', 8.5, 'normal'),
    ('LEDs D104 / D901: light pipes. Debug/prog headers, RTC lead,', 8.5, 'normal'),
    ('  fan header: internal access only', 8.5, 'normal'),
    ('', 6, 'normal'),
    ('3D model: docs/JetsonPLC_PCB_3D.step (missing models: SODIMM,', 8.5, 'normal'),
    ('  M.2 socket, USB-A x3, Micro-B, 5V terminal, PTCs, I210;', 8.5, 'normal'),
    ('  add vendor STEPs + NVIDIA module/heatsink STEP in CAD)', 8.5, 'normal'),
]
yy = 1.0
for t, sz, wt in spec:
    tx.text(0, yy, t, fontsize=sz, weight=wt, va='top', transform=tx.transAxes)
    yy -= 0.026 if sz > 7 else 0.012
fig.savefig(out_pdf)
fig.savefig(out_png, dpi=110)
print('saved', out_pdf, out_png)
