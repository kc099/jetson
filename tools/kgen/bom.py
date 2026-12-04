"""Per-sheet BOM workbook with DigiKey India links/stock and Indian-shop alternatives (Rev 0.3)."""
import json
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import design as D
import sheet as S
import sourcing as SRC
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

STOCK_FP = 'C:/Program Files/KiCad/10.0/share/kicad/footprints'
USER_FP = {'antmicro-footprints': 'D:/Footprint/antmicro/antmicro-footprints.pretty',
           'TPS25982': 'D:/Footprint/TPS25982/TPS25982.pretty', 'TPS566231': 'D:/Footprint/TPS566231/TPS566231.pretty'}

PAGES = [('01 Root - SOM', 'Root', None), ('02 Power', 'Power', D.power_sheet), ('03 System', 'System', D.system_sheet),
         ('04 USB', 'USB', D.usb_sheet), ('05 HDMI', 'HDMI', D.hdmi_sheet), ('06 NVMe', 'NVMe', D.nvme_sheet),
         ('07 LAN1 GbE', 'LAN1_GbE', D.lan1_sheet), ('08 LAN2 I210', 'LAN2_I210', D.lan2_sheet),
         ('09 ESP32', 'ESP32', D.esp32_sheet), ('10 Industrial IO', 'IndustrialIO', D.io_sheet)]
CHECK_DATE = '28 Nov 2026'


def pads(fp):
    lib, name = fp.split(':', 1)
    path = f'{USER_FP.get(lib, STOCK_FP + "/" + lib + ".pretty")}/{name}.kicad_mod'
    if not os.path.exists(path):
        return None
    names = set(m.group(1) or m.group(2) for m in re.finditer(r'\(pad (?:"([^"]*)"|([^\s"()]+))', open(path, encoding='utf-8').read()))
    names.discard('')
    names.discard(None)
    return len(names)


def collect():
    pages = OrderedDict()
    for tab, name, fn in PAGES:
        if fn is None:
            parts = D.root_parts()
        else:
            sh = S.Sheet('x', 'x')
            fn(sh)
            parts = [p for b in sh.blocks for p in b.parts]
        merged = OrderedDict()
        for p in parts:
            if p.ref.startswith('#') or p.ref.startswith('TP'):
                continue
            merged.setdefault(p.ref, p)
        tps = sorted({p.ref for p in parts if p.ref.startswith('TP')})
        pages[tab] = (name, list(merged.values()), tps)
    return pages


# ----------------------------------------------------------------------------- India alternatives
def load_india():
    """Exact-part matches found in stock on Indian shops (scripted search of Evelta, Sharvi, Quartz, Robocraze, ThinkRobotics)."""
    hits = {}
    for f in ('india.json', 'india2.json'):
        p = os.path.join(HERE, f)
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding='utf-8')).items():
                hits.setdefault(k, []).extend(v)
    return hits


def norm(s):
    return re.sub(r'[^A-Z0-9]', '', s.upper())


