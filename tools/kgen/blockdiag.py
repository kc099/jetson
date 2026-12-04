"""Top-level block diagram (SVG) for the JetsonPLC carrier board."""
import sys
from xml.sax.saxutils import escape

W, H = 1800, 1100
C = dict(pwr='#C62828', pcie='#1F4E9A', usb='#2E7D32', eth='#E07B00', disp='#6A1B9A', ctl='#5D5D5D', fld='#8D6E00')
FILL = dict(pwr='#FDECEC', pcie='#E8EEF8', usb='#E8F5E9', eth='#FFF3E0', disp='#F3E5F5', ctl='#F2F2F2', fld='#FFF8E1',
            som='#DDE7F3')
out = []


def box(x, y, w, h, title, lines=(), kind='ctl', dash=False, tsize=15):
    da = ' stroke-dasharray="7 5"' if dash else ''
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{FILL[kind]}" stroke="{C.get(kind, "#33475B")}" '
               f'stroke-width="{2.2 if kind == "som" else 1.6}"{da}/>')
    ty = y + 22
    out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" class="bt" font-size="{tsize}">{escape(title)}</text>')
    for i, l in enumerate(lines):
        out.append(f'<text x="{x + w / 2}" y="{ty + 18 + 16 * i}" text-anchor="middle" class="bs">{escape(l)}</text>')


def _head(p, q, color):
    import math
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a, b = 11, 5
    pts = [(x1, y1), (x1 - a * ux + b * uy, y1 - a * uy - b * ux), (x1 - a * ux - b * uy, y1 - a * uy + b * ux)]
    out.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="{color}"/>')


def line(pts, kind, label=None, lpos=None, anchor='middle', both=False, head=True):
    d = ' '.join(f'{x},{y}' for x, y in pts)
    out.append(f'<polyline points="{d}" fill="none" stroke="{C[kind]}" stroke-width="2.4"/>')
    if head:
        _head(pts[-2], pts[-1], C[kind])
    if both:
        _head(pts[1], pts[0], C[kind])
    if label:
        x, y = lpos
        for i, part in enumerate(label.split('|')):
            out.append(f'<text x="{x}" y="{y + 15 * i}" text-anchor="{anchor}" class="ll" fill="{C[kind]}">{escape(part)}</text>')


