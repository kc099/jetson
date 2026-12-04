"""Symbol library access: stock KiCad libs, user libs, and lib_symbols embedded in schematics."""
import copy
import math
import os
import re

from sexpr import Q, find, find1, parse, q, unq

STOCK = r'C:/Program Files/KiCad/10.0/share/kicad/symbols'
_files = {}


def _load(path):
    if path not in _files:
        _files[path] = parse(open(path, encoding='utf-8').read())
    return _files[path]


def _symbols_in(path):
    root = _load(path)
    if root[0] == 'kicad_symbol_lib':
        return {unq(s[1]): s for s in find(root, 'symbol')}
    ls = find1(root, 'lib_symbols') or []
    return {unq(s[1]): s for s in find(ls, 'symbol')}


def _rename_sub(subname, old, new):
    m = re.match(r'^(.*)_(\d+)_(\d+)$', subname)
    return f'{new}_{m.group(2)}_{m.group(3)}'


def _flatten(name, table):
    node = table[name]
    ext = find1(node, 'extends')
    if not ext:
        return copy.deepcopy(node)
    pname = unq(ext[1])
    parent = _flatten(pname, table)
    child_props = {unq(p[1]): p for p in find(node, 'property')}
    child_other = {c[0]: c for c in node[2:] if isinstance(c, list) and c[0] not in ('property', 'extends', 'symbol')}
    out = [node[0], node[1]]
    for item in parent[2:]:
        if isinstance(item, list) and item[0] == 'property' and unq(item[1]) in child_props:
            out.append(copy.deepcopy(child_props.pop(unq(item[1]))))
        elif isinstance(item, list) and item[0] == 'symbol':
            sub = copy.deepcopy(item)
            sub[1] = Q(_rename_sub(unq(item[1]), pname, unq(node[1])))
            out.append(sub)
        elif isinstance(item, list) and item[0] in child_other:
            out.append(copy.deepcopy(child_other.pop(item[0])))
        else:
            out.append(copy.deepcopy(item))
    # remaining child-only properties go before first sub-symbol
    idx = next((i for i, x in enumerate(out) if isinstance(x, list) and x[0] == 'symbol'), len(out))
    for p in list(child_props.values()) + list(child_other.values()):
        out.insert(idx, copy.deepcopy(p))
        idx += 1
    return out


class Pin:
    __slots__ = ('number', 'name', 'etype', 'x', 'y', 'angle', 'length', 'hidden', 'unit')

    def __repr__(self):
        return f'Pin({self.number} {self.name} {self.etype} u{self.unit} @({self.x},{self.y}) a{self.angle})'


class SymDef:
    """A flattened symbol ready for embedding, plus pin/bbox info."""

    def __init__(self, lib_id, node, base_name):
        self.lib_id = lib_id
        self.base = base_name            # name used for sub-symbols
        self.node = node                 # top node, name already = lib_id
        self.power = find1(node, 'power') is not None
        self.props = {unq(p[1]): unq(p[2]) for p in find(node, 'property')}
        self.flags = {k: (find1(node, k) or [k, 'yes'])[1] for k in ('in_bom', 'on_board', 'exclude_from_sim', 'in_pos_files')}
        self.pins = []
        self.units = set()
        self.graphics = {}  # unit -> list of (x,y)
        for sub in find(node, 'symbol'):
            m = re.match(r'^(.*)_(\d+)_(\d+)$', unq(sub[1]))
            unit, style = int(m.group(2)), int(m.group(3))
            if style not in (0, 1):
                continue
            if unit:
                self.units.add(unit)
            pts = self.graphics.setdefault(unit, [])
            for g in sub[2:]:
                if not isinstance(g, list):
                    continue
                if g[0] == 'pin':
                    p = Pin()
                    p.etype = g[1]
                    at = find1(g, 'at')
                    p.x, p.y, p.angle = float(at[1]), float(at[2]), int(float(at[3]))
                    p.length = float(find1(g, 'length')[1])
                    p.name = unq(find1(g, 'name')[1])
                    p.number = unq(find1(g, 'number')[1])
                    h = find1(g, 'hide')
                    p.hidden = ('hide' in g) or (h is not None and h[1] == 'yes')
                    p.unit = unit
                    self.pins.append(p)
                    dx, dy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[p.angle % 360]
                    pts += [(p.x, p.y), (p.x + dx * p.length, p.y + dy * p.length)]
                elif g[0] == 'rectangle':
                    s, e = find1(g, 'start'), find1(g, 'end')
                    pts += [(float(s[1]), float(s[2])), (float(e[1]), float(e[2]))]
                elif g[0] in ('polyline', 'bezier'):
                    for xy in find(find1(g, 'pts'), 'xy'):
                        pts.append((float(xy[1]), float(xy[2])))
                elif g[0] == 'circle':
                    c, r = find1(g, 'center'), float(find1(g, 'radius')[1])
                    pts += [(float(c[1]) - r, float(c[2]) - r), (float(c[1]) + r, float(c[2]) + r)]
                elif g[0] == 'arc':
                    for k in ('start', 'mid', 'end'):
                        v = find1(g, k)
                        pts.append((float(v[1]), float(v[2])))
        if not self.units:
            self.units = {1}

    def unit_pins(self, unit):
        return [p for p in self.pins if p.unit in (0, unit)]

    def bbox(self, unit):
        pts = self.graphics.get(0, []) + self.graphics.get(unit, [])
        xs = [p[0] for p in pts] or [0]
        ys = [p[1] for p in pts] or [0]
        return min(xs), min(ys), max(xs), max(ys)


_defs = {}


def get(lib_id, source=None):
    """lib_id 'Lib:Name'. source: path to .kicad_sym or .kicad_sch (default: stock lib by nickname)."""
    key = (lib_id, source)
    if key in _defs:
        return _defs[key]
    lib, name = lib_id.split(':', 1)
    if source is None:
        source = os.path.join(STOCK, lib + '.kicad_sym')
    table = _symbols_in(source)
    if source.endswith('.kicad_sch'):
        node = copy.deepcopy(table[lib_id])
        base = name
    else:
        node = _flatten(name, table)
        node[1] = Q(lib_id)
        base = name
    d = SymDef(lib_id, node, base)
    _defs[key] = d
    return d
