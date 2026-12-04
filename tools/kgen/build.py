"""Build all sheets into a staging dir, export netlist with kicad-cli and verify connectivity."""
import sys; sys.stdout.reconfigure(encoding="utf-8")
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import design as D
import sheet as S
from sexpr import find, find1, parse, unq

PROJ = r'D:/PCB/jetson'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out')
KCLI = r'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'

# existing sheet-symbol uuids (keep instance paths stable)
root_old = parse(open(os.path.join(PROJ, 'jetson.kicad_sch'), encoding='utf-8').read())
old = {}
for sh in find(root_old, 'sheet'):
    props = {unq(p[1]): unq(p[2]) for p in find(sh, 'property')}
    old[props['Sheetfile']] = unq(find1(sh, 'uuid')[1])
ROOT_FILE_UUID = unq(find1(root_old, 'uuid')[1])


ALIAS = {'LAN2_I210.kicad_sch': 'LAN2_LAN7430.kicad_sch'}  # keep the sheet UUID from the Rev 0.3 LAN7430 install
for _new, _old in ALIAS.items():
    if _new not in old and _old in old:
        old[_new] = old[_old]


def file_uuid(fname):
    p = os.path.join(PROJ, fname)
    if not os.path.exists(p) and fname in ALIAS:
        p = os.path.join(PROJ, ALIAS[fname])
    if os.path.exists(p):
        return unq(find1(parse(open(p, encoding='utf-8').read()), 'uuid')[1])
    return None


import uuid as _u
SHEETS = [  # name, file, builder, paper, page, title
    ('Power', 'Power.kicad_sch', D.power_sheet, 'auto', 3, 'Power input, protection, regulators, power-on control'),
    ('System', 'System.kicad_sch', D.system_sheet, 'auto', 4, 'Fan, debug UART, SUSCLK buffer, shared pull-ups'),
    ('USB', 'USB3.1.kicad_sch', D.usb_sheet, 'auto', 5, 'USB3 camera ports, recovery mux, USB2 hub and ports'),
    ('HDMI', 'HDMI.kicad_sch', D.hdmi_sheet, 'auto', 6, 'HDMI output'),
    ('NVMe', 'NVMe.kicad_sch', D.nvme_sheet, 'auto', 7, 'M.2 Key M NVMe'),
    ('LAN1_GbE', 'Gbe.kicad_sch', D.lan1_sheet, 'auto', 8, 'LAN1 - on-module GbE'),
    ('LAN2_I210', 'LAN2_I210.kicad_sch', D.lan2_sheet, 'auto', 9, 'LAN2 - Intel I210-AT on PCIE2'),
    ('ESP32', 'esp32wroom.kicad_sch', D.esp32_sheet, 'auto', 10, 'ESP32 co-processor'),
    ('IndustrialIO', 'IndustrialIO.kicad_sch', D.io_sheet, 'auto', 11, 'Isolated 24V I/O and camera triggers'),
]


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(PROJ, 'jetson.kicad_pro'), OUT)
    built = []
    sheet_syms = []
    for i, (name, fname, fn, paper, page, title) in enumerate(SHEETS):
        su = old.get(fname) or str(_u.uuid4())
        sh = S.Sheet(fname, f'JetsonPLC - {title}', paper=paper, sheet_uuid=su, file_uuid=file_uuid(fname))
        sh.pwr_base = page * 1000
        fn(sh)
        sh.layout()
        sh.write(os.path.join(OUT, fname))
        built.append((name, sh))
        sheet_syms.append((name, fname, su, page))
    # block diagram page (embedded PNG)
    import base64, uuid as _uu
    png = base64.b64encode(open(os.path.join(HERE, '..', 'bd_kicad.png'), 'rb').read()).decode()
    chunks = [S.Q(png[i:i + 76]) for i in range(0, len(png), 76)]
    bfile = 'BlockDiagram.kicad_sch'
    bsu = old.get(bfile) or 'b10cd1a6-0000-4000-8000-000000000002'
    bfu = file_uuid(bfile) or str(_uu.uuid4())
    bdoc = ['kicad_sch', ['version', 20260306], ['generator', S.Q('eeschema')], ['generator_version', S.Q('10.0')],
            ['uuid', S.Q(bfu)], ['paper', S.Q('A3')],
            ['title_block', ['title', S.Q('JetsonPLC - Top-level block diagram')], ['date', S.Q('2026-11-28')], ['rev', S.Q('0.3')],
             ['company', S.Q('Roboworks Automation')], ['comment', 1, S.Q('Source: docs/JetsonPLC_block_diagram.svg')]],
            ['lib_symbols'], ['image', ['at', 210.0, 136.0], ['scale', 1], ['uuid', S.Q(str(_uu.uuid4()))], ['data'] + chunks],
            ['embedded_fonts', 'no']]
    from sexpr import dumps as _dumps
    open(os.path.join(OUT, bfile), 'w', encoding='utf-8', newline=chr(10)).write(_dumps(bdoc) + chr(10))
    sheet_syms.insert(0, ('BlockDiagram', bfile, bsu, 2))
    # root
    root = S.Sheet('jetson.kicad_sch', 'JetsonPLC - Jetson Orin SODIMM', paper='A2', file_uuid=ROOT_FILE_UUID)
    root.pwr_base = 1000
    parts = D.root_parts()
    root.block('J1 - JETSON ORIN NANO / NX 260-PIN SODIMM (TE 2309413-1). All pins labelled; unused = no-connect', parts, width=470)
    root.layout()
    xs = max(p.x + p.extent()[2] for p in parts) + 25
    blocks = []
    for k, (name, fname, su, page) in enumerate(sheet_syms):
        blocks.append(S.sheet_block(name, fname, su, page, round(S.snap(xs), 2), round(S.snap(25 + k * 35), 2), 45.72, 25.4))
    root.note('Spec: roboworks_carrier_board_design.md Rev 0.3. SODIMM/M.2 symbols+footprints: antmicro (Apache-2.0).', 15, root.H - 10, 2.0)
    extra = blocks + [['sheet_instances', ['path', S.Q('/'), ['page', S.Q('1')]]]]
    root.write(os.path.join(OUT, 'jetson.kicad_sch'), root_extra=extra)
    built.append(('', root))
    return built