def main(path):
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    defs = ['<defs><style>text{font-family:Helvetica,Arial,sans-serif}.bt{font-weight:bold;fill:#1A1A1A}'
            '.bs{font-size:12.5px;fill:#333}.ll{font-size:12.5px;font-weight:bold}</style>']
    for k, c in C.items():
        defs.append(f'<marker id="a_{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                    f'<marker id="s_{k}" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="M10,0 L0,5 L10,10 z" fill="{c}"/></marker>')
    out.append(''.join(defs) + '</defs>')
    out.append(f'<rect width="{W}" height="{H}" fill="white"/>')
    out.append('<text x="40" y="38" font-size="26" font-weight="bold" fill="#1A1A1A">JetsonPLC carrier board — top-level block diagram</text>')
    out.append('<text x="40" y="60" font-size="14" fill="#555">Design spec Rev 0.3 · 28 Nov 2026 · 5 V / 10 A input · '
               '2× GigE Vision + 2× USB3 Vision cameras · ESP32 real-time I/O</text>')

    # ---------------- SOM
    sx, sy, sw, sh = 690, 300, 420, 560
    box(sx, sy, sw, sh, 'NVIDIA Jetson Orin Nano 8GB', ['(upgrade: Orin NX 16GB)', '260-pin SO-DIMM · J1 TE 2309413-1'], 'som', tsize=19)
    inner = ['PCIE0 x4 → NVMe', 'PCIE2 x1 → I210 (LAN2)', 'On-module GbE PHY → LAN1',
             'USB1 + USBSS0 → CAM1', 'USB0 + USBSS1 → CAM2 / recovery', 'USB2 → USB 2.0 hub',
             'DP1 → HDMI', 'UART1 + GPIO → ESP32', 'UART2 → debug · GPIO → fan',
             'POWER_EN · SYS_RESET* · SHUTDOWN_REQ*', 'VDD_IN 5 V (pins 251–260)']
    for i, t in enumerate(inner):
        out.append(f'<text x="{sx + sw / 2}" y="{sy + 120 + 34 * i}" text-anchor="middle" font-size="14" fill="#203040">{escape(t)}</text>')

    # ---------------- power (left)
    box(40, 90, 250, 56, '5 V / 10 A DC input', ['J101 screw terminal 5.08 mm (16 A) · TVS'], 'pwr')
    box(40, 170, 250, 56, 'Reverse-polarity ideal diode', ['LM74700 + CSD17573Q5B'], 'pwr')
    box(40, 250, 250, 70, 'eFuse TPS259823', ['OVLO 7.6 V · ILIM ≈12 A', 'IMON → ESP32 ADC'], 'pwr')
    line([(165, 146), (165, 170)], 'pwr')
    line([(165, 226), (165, 250)], 'pwr')
    line([(165, 320), (165, 336), (330, 336), (330, 560)], 'pwr', head=False)
    out.append(f'<text x="338" y="356" font-size="12.5" font-weight="bold" fill="{C["pwr"]}">VDD_5V_SYS</text>')
    line([(330, 336), (sx, 336)], 'pwr', 'VDD_IN 5 V (≤5 A at 25 W)', (510, 328))
    box(40, 352, 250, 70, '3.3 V buck TPS566231P (6 A)', ['→ VDD_3V3_SYS', 'EN = SYS_RESET*'], 'pwr')
    box(40, 436, 250, 56, '1.8 V LDO AP2127K', ['VDD_1V8 · module-side I/O'], 'pwr')
    box(40, 506, 250, 56, '3.3 V always-on LDO AP2112K', ['ESP32 · power logic · ISO1212'], 'pwr')
    for y in (387, 534):
        line([(330, y), (292, y)], 'pwr')
    line([(165, 422), (165, 436)], 'pwr')
    box(40, 590, 250, 74, 'Power-on logic', ['74LVC1G175 + 74LVC2G14', 'POWER / RESET / RECOVERY'], 'ctl')
    line([(290, 627), (sx, 627)], 'ctl', 'POWER_EN · SYS_RESET*|SHUTDOWN_REQ* · FORCE_RECOVERY*', (490, 604), both=True)
    box(40, 688, 250, 44, 'RTC battery (J102)', [], 'ctl')
    line([(290, 710), (sx, 710)], 'ctl', 'PMIC_BBAT', (490, 702))
    box(40, 752, 250, 44, 'Fan header 5 V (J201)', [], 'ctl')
    line([(sx, 774), (292, 774)], 'ctl', 'GPIO14 PWM / GPIO08 TACH (level-shifted)', (490, 766), both=True)
    box(40, 816, 250, 44, 'Debug UART header 3.3 V (J202)', [], 'ctl', tsize=14)
    line([(sx, 838), (292, 838)], 'ctl', 'UART2 (SN74LVC1T45)', (490, 830), both=True)

    # ---------------- top: PCIe / Ethernet
    box(560, 100, 230, 74, 'M.2 Key M 2280 — NVMe', ['J501 Amphenol MDT420M01001'], 'pcie')
    line([(740, sy), (740, 174)], 'pcie', 'PCIE0 x4 Gen3', (748, 236), anchor='start', both=True)
    line([(610, sy), (610, 174)], 'ctl', 'SUSCLK 32 kHz', (602, 268), anchor='end')
    box(880, 100, 230, 74, 'Intel I210-AT (LAN2)', ['PCIe GbE MAC+PHY'], 'eth')
    line([(995, sy), (995, 174)], 'pcie', 'PCIE2 x1', (1003, 236), anchor='start', both=True)
    box(1200, 100, 230, 74, 'RJ45 LAN2', ['Pulse JK0654219NL MagJack'], 'eth')
    line([(1110, 137), (1200, 137)], 'eth', 'MDI x4', (1155, 129), both=True)

    # ---------------- right: Ethernet LAN1 + USB
    rx = 1340
    box(rx, 230, 230, 56, 'RJ45 LAN1', ['Pulse JK0654219NL MagJack'], 'eth')
    line([(sw + sx, 330), (1230, 330), (1230, 258), (rx, 258)], 'eth', 'GbE MDI x4 (on-module PHY)', (1240, 316), anchor='start', both=True)
    box(rx, 330, 230, 60, 'USB3 Type-A — CAM1', ['VBUS 1.5 A switch · ESD'], 'usb')
    line([(sx + sw, 375), (rx, 375)], 'usb', 'USB1 + USBSS0 · 5 Gb/s direct', (1225, 367), both=True)
    box(rx, 420, 230, 56, 'FSUSB42 USB 2.0 mux', ['VBUS-sensed select'], 'usb')
    line([(sx + sw, 448), (rx, 448)], 'usb', 'USB0 (USB 2.0)', (1225, 440), both=True)
    box(1610, 420, 170, 56, 'Micro-B', ['RECOVERY / flashing'], 'usb', tsize=14)
    line([(rx + 230, 448), (1610, 448)], 'usb', both=True)
    box(rx, 510, 230, 60, 'USB3 Type-A — CAM2', ['VBUS 1.5 A switch · ESD'], 'usb')
    line([(1455, 476), (1455, 510)], 'usb', 'USB0 D+/D−', (1463, 497), anchor='start', both=True)
    line([(sx + sw, 545), (rx, 545)], 'usb', 'USBSS1 · 5 Gb/s direct', (1225, 537), both=True)
    box(rx, 610, 230, 56, 'USB2514B USB 2.0 hub', ['DN3/DN4 disabled'], 'usb')
    line([(sx + sw, 638), (rx, 638)], 'usb', 'USB2 (USB 2.0)', (1225, 630), both=True)
    box(1610, 600, 170, 76, '2× USB 2.0 Type-A', ['keyboard / mouse', 'WiFi-BT dongle'], 'usb', tsize=14)
    line([(rx + 230, 638), (1610, 638)], 'usb', both=True)
    out.append(f'<text x="{rx}" y="710" font-size="12.5" fill="#555">USB3 cameras each get their own Orin root port (no hub).</text>')

    # ---------------- bottom: HDMI, ESP32, field I/O
    box(470, 920, 260, 80, 'HDMI Type-A', ['AC caps · PCA9306 DDC · HPD', '5 V / 3.3 V switches'], 'disp')
    line([(760, sy + sh), (760, 960), (730, 960)], 'disp', 'DP1 (TMDS · DDC · HPD)', (768, 900), anchor='start')
    box(820, 920, 250, 80, 'ESP32-WROOM-32E', ['real-time I/O · camera trigger', 'always-on 3.3 V'], 'ctl')
    line([(990, sy + sh), (990, 920)], 'ctl', 'UART1 + RTS/CTS|EN · BOOT · INT', (998, 884), anchor='start', both=True)
    out.append(f'<rect x="1150" y="880" width="630" height="190" rx="8" fill="{FILL["fld"]}" stroke="{C["fld"]}" stroke-width="1.6" stroke-dasharray="8 5"/>')
    out.append(f'<text x="1165" y="902" font-size="14" font-weight="bold" fill="{C["fld"]}">Isolated 24 V field domain (FIELD_GND)</text>')
    box(1180, 914, 300, 44, '4× DI — 2× ISO1212 (Type 3)', [], 'fld', tsize=14)
    box(1180, 966, 300, 44, '4× DO 0.5 A — TLP291-4 + IRLML2060', [], 'fld', tsize=14)
    box(1180, 1018, 300, 44, '2× camera trigger — opto open-collector', [], 'fld', tsize=13)
    for y in (936, 988, 1040):
        line([(1070, 960), (1110, 960), (1110, y), (1180, y)], 'fld')
    box(1530, 940, 230, 96, 'Field terminals', ['J1001: 24 V in + DI1–4', 'J1002: DO1–4 · TRIG1–2 · 24 V'], 'fld', tsize=14)
    for y in (936, 988, 1040):
        line([(1480, y), (1530, y if y != 1040 else 1020)], 'fld')

    # ---------------- legend
    lx, ly = 40, 920
    out.append(f'<text x="{lx}" y="{ly}" font-size="14" font-weight="bold" fill="#1A1A1A">Legend</text>')
    for i, (k, t) in enumerate([('pwr', 'Power'), ('pcie', 'PCIe'), ('usb', 'USB'), ('eth', 'Ethernet'),
                                ('disp', 'Display'), ('ctl', 'Control / UART / GPIO'), ('fld', 'Isolated 24 V I/O')]):
        y = ly + 22 + 21 * i
        out.append(f'<line x1="{lx}" y1="{y - 4}" x2="{lx + 34}" y2="{y - 4}" stroke="{C[k]}" stroke-width="3"/>')
        out.append(f'<text x="{lx + 44}" y="{y}" font-size="13" fill="#333">{t}</text>')
    out.append('<text x="200" y="1086" font-size="12" fill="#777">Not fitted: M.2 Key E (WiFi/BT → USB dongle), CSI cameras, '
               'USBSS2, PCIE1, PCIE3, CAN, EEPROM, HDMI-CEC.</text>')
    out.append('</svg>')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1])
