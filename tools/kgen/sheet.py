"""Netlist-style KiCad schematic sheet builder.

Parts are placed on a grid; every pin is connected with a global label, local label,
power symbol or no-connect flag placed exactly on the pin end.
"""
import re
import uuid as _uuid

import libs
from sexpr import Q, dumps, q, unq

GRID = 1.27
ROOT_UUID = 'f06aec17-21ac-4fbd-82ce-093c06414fda'
PROJECT = 'jetson'

# power nets -> symbol style
GND_STYLE = {'GND': 'power:GND', 'CGND': 'power:Earth', 'FIELD_GND': 'power:GNDD'}
POWER_NETS = {'VDD_5V_IN', 'VDD_5V_RP', 'VDD_5V_SYS', 'VDD_3V3_SYS', 'VDD_3V3_AO', 'VDD_1V8',
              'FIELD_24V', 'FIELD_24V_P'} | set(GND_STYLE)


def U():
    return Q(str(_uuid.uuid4()))


def snap(v):
    return round(round(v / GRID) * GRID, 4)


def rot(x, y, r):
    r %= 360
    if r == 0:
        return x, y
    if r == 90:
        return y, -x
    if r == 180:
        return -x, -y
    return -y, x


def clean(name):
    return re.sub(r'[~{}]', '', name)


ANG_OF = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}


def font(size=1.27, *justify, hide=False):
    eff = ['effects', ['font', ['size', size, size]]]
    if justify:
        eff.append(['justify'] + list(justify))
    return eff


def prop(name, value, x, y, ang=0, hide=False, justify=None, size=1.27):
    node = ['property', q(name), q(value), ['at', x, y, ang]]
    if hide:
        node.append(['hide', 'yes'])
    node += [['show_name', 'no'], ['do_not_autoplace', 'no']]
    node.append(font(size, *justify) if justify else font(size))
    return node


class Part:
    def __init__(self, lib_id, ref, value, conn, unit=1, rot=0, fp=None, src=None, dnp=False,
                 props=None, in_bom=True):
        self.sym = libs.get(lib_id, src)
        self.ref, self.value, self.unit, self.rot = ref, value, unit, rot
        self.fp = fp if fp is not None else self.sym.props.get('Footprint', '')
        self.dnp, self.props, self.in_bom = dnp, props or {}, in_bom
        self.conn_spec = conn
        self.x = self.y = 0.0
        self._resolve()

    # ---------------------------------------------------------------- pins
    def _resolve(self):
        pins = self.sym.unit_pins(self.unit)
        by_num = {p.number: p for p in pins}
        assigned = {}
        for key, net in self.conn_spec.items():
            key = str(key)
            if key in by_num:
                assigned[by_num[key].number] = net
                continue
            hits = [p for p in pins if p.name == key or clean(p.name) == clean(key)]
            if not hits:
                raise KeyError(f'{self.ref}: no pin "{key}" in {self.sym.lib_id} unit {self.unit}')
            for p in hits:
                assigned[p.number] = net
        # stacked/hidden pins at the same location share the visible pin's net
        loc = {}
        for p in pins:
            if p.number in assigned:
                loc.setdefault((p.x, p.y), assigned[p.number])
        missing = []
        for p in pins:
            if p.number in assigned:
                continue
            if (p.x, p.y) in loc:
                assigned[p.number] = None          # covered by stacked pin
            elif p.hidden and p.etype == 'no_connect':
                assigned[p.number] = None
            else:
                missing.append(f'{p.number}:{p.name}')
        if missing:
            raise ValueError(f'{self.ref} ({self.sym.lib_id}) unassigned pins: {missing}')
        self.pins = pins
        self.net_of = assigned

    def pin_geom(self, p):
        """Pin end (relative to symbol origin, screen coords) and outward direction."""
        px, py = rot(p.x, -p.y, self.rot)
        dx, dy = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[p.angle % 360]
        dx, dy = rot(dx, dy, self.rot)
        return px, py, (-dx, -dy)

    def bbox(self):
        x0, y0, x1, y1 = self.sym.bbox(self.unit)
        pts = [rot(x, -y, self.rot) for x, y in ((x0, y0), (x1, y1), (x0, y1), (x1, y0))]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def connections(self):
        """[(x, y, outward, net)] relative to origin, deduplicated by position."""
        seen, out = set(), []
        for p in self.pins:
            net = self.net_of.get(p.number)
            if net is None:
                continue
            px, py, d = self.pin_geom(p)
            k = (round(px, 3), round(py, 3))
            if k in seen:
                continue
            seen.add(k)
            out.append((px, py, d, net))
        return out

    def small(self):
        """Two-pin vertical part: fields go to the right of the body."""
        return len({p.number for p in self.pins}) <= 2 and self.rot in (0, 180)

    def field_pos(self):
        bx0, by0, bx1, by1 = self.bbox()
        if self.small():
            return (bx1 + 1.0, -0.6), (bx1 + 1.0, 1.9)
        return (bx0, by0 - 1.2), (bx0, by1 + 2.4)

    def extent(self):
        """Occupied rectangle (relative to origin) including labels and fields."""
        bx0, by0, bx1, by1 = self.bbox()
        x0, y0, x1, y1 = bx0, by0, bx1, by1
        (rx, ry), (vx, vy) = self.field_pos()
        fw = 1.05 * max(len(self.ref), len(self.value)) + 1.0
        if not self.sym.power:
            x1 = max(x1, rx + fw, vx + fw)
            y0, y1 = min(y0, ry - 1.5), max(y1, vy + 0.5)
        for px, py, d, net in self.connections():
            L = label_len(net)
            ex, ey = px + d[0] * L, py + d[1] * L
            x0, x1 = min(x0, px, ex), max(x1, px, ex)
            y0, y1 = min(y0, py, ey), max(y1, py, ey)
            if net in POWER_NETS and d[0] == 0:        # power symbol: horizontal value text
                hw = 0.55 * len(net) + 0.8
                x0, x1 = min(x0, px - hw), max(x1, px + hw)
        return x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0