# MPN -> (india.json key(s), token that must appear in the shop's product title/SKU)
INDIA_TOK = {
    'ESP32-WROOM-32E-N4': (['ESP32-WROOM-32E-N4'], ['ESP32WROOM32EN4', 'ESP32WROOM32EWIFIBLEMODULE4MB']),
    'TLP291-4(GB-TP,E)': (['TLP291-4'], ['TLP2914']),
    'USB2514BI-AEZG': (['USB2514B', 'USB2514BI-AEZG'], ['USB2514BIAEZG']),
    'TPD4E05U06QDQARQ1': (['TPD4E05U06'], ['TPD4E05U06DQA', 'TPD4E05U06QDQA']),
    'RB521S30T5G': (['RB521S30', 'RB521S30T5G'], ['RB521S30']),
    'SMBJ5.0A': (['SMBJ5.0A'], ['SMBJ50A']),
    'SS16': (['SS16'], ['SS16']),
    'AP2112K-3.3TRG1': (['AP2112K-3.3', 'AP2112K-3.3TRG1'], ['AP2112K33']),
    'AP2127K-1.8TRG1': (['AP2127K-1.8'], ['AP2127K18']),
    'SN74LV1T34DBVR': (['SN74LV1T34', 'SN74LV1T34DBVR'], ['LV1T34DBV']),
    'SN74LVC1G07DBVR': (['74LVC1G07', 'SN74LVC1G07DBVR'], ['LVC1G07DBV']),
    'DMG2302U-7': (['DMG2302U', 'DMG2302U-7'], ['DMG2302U']),
    'PCA9306DCUR': (['PCA9306', 'PCA9306DCUR'], ['PCA9306DCU']),
    'SN74LVC2G14DBVT': (['SN74LVC2G14'], ['LVC2G14DBV', '74LVC2G14GV']),
    'SN74LVC1G175DBVT': (['SN74LVC1G175'], ['LVC1G175DBV']),
    'SMBJ33A-TR': (['SMBJ33A', 'SMBJ33A-TR'], ['SMBJ33A']),
    'TPD2EUSB30ADRTR': (['TPD2EUSB30A'], ['TPD2EUSB30ADRT', 'TPD2EUSB30DRT']),
    'ISO1212DBQ': (['ISO1212', 'ISO1212DBQ'], ['ISO1212DBQ']),
    'IHLP2525CZER2R2M01': (['IHLP2525'], ['IHLP2525CZER2R2']),
    'ABM8-24.000MHZ-12-B1U-T': (['ABM8-24.000MHZ-12'], ['ABM824000MHZ12']),
    'ABM8-25.000MHZ-B2-T': (['ABM8-25.000MHZ-B2'], ['ABM825000MHZB2']),
    'TB007-508-02BE': (['TB007-508'], ['TB00750802']),
    'BM02B-SRSS-TB(LF)(SN)': (['BM02B-SRSS'], ['BM02BSRSS']),
    '692122030100': (['692122030100'], ['692122030100']),
    'MDT420M01001': (['MDT420M01001'], ['MDT420M01001']),
    '2920L260/33DR': (['2920L260'], ['2920L26033']),
    '2920L050DR': (['2920L050'], ['2920L050']),
    '9774025243R': (['9774025243R'], ['9774025243']),
    'PREC003SAAN-RC': (['PREC003SAAN'], ['PREC003SAAN']),
    'LTST-C191KGKT': (['LTST-C191KGKT'], ['LTSTC191KGKT']),
    'B540C-13-F': (['B540C'], ['B540C']),
    'TL3342F160QG/TR': (['TL3342'], ['TL3342']),
    '1844252': (['1844252'], ['1844252']), '1844278': (['1844278'], ['1844278']),
    '1840405': (['1840405'], ['1840405']), '1840421': (['1840421'], ['1840421']),
    'JK0654219NL': (['JK0654219NL'], ['JK0654219']), '2309413-1': (['2309413-1'], ['2309413']),
    'WGI210AT S LJXQ': (['I210', 'WGI210IT'], ['WGI210AT', 'I210AT']),
}


def india_for(mpn, hits):
    keys, toks = INDIA_TOK.get(mpn, ([], []))
    out, seen = [], set()
    for k in keys:
        for h in hits.get(k, []):
            t = norm(h['title'])
            if h.get('ok') and any(norm(x) in t for x in toks) and h['url'] not in seen:
                seen.add(h['url'])
                out.append(h)
    return out


# ----------------------------------------------------------------------------- rows
def category(ref, mpn):
    if ref.startswith('J') or ref.startswith('H'):
        return 'Connector' if ref.startswith('J') else 'Mechanical'
    pre = re.match(r'[A-Z]+', ref).group(0)
    return {'U': 'IC', 'Q': 'Transistor', 'D': 'Diode/LED', 'Y': 'Crystal', 'L': 'Inductor/Ferrite', 'FB': 'Inductor/Ferrite',
            'F': 'Fuse', 'SW': 'Switch', 'R': 'Resistor', 'C': 'Capacitor'}.get(pre, 'Other')


ORDER = ['IC', 'Transistor', 'Diode/LED', 'Crystal', 'Inductor/Ferrite', 'Fuse', 'Connector', 'Switch', 'Mechanical',
         'Resistor', 'Capacitor', 'Other']


def refkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def rows_for(parts, extra=()):
    groups = OrderedDict()
    for p in parts:
        mpn = SRC.pick(p)
        g = groups.setdefault(mpn, dict(mpn=mpn, cat=category(p.ref, mpn), fp=p.fp, refs=[], qty=0))
        g['refs'].append(p.ref + (' (DNP)' if p.dnp else ''))
        g['qty'] += 0 if p.dnp else 1
    for mpn, qty, refs in extra:
        g = groups.setdefault(mpn, dict(mpn=mpn, cat='Connector', fp='', refs=[], qty=0))
        g['refs'].append(refs)
        g['qty'] += qty
    rows = list(groups.values())
    for r in rows:
        r['refs'].sort(key=refkey)
        r['pins'] = pads(r['fp']) if r['fp'] else None
    rows.sort(key=lambda r: (ORDER.index(r['cat']), refkey(r['refs'][0])))
    return rows


