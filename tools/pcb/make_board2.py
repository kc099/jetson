"""(KiCad python) Build jetson.kicad_pcb: keep stackup/setup of the existing board, add every schematic footprint
with nets + schematic links, apply placement.json, draw outline, mounting holes, keepouts and notes."""
import json
import sys

import pcbnew
from fpinfo import read_netlist, load_fp

src_pcb, net_path, place_path, out_pcb = sys.argv[1:5]
OX, OY = 50.0, 40.0   # board top-left on the page (mm)
V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

comps, nets = read_netlist(net_path)
L = json.load(open(place_path))
PARTS = json.load(open(sys.argv[5]))['parts']


def rot_pt(x, y, deg):
    c_, s_ = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[int(deg) % 360]
    return x * c_ + y * s_, -x * s_ + y * c_

LOADED = {c['ref']: load_fp(c['fp']) for c in comps}
HOLE_FPS = [load_fp('MountingHole:MountingHole_3.2mm_M3_Pad_Via') for _ in L['holes']]

# LoadBoard() breaks the SWIG proxies in this KiCad build, so start from an empty board and splice the
# original stackup/setup back in after saving.
board = pcbnew.BOARD()
board.SetCopperLayerCount(6)
# (the original board has no drawings or zones - only the stackup/setup is kept)

W, H = L['board']

netobj = {}
for name in nets:
    ni = pcbnew.NETINFO_ITEM(board, name)
    board.Add(ni)
    netobj[name] = ni
pin_net = {(r, p): n for n, nodes in nets.items() for r, p in nodes}

SKIP_FIELDS = {'Footprint', 'Reference', 'Value'}
for c in comps:
    fp = LOADED[c['ref']]
    lib, name = c['fp'].split(':', 1)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(c['ref'])
    fp.SetValue(c['value'])
    sheet_ts = c['sheet_ts'] if c['sheet_ts'].endswith('/') else c['sheet_ts'] + '/'
    fp.SetPath(pcbnew.KIID_PATH(sheet_ts + c['ts']))
    fp.SetSheetname(c['props'].get('Sheetname', c['sheet'].strip('/')))
    fp.SetSheetfile(c['props'].get('Sheetfile', ''))
    for k, v in c['fields'].items():
        if k in SKIP_FIELDS:
            continue
        f0 = fp.GetField(k) if fp.HasField(k) else None
        if isinstance(f0, pcbnew.PCB_FIELD):
            f0.SetText(v)
        else:
            nf = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k)
            nf.SetText(v)
            nf.SetVisible(False)
            nf.SetLayer(pcbnew.F_Fab)
            fp.Add(nf)
    fp.SetDNP('dnp' in c['props'])
    fp.SetExcludedFromBOM('exclude_from_bom' in c['props'])
    for pad in fp.Pads():
        n = pin_net.get((c['ref'], pad.GetNumber()))
        if n:
            pad.SetNet(netobj[n])
    x, y, rot, side = L['pos'][c['ref']]
    board.Add(fp)
    fp.SetPosition(V(x, y))
    if side == 'B':
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    # sanity: pad positions must match the placer's transform (bottom: rotate(x, -y))
    PL = PARTS[c['ref']]
    for num, px, py, _ in PL['padnets'][:3]:
        ex, ey = rot_pt(px, -py if side == 'B' else py, rot)
        pads = [pp for pp in fp.Pads() if pp.GetNumber() == num]
        hit = any(abs(pcbnew.ToMM(q.GetPosition().x) - OX - (x + ex)) < 0.05 and
                  abs(pcbnew.ToMM(q.GetPosition().y) - OY - (y + ey)) < 0.05 for q in pads)
        if pads and not hit:
            raise SystemExit(f"transform mismatch {c['ref']} pad {num} side {side}")

# ---- mounting holes (board-only, not in schematic)
for i, (hx, hy) in enumerate(L['holes'], 1):
    fp = HOLE_FPS[i - 1]
    fp.SetFPID(pcbnew.LIB_ID('MountingHole', 'MountingHole_3.2mm_M3_Pad_Via'))
    fp.SetReference(f'MH{i}')
    fp.SetValue('M3')
    fp.SetBoardOnly(True)
    fp.SetExcludedFromBOM(True)
    fp.SetExcludedFromPosFiles(True)
    fp.SetPosition(V(hx, hy))
    board.Add(fp)


# ---- outline
def shape_rect(x0, y0, x1, y1, layer, width=0.1, radius=0.0):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(V(x0, y0))
    s.SetEnd(V(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(pcbnew.FromMM(width))
    if radius:
        s.SetCornerRadius(pcbnew.FromMM(radius))
    board.Add(s)


def text(x, y, msg, layer=pcbnew.Cmts_User, size=1.5):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(msg)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    board.Add(t)


shape_rect(0, 0, W, H, pcbnew.Edge_Cuts, 0.1, 2.0)


# ---- keepouts: no footprints under the Jetson module or the M.2 card (tracks/vias/pours still allowed)
def rule_area(name, x0, y0, x1, y1, layer=None):
    layer = layer if layer is not None else (pcbnew.B_Cu if 'BOTTOM' in name else pcbnew.F_Cu)
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowFootprints(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowZoneFills(False)
    z.SetLayer(layer)
    z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(pcbnew.FromMM(OX + px), pcbnew.FromMM(OY + py))
    board.Add(z)


for k, (mx0, my0, mx1, my1) in enumerate(L['module']):
    rule_area(f'KEEPOUT_JETSON_MODULE_{k + 1}', mx0, my0, mx1, my1)
scx, scy = L['sodimm']
shape_rect(scx - 34.8, scy - 39.0, scx + 34.8, scy + 6.0, pcbnew.Cmts_User, 0.2)
text(scx, scy - 22, 'Jetson Orin module 69.6 x 45 above (top keep-out; standoffs H201/H202)', size=1.8)
cx0, cy0, cx1, cy1 = L['card']
z = rule_area('KEEPOUT_M2_CARD_BOTTOM', cx0, cy0, cx1 - 6.5, cy1)
shape_rect(cx0, cy0, cx1, cy1, pcbnew.Cmts_User, 0.2)
text((cx0 + cx1) / 2, cy1 - 3, 'M.2 2280 SSD on BOTTOM side (J501, standoff H501)', size=1.6)
text(W / 2, -4, f'JetsonPLC Rev 0.3 - placement v2. Board {W:g} x {H:g} mm. Top: all parts except M.2 (bottom).', size=2.0)

pcbnew.SaveBoard(out_pcb, board)
nfp, nnet = len(board.GetFootprints()), board.GetNetCount()

import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kgen'))
from sexpr import parse, dumps  # noqa: E402
orig = parse(open(src_pcb, encoding='utf-8').read())
new = parse(open(out_pcb, encoding='utf-8').read())
keep = {n[0]: n for n in orig[1:] if isinstance(n, list) and n[0] in ('general', 'layers', 'setup')}
new[1:] = [keep.get(n[0], n) if isinstance(n, list) else n for n in new[1:]]
open(out_pcb, 'w', encoding='utf-8', newline=chr(10)).write(dumps(new) + chr(10))
print('saved', out_pcb, 'footprints', nfp, 'nets', nnet, '| stackup/setup copied from', os.path.basename(src_pcb))