def label_len(net):
    if net == 'NC':
        return 1.5
    if net in POWER_NETS:
        return 1.1 * len(net) + 3.5
    name = net[1:] if net.startswith('~') else net
    return 1.1 * len(name) + (1.0 if net.startswith('~') else 3.5)


class Block:
    def __init__(self, title, parts, width=170.0):
        self.title, self.parts, self.width = title, parts, width


class Sheet:
    def __init__(self, fname, title, paper='A2', sheet_uuid=None, file_uuid=None, page_w=None):
        self.fname, self.title, self.paper = fname, title, paper
        self.sheet_uuid = sheet_uuid               # uuid of the sheet symbol in the root (None = root)
        self.file_uuid = file_uuid or str(_uuid.uuid4())
        self.blocks, self.items, self.texts = [], [], []
        self.extra_parts = []
        self.pwr_n = 0
        self.pwr_base = 0
        self.W, self.H = self.SIZES.get(paper, (594, 420))
        self.sheets = []                           # root only: (name, file, uuid, page)

    @property
    def path(self):
        return '/' + ROOT_UUID + ('/' + self.sheet_uuid if self.sheet_uuid else '')

    def block(self, title, parts, width=170.0):
        self.blocks.append(Block(title, parts, width))

    def note(self, text, x, y, size=1.5):
        self.texts.append((text, x, y, size))

    # ------------------------------------------------------------ layout
    SIZES = {'A4': (297, 210), 'A3': (420, 297), 'A2': (594, 420), 'A1': (841, 594), 'A0': (1189, 841)}

    def layout(self, x_start=15.0, y_start=20.0, gap=8.0):
        papers = [self.paper] if self.paper != 'auto' else ['A3', 'A2', 'A1', 'A0']
        last = None
        for pp in papers:
            self.W, self.H = self.SIZES[pp]
            try:
                self._layout(x_start, y_start, gap)
                self.paper = pp
                return
            except ValueError as e:
                last = e
        raise last

    def _layout(self, x_start, y_start, gap):
        self.texts = [t for t in self.texts if not getattr(t, 'auto', False)]
        titles = []
        col_x, y = x_start, y_start
        col_w = 0.0
        ymax = self.H - 15
        for blk in self.blocks:
            width = min(blk.width, self.W - 2 * x_start)
            rows, row, rw = [], [], 0.0
            for p in blk.parts:
                ex = p.extent()
                w = ex[2] - ex[0]
                if row and rw + w > width:
                    rows.append(row)
                    row, rw = [], 0.0
                row.append((p, ex))
                rw += w + 1.5
            if row:
                rows.append(row)
            bh = sum(max(e[3] - e[1] for _, e in r) for r in rows) + 7.0 + 1.5 * len(rows)
            bw = max(max(sum(e[2] - e[0] + 1.5 for _, e in r) for r in rows), 3.0 + 2.0 * len(blk.title))
            if y + bh > ymax and y > y_start:
                col_x += col_w + gap
                y, col_w = y_start, 0.0
            if y + bh > ymax or col_x + bw > self.W - 10:
                raise ValueError(f'{self.fname}: does not fit on {self.W}x{self.H}')
            # keep clear of the title block (bottom-right ~180 x 45 mm)
            if col_x + bw > self.W - 190 and y + bh > self.H - 50:
                col_x += col_w + gap
                y, col_w = y_start, 0.0
                if col_x + bw > self.W - 10:
                    raise ValueError(f'{self.fname}: does not fit on {self.W}x{self.H}')
            titles.append((blk.title, col_x, y + 3.0, 2.0))
            cy = y + 7.0
            for r in rows:
                rh = max(e[3] - e[1] for _, e in r)
                cx = col_x
                for p, e in r:
                    p.x = snap(cx - e[0])
                    p.y = snap(cy - e[1])
                    cx += (e[2] - e[0]) + 1.5
                cy += rh + 1.5
            y = cy + gap
            col_w = max(col_w, bw)
        self.texts = [t for t in self.texts if t not in getattr(self, '_titles', [])] + titles
        self._titles = titles

    # ------------------------------------------------------------ emit
    def _symbol_node(self, p):
        s = p.sym
        node = ['symbol', ['lib_id', Q(s.lib_id)], ['at', p.x, p.y, p.rot], ['unit', p.unit],
                ['body_style', 1], ['exclude_from_sim', 'no'], ['in_bom', 'yes' if p.in_bom else 'no'],
                ['on_board', 'yes'], ['in_pos_files', 'yes'], ['dnp', 'yes' if p.dnp else 'no'], ['uuid', U()]]
        bx0, by0, bx1, by1 = p.bbox()
        if s.power:
            fx, fy = self._lib_field_pos(p, 'Value')
            node.append(prop('Reference', p.ref, p.x, p.y, hide=True))
            node.append(prop('Value', p.value, fx, fy))
        else:
            (rx, ry), (vx, vy) = p.field_pos()
            fa = 90 if p.rot in (90, 270) else 0
            node.append(prop('Reference', p.ref, round(p.x + rx, 3), round(p.y + ry, 3), fa, justify=['left']))
            node.append(prop('Value', p.value, round(p.x + vx, 3), round(p.y + vy, 3), fa, justify=['left']))
        node.append(prop('Footprint', p.fp, p.x, p.y, hide=True))
        node.append(prop('Datasheet', s.props.get('Datasheet', ''), p.x, p.y, hide=True))
        node.append(prop('Description', s.props.get('Description', ''), p.x, p.y, hide=True))
        for k, v in p.props.items():
            node.append(prop(k, v, p.x, p.y, hide=True))
        for num in dict.fromkeys(pp.number for pp in p.pins):
            node.append(['pin', q(num), ['uuid', U()]])
        node.append(['instances', ['project', Q(PROJECT), ['path', Q(self.path), ['reference', q(p.ref)], ['unit', p.unit]]]])
        return node

    def _lib_field_pos(self, p, name):
        from sexpr import find
        for f in find(p.sym.node, 'property'):
            if unq(f[1]) == name:
                at = [x for x in f if isinstance(x, list) and x[0] == 'at'][0]
                fx, fy = rot(float(at[1]), -float(at[2]), p.rot)
                return round(p.x + fx, 3), round(p.y + fy, 3)
        return p.x, p.y

    def _power_part(self, net, x, y, d):
        if net in GND_STYLE:
            lib, base = GND_STYLE[net], (0, 1)
        else:
            lib, base = 'power:VCC', (0, -1)
        r = next(a for a in (0, 90, 180, 270) if rot(*base, a) == d)
        self.pwr_n += 1
        pp = Part(lib, f'#PWR{self.pwr_base + self.pwr_n:05d}', net, {'1': net}, rot=r, in_bom=False)
        pp.x, pp.y = x, y
        return pp

    def emit(self, root_extra=None):
        used = {}
        body = []
        all_parts = [p for b in self.blocks for p in b.parts] + self.extra_parts
        pwr_parts = []
        for p in all_parts:
            for px, py, d, net in p.connections():
                ax, ay = round(p.x + px, 4), round(p.y + py, 4)
                ang = ANG_OF[(round(d[0]), round(d[1]))]
                if net == 'NC':
                    body.append(['no_connect', ['at', ax, ay], ['uuid', U()]])
                elif net in POWER_NETS and (d == (0, -1) or d == (0, 1)):
                    pwr_parts.append(self._power_part(net, ax, ay, d))
                elif net in POWER_NETS:
                    # side pins on supply rails: global label with the rail name (merges with power symbol net)
                    j = ['left'] if ang in (0, 90) else ['right']
                    body.append(['global_label', q(net), ['shape', 'input'], ['at', ax, ay, ang],
                                 ['fields_autoplaced', 'yes'], font(1.27, *j), ['uuid', U()],
                                 ['property', Q('Intersheetrefs'), Q('${INTERSHEET_REFS}'), ['at', ax, ay, 0],
                                  ['hide', 'yes'], ['show_name', 'no'], ['do_not_autoplace', 'no'], font(1.27, *j)]])
                elif net.startswith('~'):
                    j = ['left', 'bottom'] if ang in (0, 90) else ['right', 'bottom']
                    body.append(['label', q(net[1:]), ['at', ax, ay, ang], font(1.27, *j), ['uuid', U()]])
                else:
                    j = ['left'] if ang in (0, 90) else ['right']
                    body.append(['global_label', q(net), ['shape', 'passive'], ['at', ax, ay, ang],
                                 ['fields_autoplaced', 'yes'], font(1.27, *j), ['uuid', U()],
                                 ['property', Q('Intersheetrefs'), Q('${INTERSHEET_REFS}'), ['at', ax, ay, 0],
                                  ['hide', 'yes'], ['show_name', 'no'], ['do_not_autoplace', 'no'], font(1.27, *j)]])
        for p in all_parts + pwr_parts:
            used[p.sym.lib_id] = p.sym
            body.insert(0, self._symbol_node(p))
        for text, x, y, size in self.texts:
            body.append(['text', q(text), ['exclude_from_sim', 'no'], ['at', round(x, 3), round(y, 3), 0],
                         font(size, 'left', 'bottom'), ['uuid', U()]])
        doc = ['kicad_sch', ['version', 20260306], ['generator', Q('eeschema')], ['generator_version', Q('10.0')],
               ['uuid', Q(self.file_uuid)], ['paper', Q(self.paper)],
               ['title_block', ['title', q(self.title)], ['date', Q('2026-11-28')], ['rev', Q('0.3')],
                ['company', Q('Roboworks Automation')],
                ['comment', 1, Q('Generated from design spec Rev 0.3 - netlist-style sheet (labels at pins)')]],
               ['lib_symbols'] + [s.node for s in sorted(used.values(), key=lambda s: s.lib_id)]]
        doc += body
        if root_extra:
            doc += root_extra
        doc.append(['embedded_fonts', 'no'])
        return dumps(doc) + '\n'

    def write(self, path, root_extra=None):
        txt = self.emit(root_extra)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt)
        return path


def sheet_block(name, fname, sh_uuid, page, x, y, w=40.0, h=25.0):
    return ['sheet', ['at', x, y], ['size', w, h], ['exclude_from_sim', 'no'], ['in_bom', 'yes'],
            ['on_board', 'yes'], ['dnp', 'no'], ['fields_autoplaced', 'yes'],
            ['stroke', ['width', 0.1524], ['type', 'solid']], ['fill', ['color', 0, 0, 0, 0]],
            ['uuid', Q(sh_uuid)],
            prop('Sheetname', name, x, round(y - 0.7, 3), justify=['left', 'bottom']),
            prop('Sheetfile', fname, x, round(y + h + 0.6, 3), justify=['left', 'top']),
            ['instances', ['project', Q(PROJECT), ['path', Q('/' + ROOT_UUID), ['page', q(str(page))]]]]]