HDR = ['Category', 'Reference(s)', 'Qty', 'Part number (order this)', 'Manufacturer', 'Description', 'Package', 'Pins',
       'KiCad footprint', f'Stock ({CHECK_DATE})', 'INR @1', 'Line INR (qty x @1)', 'Buy link (DigiKey.in / Mouser.in)',
       'India alternative (in stock)', 'India link', 'Change vs Rev 0.2 / note']
WID = [13, 30, 6, 26, 18, 46, 18, 6, 44, 14, 11, 12, 12, 34, 10, 60]
F = 'Arial'
BLUE = Font(name=F, size=10, color='0563C1', underline='single')
CHG = PatternFill('solid', fgColor='FFF2CC')
GREY = PatternFill('solid', fgColor='F2F2F2')
THIN = Border(bottom=Side(style='hair', color='BFBFBF'))


def write_table(ws, rows, title, hits):
    ws['A1'] = title
    ws['A1'].font = Font(name=F, size=13, bold=True)
    ws['A2'] = ('Yellow = part changed for stock in Rev 0.3. Stock/price read from digikey.in on ' + CHECK_DATE +
                ' (U801 Intel I210: mouser.in). Prices are qty-1 cut tape, ex-GST, before shipping/duty. Re-check stock in the cart before ordering.')
    ws['A2'].font = Font(name=F, size=9, italic=True, color='595959')
    for i, h in enumerate(HDR, 1):
        c = ws.cell(row=3, column=i, value=h)
        c.font = Font(name=F, bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='305496')
        c.alignment = Alignment(vertical='center', wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = WID[i - 1]
    ws.row_dimensions[3].height = 30
    r = 4
    for row in rows:
        mfr, desc, pkg, stock, inr, _, note = SRC.P[row['mpn']]
        ind = india_for(row['mpn'], hits)
        itxt = '; '.join(f"{h['site']}: {h['stock']}" + (f" @ {h['price']}" if h.get('price') else '') for h in ind[:2])
        vals = [row['cat'], ', '.join(row['refs']), row['qty'], row['mpn'], mfr, desc, pkg, row['pins'],
                row['fp'] or '(not on schematic)', stock, inr, None, SRC.site(row['mpn']), itxt, 'open' if ind else None, note]
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=i, value=v)
            c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical='top', wrap_text=i in (2, 6, 9, 14, 16))
            c.border = THIN
        ws.cell(row=r, column=10).number_format = '#,##0'
        ws.cell(row=r, column=11).number_format = '#,##0.00'
        lc = ws.cell(row=r, column=12, value=f'=IF(K{r}="","",C{r}*K{r})')
        lc.number_format = '#,##0.00'
        lc.font = Font(name=F, size=10)
        lk = ws.cell(row=r, column=13)
        lk.hyperlink = SRC.url(row['mpn'])
        lk.font = BLUE
        if ind:
            il = ws.cell(row=r, column=15)
            il.hyperlink = ind[0]['url']
            il.font = BLUE
        if note and not note.startswith('not on schematic'):
            for i in range(1, 17):
                ws.cell(row=r, column=i).fill = CHG
        elif row['cat'] in ('IC', 'Connector'):
            for i in range(1, 10):
                ws.cell(row=r, column=i).fill = GREY
        if stock is not None and stock < 10 * max(row['qty'], 1):
            ws.cell(row=r, column=10).font = Font(name=F, size=10, bold=True, color='C00000')
        r += 1
    t = ws.cell(row=r, column=11, value='Total INR')
    t.font = Font(name=F, size=10, bold=True)
    tot = ws.cell(row=r, column=12, value=f'=SUM(L4:L{r - 1})')
    tot.font = Font(name=F, size=10, bold=True)
    tot.number_format = '#,##0.00'
    ws.cell(row=r + 1, column=11, value='Lines without an INR price are excluded from the total (see link).').font = Font(name=F, size=8, italic=True)
    ws.freeze_panes = 'D4'
    ws.auto_filter.ref = f'A3:{get_column_letter(len(HDR))}{r - 1}'
    return r + 2


