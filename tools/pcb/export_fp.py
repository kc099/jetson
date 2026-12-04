"""(KiCad python) Export per-part footprint geometry for the placer: courtyard/fab bbox and pads at rot 0."""
import json
import math
import sys

import pcbnew
from fpinfo import read_netlist, load_fp, crt_bbox

net_path, out_path = sys.argv[1], sys.argv[2]
comps, nets = read_netlist(net_path)
pin_net = {}
for n, nodes in nets.items():
    for ref, pin in nodes:
        pin_net[(ref, pin)] = n

# --- verify KiCad rotation convention on one footprint
t = load_fp('Resistor_SMD:R_0402_1005Metric')
t.SetPosition(pcbnew.VECTOR2I(0, 0))
p1 = [p for p in t.Pads() if p.GetNumber() == '1'][0]
x0, y0 = pcbnew.ToMM(p1.GetPosition().x), pcbnew.ToMM(p1.GetPosition().y)
t.SetOrientationDegrees(90)
x1, y1 = pcbnew.ToMM(p1.GetPosition().x), pcbnew.ToMM(p1.GetPosition().y)
th = math.radians(90)
pred = (x0 * math.cos(th) + y0 * math.sin(th), -x0 * math.sin(th) + y0 * math.cos(th))
assert abs(pred[0] - x1) < 1e-3 and abs(pred[1] - y1) < 1e-3, ((x0, y0), (x1, y1), pred)
print('rotation convention ok: local (x,y) -> (x cos + y sin, -x sin + y cos)')


def ext(items):
    xs, ys = [], []
    for it in items:
        bb = it.GetBoundingBox()
        xs += [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())]
        ys += [pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())]
    return [min(xs), min(ys), max(xs), max(ys)] if xs else None


cache = {}
parts = {}
for c in comps:
    fpid = c['fp']
    if fpid not in cache:
        fp = load_fp(fpid)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        pads = [(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x), 3), round(pcbnew.ToMM(p.GetPosition().y), 3),
                 p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)) for p in fp.Pads()]
        fab = ext([g for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and not isinstance(g, pcbnew.PCB_TEXT)])
        cache[fpid] = {'crt': list(crt_bbox(fp)), 'fab': fab, 'pads': pads,
                       'tht': any(p[3] for p in pads)}
    d = dict(cache[fpid])
    d.update(ref=c['ref'], value=c['value'], fp=fpid, sheet=c['sheet'],
             padnets=[[num, x, y, pin_net.get((c['ref'], num))] for num, x, y, _ in d['pads']])
    del d['pads']
    parts[c['ref']] = d
json.dump({'parts': parts, 'nets': {n: v for n, v in nets.items()}}, open(out_path, 'w'), indent=0)
print('exported', len(parts), 'parts,', len(nets), 'nets')