def netlist():
    net = os.path.join(OUT, 'jetson.net')
    r = subprocess.run([KCLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net, os.path.join(OUT, 'jetson.kicad_sch')],
                       capture_output=True, text=True)
    if not os.path.exists(net):
        print(r.stdout, r.stderr)
        raise SystemExit('netlist export failed')
    root = parse(open(net, encoding='utf-8').read())
    pins = {}
    for n in find(find1(root, 'nets'), 'net'):
        name = unq(find1(n, 'name')[1])
        for nd in find(n, 'node'):
            pins[(unq(find1(nd, 'ref')[1]), unq(find1(nd, 'pin')[1]))] = name
    return pins


def expand(num):
    m = re.fullmatch(r'\[(.*)\]', num)
    return m.group(1).split(',') if m else [num]


def verify(built, pins):
    errors, checked = [], 0
    refs = {}
    for sname, sh in built:
        for p in [x for b in sh.blocks for x in b.parts if not x.ref.startswith("#")]:
            key = (p.ref, p.unit)
            if key in refs and refs[key] != sname:
                errors.append(f'duplicate ref {p.ref} unit {p.unit} in {sname} and {refs[key]}')
            refs[key] = sname
            for pin in p.pins:
                net = p.net_of.get(pin.number)
                if net is None:
                    continue
                for num in expand(pin.number):
                    got = pins.get((p.ref, num))
                    if net == 'NC':
                        ok = got is None or got.startswith('unconnected-')
                    elif net.startswith('~'):
                        want = (f'/{sname}/' if sname else '/') + net[1:]
                        ok = got == want
                    else:
                        ok = got == net
                    checked += 1
                    if not ok:
                        errors.append(f'{sname}:{p.ref}.{num} ({pin.name}) expected {net} got {got}')
    return checked, errors


if __name__ == '__main__':
    built = build()
    pins = netlist()
    checked, errors = verify(built, pins)
    print(f'checked {checked} pin connections, {len(errors)} errors')
    for e in errors[:60]:
        print('  ', e)