CHANGES = [
    ('LAN2 Ethernet controller', 'U801', 'Intel WGI210IT (I210-IT, -40..+85 C)', 'Intel WGI210AT S LJXQ (I210-AT, 0..+70 C) from Mouser India',
     'DigiKey does not sell the I210; at Mouser the I210-IT is on order and the I210-AT is in stock (4,538)',
     'Same die, pinout and footprint - Rev 0.2 LAN2 sheet kept. Only the temperature grade differs; fit WGI210IT S LJXS once in stock if the board must work below 0 C or above 70 C ambient.'),
    ('3.3 V buck inductor', 'L101', 'Coilcraft XAL6030-222MEB', 'Vishay IHLP2525CZER2R2M01', 'Coilcraft XAL6030 not on DigiKey', 'Footprint -> L_Vishay_IHLP-2525'),
    ('Power input terminal', 'J101', 'Phoenix MSTBA 2,5/2-G-5,08 + MSTB plug', 'Same Sky TB007-508-02BE (16 A)', 'Mating plug 1757019 out of stock', 'Footprint -> TerminalBlock_CUI_TB007-508-02 (fixed screw terminal)'),
    ('RTC battery connector', 'J102', 'JST SM02B-SRSS-TB (side entry)', 'JST BM02B-SRSS-TB (top entry)', '0 stock', 'Footprint -> JST_SH_BM02B-SRSS-TB vertical; same SHR-02V-S cable'),
    ('USB3 Type-A camera ports', 'J301, J311', 'Molex 48393-0001', 'Wurth 692122030100', 'Molex part obsolete', 'Footprint -> USB3_A_Receptacle_Wuerth_692122030100'),
    ('M.2 Key M socket', 'J501', 'TE 1-2199230-6', 'Amphenol MDT420M01001', 'TE 0 stock (restock ~11 Dec 2026)', 'Footprint kept (TE). Compare with Amphenol drawing before layout; or wait for TE stock.'),
    ('Field 24 V input PTC', 'F1001', 'PTC 3 A 1812 (>=33 V)', 'Littelfuse 2920L260/33DR (2.6 A, 33 V)', 'No >=30 V 3 A PTC in stock', 'Footprint -> Fuse_2920; hold 2.6 A covers 4 x 0.5 A outputs'),
    ('24 V output PTCs', 'F1011-F1014', 'PTC 0.5 A 1206 (>=30 V)', 'Littelfuse 2920L050DR (0.5 A, 60 V)', 'No >=30 V 0.5 A 1206 PTC in stock', 'Footprint -> Fuse_2920'),
    ('Field reverse-polarity diode', 'D1002', 'SS54 (generic)', 'Diodes B540C-13-F', 'DigiKey SS54 only via marketplace / SMA', 'Same SMC footprint'),
    ('Power-on logic', 'U107, U108', 'SN74LVC2G14DBVR, SN74LVC1G175DBVR', 'SN74LVC2G14DBVT, SN74LVC1G175DBVT', '0 stock (DBVR reels)', 'Same part, small reel - no layout change'),
    ('Schottky (logic/RTC)', 'D102, D103', 'RB521S30T1G', 'RB521S30T5G', '0 stock', 'Same SOD-523'),
    ('USB2 ESD', 'U303, U313, U322', 'TPD2EUSB30DRTR', 'TPD2EUSB30ADRTR', '0 stock', 'Same DRT package/pinout'),
    ('HDMI ESD', 'U401, U402', 'TPD4E05U06DQAR', 'TPD4E05U06QDQARQ1', '0 stock', 'Same DQA package/pinout (Q1 grade)'),
    ('Isolated DI receiver', 'U1001, U1002', 'ISO1212DBQR', 'ISO1212DBQ', 'Reel 0 stock', 'Same part in tube'),
    ('Field TVS', 'D1001', 'Littelfuse SMBJ33A', 'ST SMBJ33A-TR', '0 stock', 'Same SMB'),
    ('Polymer caps', 'C109, C110, C509', '100 uF 6.3 V D-case', 'KEMET T520D107M010ATE018 (10 V)', 'No 6.3 V D-case part found', 'Same footprint'),
    ('Crystals', 'Y331, Y801', 'generic 24 / 25 MHz', 'Abracon ABM8-24.000MHZ-12-B1U-T / ABM8-25.000MHZ-B2-T', 'specific in-stock parts', 'Load caps unchanged (18 pF / 27 pF)'),
    ('Passives', 'various', 'Yageo/Samsung where 0 stock', 'Stackpole / Vishay / Panasonic / Murata / Yageo equivalents', 'Same value/size/tolerance', 'No schematic change'),
]


