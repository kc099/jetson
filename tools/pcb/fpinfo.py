"""Shared helpers: read the KiCad netlist, resolve footprint libraries, load footprints with pcbnew."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kgen'))
from sexpr import parse, find, find1, unq  # noqa: E402

import pcbnew  # noqa: E402

KICAD_FP = 'C:/Program Files/KiCad/10.0/share/kicad/footprints'
GLOBAL_TABLE = 'C:/Users/kccha/AppData/Roaming/kicad/10.0/fp-lib-table'


def lib_table():
    t = open(GLOBAL_TABLE, encoding='utf-8').read()
    libs = {}
    for m in re.finditer(r'\(lib \(name "([^"]+)"\)\s*\(type "[^"]+"\)\s*\(uri "([^"]+)"\)', t):
        uri = m.group(2).replace('${KICAD10_FOOTPRINT_DIR}', KICAD_FP).replace('${KICAD9_FOOTPRINT_DIR}', KICAD_FP)
        libs[m.group(1)] = uri
    return libs


LIBS = lib_table()
_cache = {}


def load_fp(fpid):
    lib, name = fpid.split(':', 1)
    path = LIBS.get(lib) or f'{KICAD_FP}/{lib}.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError(f'cannot load {fpid} from {path}')
    return fp


def read_netlist(path):
    root = parse(open(path, encoding='utf-8').read())
    comps = []
    for c in find(find1(root, 'components'), 'comp'):
        d = {'ref': unq(find1(c, 'ref')[1]), 'value': unq(find1(c, 'value')[1])}
        fp = find1(c, 'footprint')
        d['fp'] = unq(fp[1]) if fp else ''
        sp = find1(c, 'sheetpath')
        d['sheet'] = unq(find1(sp, 'names')[1])
        d['sheet_ts'] = unq(find1(sp, 'tstamps')[1])
        ts = find1(c, 'tstamps')
        d['ts'] = unq(ts[1])
        d['fields'] = {}
        flds = find1(c, 'fields')
        if flds:
            for f in find(flds, 'field'):
                nm = unq(find1(f, 'name')[1])
                d['fields'][nm] = unq(f[2]) if len(f) > 2 else ''
        d['props'] = {unq(find1(p, 'name')[1]): unq(find1(p, 'value')[1]) if find1(p, 'value') else ''
                      for p in find(c, 'property')}
        sf = find1(c, 'sheetfile') if False else None
        comps.append(d)
    nets = {}
    for n in find(find1(root, 'nets'), 'net'):
        name = unq(find1(n, 'name')[1])
        nets[name] = [(unq(find1(nd, 'ref')[1]), unq(find1(nd, 'pin')[1])) for nd in find(n, 'node')]
    return comps, nets


def crt_bbox(fp):
    """Courtyard bbox (mm) of an unplaced footprint at origin, rot 0: (x0, y0, x1, y1). Falls back to body bbox."""
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    try:
        poly = fp.GetCourtyard(pcbnew.F_CrtYd)
        if poly.OutlineCount() == 0:
            poly = fp.GetCourtyard(pcbnew.B_CrtYd)
        if poly.OutlineCount() > 0:
            bb = poly.BBox()
            return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
    except Exception:
        pass
    bb = fp.GetBoundingBox(False)
    return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