def main(out):
    pages = collect()
    hits = load_india()
    wb = Workbook()
    ws = wb.active
    ws.title = 'README'
    notes = [
        ('JetsonPLC carrier board - BOM Rev 0.3 (in-stock parts: DigiKey India, Mouser India for the I210, Indian shops)', True, 13),
        (f'Generated from the KiCad schematic data. Stock and INR prices were read from www.digikey.in on {CHECK_DATE} (Intel I210: www.mouser.in).', False, 10),
        ('', False, 10),
        ('How to use', True, 11),
        ('"All parts" = consolidated order list. One tab per schematic page. "Changes" = every substitution made for stock.', False, 10),
        ('Pins = pad count of the KiCad footprint (includes exposed pad / mounting tabs). Package = manufacturer package name.', False, 10),
        ('Buy link: opens the DigiKey.in product (or the exact-part search, which lands on the product page). U801 (Intel I210) links to Mouser.in, because DigiKey does not sell it.', False, 10),
        ('India alternative: same part number found IN STOCK on an Indian shop (Evelta, Sharvi Electronics, Quartz Components, Robocraze, ThinkRobotics).', False, 10),
        ('  robu.in blocks automated access (HTTP 403 / Cloudflare), so it could not be checked - search it manually for the parts you want locally.', False, 10),
        ('  Local hobby shops mostly carry modules and common discretes; high-pin-count ICs (I210, USB2514B, ISO1212, eFuse, SODIMM) are distributor-only.', False, 10),
        ('Line INR = Qty x DigiKey qty-1 price (ex-GST, before shipping/duty). Ordering reels/10+ pieces is cheaper - this is a ceiling, not a quote.', False, 10),
        ('Red stock number = less than 10x the quantity needed; order those first.', False, 10),
        ('', False, 10),
        ('Rules applied', True, 11),
        ('Every IC on the BOM was in stock at DigiKey India on the check date, except U801 (Intel I210-AT), which DigiKey does not sell: buy it from Mouser India (4,538 in stock on the Mouser page, 28 Nov 2026). Parts at 0 stock or obsolete were replaced (yellow rows).', False, 10),
        ('Where a part had to change footprint or circuit, the schematic was updated (see Changes tab) and re-verified: ERC 0, connectivity cross-check 0 errors.', False, 10),
        ('Stock figures were read by an automated page reader; treat them as a snapshot and confirm in the DigiKey cart.', False, 10),
        ('', False, 10),
        ('Not on this BOM', True, 11),
        ('Jetson Orin module, NVMe SSD, heatsink/fan, USB WiFi/BT dongle, RTC coin cell + SH lead, PCB. Test pads (TP101-TP109) are bare pads.', False, 10),
    ]
    for i, (t, b, sz) in enumerate(notes, 1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = Font(name=F, size=sz, bold=b)
    ws.column_dimensions['A'].width = 150

    allrows = OrderedDict()
    for tab, (name, parts, tps) in pages.items():
        extra = [(m, q, ref) for m, q, t, ref in SRC.EXTRA if t == tab]
        rows = rows_for(parts, extra)
        sh = wb.create_sheet(tab)
        end = write_table(sh, rows, f'{tab} - schematic sheet "{name}"', hits)
        if tps:
            sh.cell(row=end, column=1, value=f'Test pads (no part): {", ".join(tps)}').font = Font(name=F, size=10, italic=True)
        for row in rows:
            a = allrows.setdefault(row['mpn'], dict(row, refs=[], qty=0))
            a['refs'] += row['refs']
            a['qty'] += row['qty']
    sh = wb.create_sheet('All parts')
    rows = sorted(allrows.values(), key=lambda r: (ORDER.index(r['cat']), r['mpn']))
    write_table(sh, rows, 'All parts - consolidated order list', hits)
    wb.move_sheet('All parts', offset=-(len(wb.sheetnames) - 2))

    ch = wb.create_sheet('Changes')
    wb.move_sheet('Changes', offset=-(len(wb.sheetnames) - 3))
    ch['A1'] = 'Rev 0.3 substitutions for stock (DigiKey India, ' + CHECK_DATE + ')'
    ch['A1'].font = Font(name=F, size=13, bold=True)
    for i, h in enumerate(['Function', 'Reference(s)', 'Rev 0.2 part', 'Rev 0.3 part', 'Why', 'Schematic / layout impact'], 1):
        c = ch.cell(row=3, column=i, value=h)
        c.font = Font(name=F, bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='305496')
        ch.column_dimensions[get_column_letter(i)].width = [26, 18, 34, 36, 40, 80][i - 1]
    for r, row in enumerate(CHANGES, 4):
        for i, v in enumerate(row, 1):
            c = ch.cell(row=r, column=i, value=v)
            c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical='top', wrap_text=True)
    wb.calculation.fullCalcOnLoad = True
    wb.save(out)
    n = sum(len(v[1]) for v in pages.values())
    print('wrote', out, 'parts', n, 'lines(all)', len(rows), 'india-matched', sum(1 for r in rows if india_for(r['mpn'], hits)))
    return rows


if __name__ == '__main__':
    main(sys.argv[1])
