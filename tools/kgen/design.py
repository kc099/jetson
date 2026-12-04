"""RW-Vision / JetsonPLC carrier board - schematic content (design spec Rev 0.3).

Net naming:  'NAME' = global label, '~NAME' = local label, 'NC' = no-connect,
             names in sheet.POWER_NETS = power symbols / rail labels.
"""
from sheet import Part, POWER_NETS

# ------------------------------------------------------------------ footprints
R0402 = 'Resistor_SMD:R_0402_1005Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'
RMELF = 'Resistor_SMD:R_MiniMELF_MMA-0204'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
C1808 = 'Capacitor_SMD:C_1808_4520Metric'
CP7343 = 'Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D'
LED0603 = 'LED_SMD:LED_0603_1608Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOT23_5 = 'Package_TO_SOT_SMD:SOT-23-5'
SOT23_6 = 'Package_TO_SOT_SMD:SOT-23-6'
SC70_5 = 'Package_TO_SOT_SMD:SOT-353_SC-70-5'
FB0603 = 'Inductor_SMD:L_0603_1608Metric'
XTAL3225 = 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm'
D_SMB, D_SMA, D_SMC, SOD523 = 'Diode_SMD:D_SMB', 'Diode_SMD:D_SMA', 'Diode_SMD:D_SMC', 'Diode_SMD:D_SOD-523'
TPFP = 'TestPoint:TestPoint_Pad_D1.5mm'
BTN = 'Button_Switch_SMD:SW_SPST_TL3342'

TPS25982_LIB = 'D:/Footprint/TPS25982/TPS25982.kicad_sym'
SOM_LIB = 'D:/Footprint/antmicro/antmicroSoMConnectors.kicad_sym'
PCI_LIB = 'D:/Footprint/antmicro/antmicroPciConnectors.kicad_sym'


def _pwr(n):
    return n in POWER_NETS


def R(ref, val, a, b, fp=R0402, vertical=None, **kw):
    v = vertical if vertical is not None else (_pwr(a) or _pwr(b))
    return Part('Device:R', ref, val, {'1': a, '2': b}, rot=0 if v else 90, fp=fp, **kw)


def C(ref, val, a, b='GND', fp=C0402, vertical=True, **kw):
    return Part('Device:C', ref, val, {'1': a, '2': b}, rot=0 if vertical else 90, fp=fp, **kw)


def CP(ref, val, a, b='GND', fp=CP7343, **kw):
    return Part('Device:C_Polarized', ref, val, {'1': a, '2': b}, fp=fp, **kw)


def FB(ref, a, b, val='BLM18PG121SN1D'):
    return Part('Device:FerriteBead_Small', ref, val, {'1': a, '2': b}, rot=90, fp=FB0603)


def TP(ref, net):
    return Part('Connector:TestPoint', ref, 'TP', {'1': net}, fp=TPFP)


def SW(ref, a, b='GND', val='SW_Push'):
    return Part('Switch:SW_Push', ref, val, {'1': a, '2': b}, fp=BTN)


def NFET(ref, g, d, s='GND', val='DMG2302U', lib='Transistor_FET:DMG2302U'):
    return Part(lib, ref, val, {'G': g, 'D': d, 'S': s})


def LVC1T45(ref, a, b, dir_, vcca='VDD_1V8', vccb='VDD_3V3_AO'):
    return Part('Logic_LevelTranslator:SN74LVC1T45DBV', ref, 'SN74LVC1T45DBV',
                {'VCCA': vcca, 'VCCB': vccb, 'A': a, 'B': b, 'DIR': dir_, 'GND': 'GND'})


def FLAG(ref, net):
    return Part('power:PWR_FLAG', ref, 'PWR_FLAG', {'1': net}, in_bom=False)


# ====================================================================== ROOT
SODIMM_NETS = {
    39: 'USBSS1_RX_N', 41: 'USBSS1_RX_P', 45: 'USBSS1_TX_N', 47: 'USBSS1_TX_P',
    40: 'PCIE2_RX0_N', 42: 'PCIE2_RX0_P', 46: 'PCIE2_TX0_N', 48: 'PCIE2_TX0_P', 52: 'PCIE2_CLK_N', 54: 'PCIE2_CLK_P',
    63: 'DP1_TXD0_N', 65: 'DP1_TXD0_P', 69: 'DP1_TXD1_N', 71: 'DP1_TXD1_P',
    75: 'DP1_TXD2_N', 77: 'DP1_TXD2_P', 81: 'DP1_TXD3_N', 83: 'DP1_TXD3_P',
    87: 'USB0_VBUS_DET_N', 96: 'DP1_HPD', 98: 'DP1_AUX_N', 100: 'DP1_AUX_P',
    
    109: 'USB0_D_N', 111: 'USB0_D_P', 115: 'USB1_D_N', 117: 'USB1_D_P', 121: 'USB2_D_N', 123: 'USB2_D_P',
    127: 'PWR_LED_CTRL', 130: 'ESP32_EN_CTRL',
    131: 'PCIE0_RX0_N', 133: 'PCIE0_RX0_P', 134: 'PCIE0_TX0_N', 136: 'PCIE0_TX0_P',
    137: 'PCIE0_RX1_N', 139: 'PCIE0_RX1_P', 140: 'PCIE0_TX1_N', 142: 'PCIE0_TX1_P',
    148: 'PCIE0_TX2_N', 149: 'PCIE0_RX2_N', 150: 'PCIE0_TX2_P', 151: 'PCIE0_RX2_P',
    154: 'PCIE0_TX3_N', 155: 'PCIE0_RX3_N', 156: 'PCIE0_TX3_P', 157: 'PCIE0_RX3_P',
    160: 'PCIE0_CLK_N', 162: 'PCIE0_CLK_P',
    161: 'USBSS0_RX_N', 163: 'USBSS0_RX_P', 166: 'USBSS0_TX_N', 168: 'USBSS0_TX_P',
    
    178: 'MOD_SLEEP_N', 179: 'PCIE_WAKE_N', 180: 'PCIE0_CLKREQ_N', 181: 'PCIE0_RST_N', 
    184: 'GBE_MDI0_N', 186: 'GBE_MDI0_P', 190: 'GBE_MDI1_N', 192: 'GBE_MDI1_P',
    196: 'GBE_MDI2_N', 198: 'GBE_MDI2_P', 202: 'GBE_MDI3_N', 204: 'GBE_MDI3_P', 188: 'GBE_LED_LINK', 194: 'GBE_LED_ACT',
    203: 'UART1_TXD', 205: 'UART1_RXD', 207: 'UART1_RTS_N', 209: 'UART1_CTS_N',
    206: 'ESP32_BOOT_CTRL', 208: 'FAN_TACH', 210: 'CLK_32K_OUT', 211: 'ESP32_INT', 212: 'CAM_VBUS_FLT_N',
    214: 'FORCE_RECOVERY_N', 217: 'MODULE_ID', 219: 'PCIE2_RST_N', 221: 'PCIE2_CLKREQ_N',
    230: 'FAN_PWM',
    233: 'SHUTDOWN_REQ_N', 235: 'PMIC_BBAT', 236: 'UART2_TXD', 237: 'POWER_EN', 238: 'UART2_RXD', 239: 'SYS_RESET_N',
}


def root_parts():
    import libs
    sym = libs.get('antmicroSoMConnectors:Bus_DDR4_SODIMM_CUSTOM_Jetson-Orin-H9.2mm-socket', SOM_LIB)
    conn = {}
    for p in sym.pins:
        n = int(p.number)
        if p.name == 'GND' or n in (261, 262):
            conn[p.number] = 'GND'
        elif p.name == 'VDD_IN':
            conn[p.number] = 'VDD_5V_SYS'
        else:
            conn[p.number] = SODIMM_NETS.get(n, 'NC')
    parts = []
    for u in sorted(sym.units):
        nums = {p.number for p in sym.pins if p.unit == u}
        parts.append(Part(sym.lib_id, 'J1', 'Jetson Orin Nano/NX SODIMM', {k: v for k, v in conn.items() if k in nums},
                          unit=u, src=SOM_LIB, fp='antmicro-footprints:TE_2309413',
                          props={'MPN': 'TE 2309413-1'}))
    return parts


# ====================================================================== POWER
def power_sheet(sh):
    sh.block('5V INPUT 10A: terminal, TVS, reverse-polarity ideal diode, eFuse (OVLO 7.6V, ILIM ~12A)', [
        Part('Connector:Screw_Terminal_01x02', 'J101', '5V 10A IN', {'1': 'VDD_5V_IN', '2': 'GND'},
             fp='TerminalBlock_CUI:TerminalBlock_CUI_TB007-508-02_1x02_P5.08mm_Horizontal',
             props={'MPN': 'Same Sky TB007-508-02BE (16 A screw terminal)'}),
        Part('Device:D_Zener', 'D101', 'SMBJ5.0A', {'K': 'VDD_5V_IN', 'A': 'GND'}, fp=D_SMB, rot=90),
        Part('Power_Management:LM74700', 'U101', 'LM74700QDBVRQ1',
             {'VCAP': '~LM_VCAP', 'GND': 'GND', 'EN': 'VDD_5V_IN', 'CATHODE': 'VDD_5V_RP', 'GATE': '~RP_GATE', 'ANODE': 'VDD_5V_IN'}),
        C('C101', '0.1uF', '~LM_VCAP', 'VDD_5V_IN', vertical=False),
        Part('Transistor_FET:CSD17573Q5B', 'Q101', 'CSD17573Q5B', {'G': '~RP_GATE', 'S': 'VDD_5V_IN', 'D': 'VDD_5V_RP'}),
        C('C102', '10uF', 'VDD_5V_RP', fp=C0805), C('C103', '0.1uF', 'VDD_5V_RP'),
        Part('TPS25982:TPS259822ONRGER', 'U102', 'TPS259823ONRGER',
             {'IN': 'VDD_5V_RP', 'GND': 'GND', 'OUT': 'VDD_5V_SYS', 'EN/UVLO': '~EF_EN', 'ITIMER': '~EF_ITIMER',
              'ILIM': '~EF_ILIM', 'IMON': 'IMON_5V', 'RETRY_DLY': 'GND', 'NRETRY': 'GND', 'LDSTRT': 'GND',
              'PG': 'PG_5V', 'dVdt': '~EF_DVDT'}, src=TPS25982_LIB,
             props={'MPN': 'TPS259823ONRGER', 'Note': 'OVLO 7.6V variant; symbol/footprint shared with TPS259822 (LCSC C2876709)'}),
        R('R101', '100k', 'VDD_5V_RP', '~EF_EN', vertical=True), R('R102', '38.3k', '~EF_EN', 'GND', props={'Tolerance': '1%'}),
        R('R103', '120', '~EF_ILIM', 'GND', props={'Tolerance': '1%'}),
        R('R104', '887', 'IMON_5V', 'GND', props={'Tolerance': '1%'}), C('C104', '10nF', 'IMON_5V'),
        C('C105', '4.7nF', '~EF_ITIMER'), C('C106', '10nF', '~EF_DVDT'),
        R('R105', '10k', 'VDD_3V3_AO', 'PG_5V'),
        CP('C107', '220uF 6.3V', 'VDD_5V_SYS'), CP('C108', '220uF 6.3V', 'VDD_5V_SYS'),
        FLAG('#FLG101', 'VDD_5V_IN'), FLAG('#FLG102', 'VDD_5V_RP'),
    ], width=230)
    sh.block('VDD_IN BULK (place at SODIMM pins 251-260)', [
        CP('C109', '100uF 10V', 'VDD_5V_SYS'), CP('C110', '100uF 10V', 'VDD_5V_SYS'),
        C('C111', '22uF', 'VDD_5V_SYS', fp=C0805), C('C112', '22uF', 'VDD_5V_SYS', fp=C0805),
        C('C113', '22uF', 'VDD_5V_SYS', fp=C0805), C('C114', '22uF', 'VDD_5V_SYS', fp=C0805),
        C('C115', '0.1uF', 'VDD_5V_SYS'),
    ], width=230)
    sh.block('3.3V MAIN BUCK 6A (enabled by SYS_RESET* -> on only while module runs)', [
        Part('Logic_LevelTranslator:SN74LV1T34DBV', 'U104', 'SN74LV1T34DBV',
             {'A': 'SYS_RESET_N', 'Y': '~BUCK_3V3_EN', 'VCC': 'VDD_3V3_AO', 'GND': 'GND', 'NC': 'NC'}),
        C('C116', '0.1uF', 'VDD_3V3_AO'), R('R113', '100k', 'SYS_RESET_N', 'GND'),
        Part('Regulator_Switching:TPS566231PRQF', 'U103', 'TPS566231PRQFR', fp='TPS566231:VQFN-9_L2.0-W1.5_TPS566231PRQFR', conn=
             {'VCC': '~BK_VCC', 'FB': '~BK_FB', 'EN': '~BUCK_3V3_EN', 'PGND': 'GND', 'VIN': 'VDD_5V_SYS',
              'BST': '~BK_BST', 'SW': '~BK_SW', 'SS/PG': 'PG_3V3'}),
        C('C117', '1uF', '~BK_VCC', fp=C0603), C('C118', '0.1uF', '~BK_BST', '~BK_SW', vertical=False),
        Part('Device:L', 'L101', '2.2uH', {'1': '~BK_SW', '2': 'VDD_3V3_SYS'}, rot=90, fp='Inductor_SMD:L_Vishay_IHLP-2525',
             props={'MPN': 'IHLP2525CZER2R2M01 (2.2uH, Isat 14A)'}),
        R('R106', '90.9k', 'VDD_3V3_SYS', '~BK_FB', props={'Tolerance': '1%'}),
        C('C119', '47pF', 'VDD_3V3_SYS', '~BK_FB'), R('R107', '20k', '~BK_FB', 'GND', props={'Tolerance': '1%'}),
        C('C120', '10uF', 'VDD_5V_SYS', fp=C0805), C('C121', '10uF', 'VDD_5V_SYS', fp=C0805), C('C122', '0.1uF', 'VDD_5V_SYS'),
        C('C123', '22uF', 'VDD_3V3_SYS', fp=C0805), C('C124', '22uF', 'VDD_3V3_SYS', fp=C0805),
        C('C125', '22uF', 'VDD_3V3_SYS', fp=C0805), C('C126', '22uF', 'VDD_3V3_SYS', fp=C0805), C('C127', '0.1uF', 'VDD_3V3_SYS'),
        R('R108', '100k', 'VDD_3V3_SYS', 'PG_3V3'), FLAG('#FLG105', 'VDD_3V3_SYS'),
    ], width=230)
    sh.block('ALWAYS-ON 3.3V (ESP32, power logic) and 1.8V (module-side I/O, off when module is off)', [
        Part('Regulator_Linear:AP2112K-3.3', 'U105', 'AP2112K-3.3TRG1',
             {'VIN': 'VDD_5V_SYS', 'EN': 'VDD_5V_SYS', 'GND': 'GND', 'VOUT': 'VDD_3V3_AO', 'NC': 'NC'}),
        C('C128', '1uF', 'VDD_5V_SYS', fp=C0603), C('C129', '2.2uF', 'VDD_3V3_AO', fp=C0603),
        Part('Regulator_Linear:AP2127K-1.8', 'U106', 'AP2127K-1.8TRG1',
             {'VIN': 'VDD_3V3_SYS', 'EN': 'VDD_3V3_SYS', 'GND': 'GND', 'VOUT': 'VDD_1V8', 'NC': 'NC'}),
        C('C130', '1uF', 'VDD_3V3_SYS', fp=C0603), C('C131', '1uF', 'VDD_1V8', fp=C0603),
    ], width=230)
    sh.block('POWER-ON CONTROL: auto power-on after 100ms, power button restarts, SHUTDOWN_REQ* clears POWER_EN', [
        R('R109', '100k', 'VDD_3V3_AO', '~PWR_BTN_N'), C('C132', '1uF', '~PWR_BTN_N', fp=C0603),
        SW('SW101', '~PWR_BTN_N', val='POWER'),
        Part('74xGxx:74LVC2G14', 'U107', 'SN74LVC2G14DBVT', {'1': '~PWR_BTN_N', '6': '~PWR_BTN_INV'}, unit=1, fp=SOT23_6),
        Part('74xGxx:74LVC2G14', 'U107', 'SN74LVC2G14DBVT', {'3': '~PWR_BTN_INV', '4': '~PWR_CLK'}, unit=2, fp=SOT23_6),
        Part('74xGxx:74LVC2G14', 'U107', 'SN74LVC2G14DBVT', {'VCC': 'VDD_3V3_AO', 'GND': 'GND'}, unit=3, fp=SOT23_6),
        C('C133', '0.1uF', 'VDD_3V3_AO'),
        Part('74xGxx:74LVC1G175', 'U108', 'SN74LVC1G175DBVT',
             {'C': '~PWR_CLK', 'D': 'VDD_3V3_AO', 'Q': 'POWER_EN', 'CLR': '~PWR_CLR_N', 'VCC': 'VDD_3V3_AO', 'GND': 'GND'}, fp=SOT23_6),
        C('C134', '0.1uF', 'VDD_3V3_AO'),
        R('R110', '10k', 'VDD_3V3_AO', '~PWR_CLR_N'), C('C135', '0.1uF', '~PWR_CLR_N'),
        Part('Device:D_Schottky', 'D102', 'RB521S30T5G', {'A': '~PWR_CLR_N', 'K': '~SHDN_K'}, fp=SOD523, rot=180),
        R('R111', '200', '~SHDN_K', 'SHUTDOWN_REQ_N'),
        SW('SW102', 'SYS_RESET_N', val='RESET'), SW('SW103', 'FORCE_RECOVERY_N', val='RECOVERY'),
        R('R114', '10k', 'VDD_3V3_AO', 'MODULE_ID'),
    ], width=230)
    sh.block('RTC BACKUP BATTERY, POWER LED, TEST POINTS', [
        Part('Connector_Generic:Conn_01x02', 'J102', 'RTC BATT (CR2032/CR1220 + SH lead)', {'1': '~VBAT', '2': 'GND'},
             fp='Connector_JST:JST_SH_BM02B-SRSS-TB_1x02-1MP_P1.00mm_Vertical', props={'MPN': 'JST BM02B-SRSS-TB(LF)(SN)'}),
        R('R115', '1k', '~VBAT', '~VBAT_R'),
        Part('Device:D_Schottky', 'D103', 'RB521S30T5G', {'A': '~VBAT_R', 'K': 'PMIC_BBAT'}, fp=SOD523, rot=180),
        NFET('Q102', 'PWR_LED_CTRL', '~PLED_K'), R('R117', '100k', 'PWR_LED_CTRL', 'GND'),
        R('R116', '1k', 'VDD_3V3_SYS', '~PLED_A'),
        Part('Device:LED', 'D104', 'GREEN', {'A': '~PLED_A', 'K': '~PLED_K'}, fp=LED0603, rot=90),
        TP('TP101', 'VDD_5V_SYS'), TP('TP102', 'VDD_3V3_SYS'), TP('TP103', 'VDD_1V8'), TP('TP104', 'VDD_3V3_AO'),
        TP('TP105', 'POWER_EN'), TP('TP106', 'PG_5V'), TP('TP107', 'PG_3V3'), TP('TP108', 'GND'), TP('TP109', 'IMON_5V'),
    ], width=230)


# ====================================================================== SYSTEM
def system_sheet(sh):
    sh.block('FAN (5V, PWM + TACH) - as P3768 p24', [
        LVC1T45('U201', '~FAN_PWM_5V', 'FAN_PWM', 'GND', vcca='VDD_5V_SYS', vccb='VDD_1V8'),
        C('C201', '0.1uF', 'VDD_5V_SYS'), C('C202', '0.1uF', 'VDD_1V8'),
        R('R201', '100k', 'FAN_PWM', 'GND'), R('R202', '4.7k', '~FAN_PWM_5V', 'GND'),
        R('R203', '130', '~FAN_PWM_5V', '~FAN_PWM_CON'),
        R('R204', '10k', 'VDD_5V_SYS', '~FAN_TACH_CON'), NFET('Q201', 'VDD_1V8', '~FAN_TACH_CON', s='FAN_TACH'),
        R('R205', '10k', 'VDD_1V8', 'FAN_TACH'),
        Part('Connector_Generic:Conn_01x04', 'J201', 'FAN', {'1': 'GND', '2': 'VDD_5V_SYS', '3': '~FAN_TACH_CON', '4': '~FAN_PWM_CON'},
             fp='Connector_Molex:Molex_PicoBlade_53398-0471_1x04-1MP_P1.25mm_Vertical'),
    ])
    sh.block('DEBUG UART2 -> 3.3V header (GND, TX, RX)', [
        LVC1T45('U202', 'UART2_TXD', '~DBG_TX', 'VDD_1V8', vccb='VDD_3V3_SYS'),
        LVC1T45('U203', 'UART2_RXD', '~DBG_RX', 'GND', vccb='VDD_3V3_SYS'),
        C('C203', '0.1uF', 'VDD_1V8'), C('C204', '0.1uF', 'VDD_3V3_SYS'),
        R('R206', '10k', 'VDD_3V3_SYS', '~DBG_RX'),
        Part('Connector_Generic:Conn_01x03', 'J202', 'DEBUG UART 3V3', {'1': 'GND', '2': '~DBG_TX', '3': '~DBG_RX'},
             fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'),
    ])
    sh.block('32.768kHz SUSCLK buffer for the M.2 Key M slot (CLK_32K_OUT, as P3768 p6)', [
        Part('74xGxx:74LVC1G07', 'U204', '74LVC1G07DBVR',
             {'NC': 'NC', '2': 'CLK_32K_OUT', 'GND': 'GND', '4': 'M2M_SUSCLK', 'VCC': 'VDD_1V8'}, fp=SOT23_5),
        C('C205', '0.1uF', 'VDD_1V8'),
        R('R208', '10k', 'VDD_3V3_SYS', 'M2M_SUSCLK'),
    ])
    sh.block('SHARED PULL-UPS', [
        R('R209', '100k', 'VDD_3V3_SYS', 'PCIE_WAKE_N'), R('R210', '10k', 'VDD_1V8', 'CAM_VBUS_FLT_N'),
    ])
    sh.block('JETSON MODULE STANDOFFS (M2.5 x 6.5 mm SMT, as Antmicro jetson-orin-baseboard; GND as P3768 MEC5)', [
        Part('Mechanical:MountingHole_Pad', 'H201', 'Jetson module standoff', {'1': 'GND'},
             fp='Mounting_Wuerth:Mounting_Wuerth_WA-SMSI-M2.5_H6.5mm_9774065151',
             props={'MPN': 'Wurth 9774065151R', 'Note': 'SODIMM origin +/-31.8 mm, 34.08 mm towards module'}),
        Part('Mechanical:MountingHole_Pad', 'H202', 'Jetson module standoff', {'1': 'GND'},
             fp='Mounting_Wuerth:Mounting_Wuerth_WA-SMSI-M2.5_H6.5mm_9774065151',
             props={'MPN': 'Wurth 9774065151R', 'Note': 'SODIMM origin +/-31.8 mm, 34.08 mm towards module'}),
    ])


# ====================================================================== USB
def usb_sheet(sh):
    def cam_port(n, ref0, d_n, d_p, rx_n, rx_p, tx_n, tx_p):
        b = ref0
        sw, vb = f'~VBUS_CAM{n}_SW', f'~VBUS_CAM{n}'
        sstx_n, sstx_p = f'~CAM{n}_SSTX_N', f'~CAM{n}_SSTX_P'
        return [
            Part('Power_Management:TPS2069CDBV', f'U{b}', 'TPS2069CDBVR',
                 {'OUT': sw, 'GND': 'GND', 'FLT': 'CAM_VBUS_FLT_N', 'EN': 'VDD_3V3_SYS', 'IN': 'VDD_5V_SYS'}),
            C(f'C{b}', '1uF', 'VDD_5V_SYS', fp=C0603),
            FB(f'FB{b}', sw, vb),
            C(f'C{b + 1}', '100uF 6.3V', vb, fp=C1206), C(f'C{b + 2}', '0.1uF', vb),
            C(f'C{b + 3}', '0.1uF', tx_n, sstx_n, vertical=False), C(f'C{b + 4}', '0.1uF', tx_p, sstx_p, vertical=False),
            Part('Connector:USB3_A', f'J{b}', f'USB3 CAM{n}',
                 {'VBUS': vb, 'D-': d_n, 'D+': d_p, 'GND': 'GND', 'SSRX-': rx_n, 'SSRX+': rx_p,
                  'DRAIN': 'GND', 'SSTX-': sstx_n, 'SSTX+': sstx_p, 'SH': 'CGND'},
                 fp='Connector_USB:USB3_A_Receptacle_Wuerth_692122030100', props={'MPN': 'Wurth 692122030100'}),
            Part('Power_Protection:TPD4EUSB30', f'U{b + 1}', 'TPD4EUSB30DQAR',
                 {'D1+': rx_p, 'D1-': rx_n, 'D2+': sstx_p, 'D2-': sstx_n, 'GND': 'GND', 'NC': 'NC'}),
            Part('Power_Protection:TPD2EUSB30', f'U{b + 2}', 'TPD2EUSB30ADRTR', {'D+': d_p, 'D-': d_n, 'GND': 'GND'}),
            FLAG(f'#FLG{b}', vb),
        ]
    sh.block('USB3 CAMERA PORT 1 - USB1 + USBSS0 direct (no hub)',
             cam_port(1, 301, 'USB1_D_N', 'USB1_D_P', 'USBSS0_RX_N', 'USBSS0_RX_P', 'USBSS0_TX_N', 'USBSS0_TX_P'), width=200)
    sh.block('USB3 CAMERA PORT 2 - USB0 (via mux) + USBSS1 direct',
             cam_port(2, 311, '~CAM2_D_N', '~CAM2_D_P', 'USBSS1_RX_N', 'USBSS1_RX_P', 'USBSS1_TX_N', 'USBSS1_TX_P'), width=200)
    sh.block('USB0 MUX: Micro-B recovery (VBUS present) <-> camera port 2 (default)', [
        Part('Interface_USB:FSUSB42MUX', 'U321', 'FSUSB42MUX',
             {'VCC': 'VDD_3V3_AO', 'SEL': '~USB0_SEL', 'D+': 'USB0_D_P', 'D-': 'USB0_D_N', 'GND': 'GND',
              'HSD1-': '~REC_D_N', 'HSD1+': '~REC_D_P', 'HSD2-': '~CAM2_D_N', 'HSD2+': '~CAM2_D_P', 'OE': 'GND'}),
        C('C321', '0.1uF', 'VDD_3V3_AO'),
        Part('Connector:USB_B_Micro', 'J321', 'RECOVERY',
             {'VBUS': '~VBUS_REC', 'D-': '~REC_D_N', 'D+': '~REC_D_P', 'ID': 'NC', 'GND': 'GND', 'Shield': 'CGND'},
             fp='Connector_USB:USB_Micro-B_Molex-105017-0001', props={'MPN': 'Molex 105017-0001'}),
        Part('Power_Protection:TPD2EUSB30', 'U322', 'TPD2EUSB30ADRTR', {'D+': '~REC_D_P', 'D-': '~REC_D_N', 'GND': 'GND'}),
        R('R321', '100k', '~VBUS_REC', '~VBUS_REC_DIV', vertical=True), R('R322', '100k', '~VBUS_REC_DIV', 'GND'),
        NFET('Q321', '~VBUS_REC_DIV', '~USB0_SEL'), R('R323', '100k', 'VDD_3V3_AO', '~USB0_SEL'),
        NFET('Q322', '~VBUS_REC_DIV', 'USB0_VBUS_DET_N'), R('R324', '47k', 'VDD_1V8', 'USB0_VBUS_DET_N'),
    ], width=200)
    hub = Part('Interface_USB:USB2514B_Bi', 'U331', 'USB2514Bi-AEZG', {
        '1': '~USB2A_D_N', '2': '~USB2A_D_P', '3': '~USB2B_D_N', '4': '~USB2B_D_P',
        '6': '~HUB_DIS3_M', '7': '~HUB_DIS3_P', '8': '~HUB_DIS4_M', '9': '~HUB_DIS4_P',
        '5': 'VDD_3V3_SYS', '10': 'VDD_3V3_SYS', '29': 'VDD_3V3_SYS', '36': 'VDD_3V3_SYS', '15': 'VDD_3V3_SYS', '23': 'VDD_3V3_SYS',
        '11': 'GND', '12': '~U2A_EN', '13': '~U2A_OC_N', '14': '~HUB_CRFILT', '16': '~U2B_EN', '17': '~U2B_OC_N',
        '18': '~HUB_PRT3', '19': '~HUB_OCS34', '20': '~HUB_PRT4', '21': '~HUB_OCS34', '22': '~HUB_NONREM1',
        '24': '~HUB_CFG0', '25': '~HUB_CFG1', '26': '~HUB_RST_N', '27': '~HUB_VBUSDET', '28': '~HUB_NONREM0',
        '30': 'USB2_D_N', '31': 'USB2_D_P', '32': '~HUB_XO', '33': '~HUB_XI', '34': '~HUB_PLLFILT', '35': '~HUB_RBIAS', '37': 'GND'})
    sh.block('USB 2.0 HUB (USB2514B on Orin USB2): DN1/DN2 = USB2 ports (WiFi/BT dongle goes here), DN3/DN4 disabled (strap)', [
        hub,
        R('R331', '12.0k', '~HUB_RBIAS', 'GND', props={'Tolerance': '1%'}),
        C('C331', '1uF', '~HUB_CRFILT', fp=C0603), C('C332', '1uF', '~HUB_PLLFILT', fp=C0603),
        R('R332', '10k', 'VDD_3V3_SYS', '~HUB_RST_N'), C('C333', '1uF', '~HUB_RST_N', fp=C0603),
        R('R333', '10k', 'VDD_3V3_SYS', '~HUB_VBUSDET'),
        R('R334', '10k', '~HUB_NONREM0', 'GND'), R('R335', '10k', '~HUB_NONREM1', 'GND'),
        R('R336', '10k', '~HUB_CFG0', 'GND'), R('R337', '10k', '~HUB_CFG1', 'GND'),
        R('R338', '10k', '~U2A_EN', 'GND'), R('R339', '10k', '~U2B_EN', 'GND'),
        R('R340', '10k', '~HUB_PRT3', 'GND'), R('R341', '10k', '~HUB_PRT4', 'GND'),
        R('R342', '10k', 'VDD_3V3_SYS', '~U2A_OC_N'), R('R343', '10k', 'VDD_3V3_SYS', '~U2B_OC_N'),
        R('R344', '10k', 'VDD_3V3_SYS', '~HUB_OCS34'),
        R('R346', '10k', 'VDD_3V3_SYS', '~HUB_DIS4_M'), R('R347', '10k', 'VDD_3V3_SYS', '~HUB_DIS4_P'),
        R('R348', '10k', 'VDD_3V3_SYS', '~HUB_DIS3_M'), R('R349', '10k', 'VDD_3V3_SYS', '~HUB_DIS3_P'),
        Part('Device:Crystal_GND24', 'Y331', '24MHz', {'1': '~HUB_XI', '3': '~HUB_XO', 'G': 'GND'}, fp=XTAL3225),
        C('C334', '18pF', '~HUB_XI'), C('C335', '18pF', '~HUB_XO'), R('R345', '1M', '~HUB_XI', '~HUB_XO'),
        C('C336', '0.1uF', 'VDD_3V3_SYS'), C('C337', '0.1uF', 'VDD_3V3_SYS'), C('C338', '0.1uF', 'VDD_3V3_SYS'),
        C('C339', '0.1uF', 'VDD_3V3_SYS'), C('C340', '0.1uF', 'VDD_3V3_SYS'), C('C341', '0.1uF', 'VDD_3V3_SYS'),
        C('C342', '4.7uF', 'VDD_3V3_SYS', fp=C0603),
    ], width=200)
    sh.block('USB 2.0 TYPE-A PORTS (dual stacked), 0.5A switches controlled by hub', [
        Part('Power_Management:TPS2065CDBV', 'U341', 'TPS2065CDBVR',
             {'OUT': '~VBUS_U2A', 'GND': 'GND', 'FLT': '~U2A_OC_N', 'EN': '~U2A_EN', 'IN': 'VDD_5V_SYS'}),
        Part('Power_Management:TPS2065CDBV', 'U342', 'TPS2065CDBVR',
             {'OUT': '~VBUS_U2B', 'GND': 'GND', 'FLT': '~U2B_OC_N', 'EN': '~U2B_EN', 'IN': 'VDD_5V_SYS'}),
        C('C343', '1uF', 'VDD_5V_SYS', fp=C0603), C('C344', '1uF', 'VDD_5V_SYS', fp=C0603),
        C('C345', '100uF 6.3V', '~VBUS_U2A', fp=C1206), C('C346', '100uF 6.3V', '~VBUS_U2B', fp=C1206),
        C('C347', '0.1uF', '~VBUS_U2A'), C('C348', '0.1uF', '~VBUS_U2B'),
        Part('Connector:USB_A_Stacked', 'J341', 'USB2.0 x2',
             {'VBUS1': '~VBUS_U2A', 'D1-': '~USB2A_D_N', 'D1+': '~USB2A_D_P', 'GND1': 'GND',
              'VBUS2': '~VBUS_U2B', 'D2-': '~USB2B_D_N', 'D2+': '~USB2B_D_P', 'GND2': 'GND', 'Shield': 'CGND'},
             fp='Connector_USB:USB_A_CUI_UJ2-ADH-TH_Horizontal_Stacked', props={'MPN': 'Same Sky UJ2-ADH-1-TH'}),
        Part('Power_Protection:TPD4EUSB30', 'U343', 'TPD4EUSB30DQAR',
             {'D1+': '~USB2A_D_P', 'D1-': '~USB2A_D_N', 'D2+': '~USB2B_D_P', 'D2-': '~USB2B_D_N', 'GND': 'GND', 'NC': 'NC'}),
    ], width=200)


# ====================================================================== HDMI
def hdmi_sheet(sh):
    pairs = [('DP1_TXD0', 'D2'), ('DP1_TXD1', 'D1'), ('DP1_TXD2', 'D0'), ('DP1_TXD3', 'CK')]
    tm, n = [], 401
    for src, dst in pairs:
        for pol in ('P', 'N'):
            tm.append(C(f'C{n}', '0.1uF', f'{src}_{pol}', f'~HDMI_{dst}_{pol}', vertical=False))
            tm.append(R(f'R{n}', '499', f'~HDMI_{dst}_{pol}', '~HDMI_TERM', props={'Tolerance': '1%'}))
            n += 1
    tm.append(NFET('Q401', '~VDD_3V3_HDMI', '~HDMI_TERM'))
    sh.block('TMDS: AC coupling + 499R pull-downs switched by Q401 (DP1 lanes -> HDMI: TXD0=D2, TXD1=D1, TXD2=D0, TXD3=CLK)', tm, width=220)
    sh.block('HDMI CONNECTOR + ESD', [
        Part('Connector:HDMI_A', 'J401', 'HDMI_A',
             {'1': '~HDMI_D2_P', '2': 'GND', '3': '~HDMI_D2_N', '4': '~HDMI_D1_P', '5': 'GND', '6': '~HDMI_D1_N',
              '7': '~HDMI_D0_P', '8': 'GND', '9': '~HDMI_D0_N', '10': '~HDMI_CK_P', '11': 'GND', '12': '~HDMI_CK_N',
              '13': 'NC', '14': 'NC', '15': '~HDMI_SCL', '16': '~HDMI_SDA', '17': 'GND', '18': '~VDD_5V0_HDMI',
              '19': '~HDMI_HPD', 'SH': 'GND'},
             fp='Connector_Video:HDMI_A_Molex_208658-1001_Horizontal', props={'MPN': 'Molex 208658-1001'}),
        Part('Power_Protection:TPD4E05U06DQA', 'U401', 'TPD4E05U06QDQARQ1',
             {'D1+': '~HDMI_D2_P', 'D1-': '~HDMI_D2_N', 'D2+': '~HDMI_D1_P', 'D2-': '~HDMI_D1_N', 'GND': 'GND', 'NC': 'NC'}),
        Part('Power_Protection:TPD4E05U06DQA', 'U402', 'TPD4E05U06QDQARQ1',
             {'D1+': '~HDMI_D0_P', 'D1-': '~HDMI_D0_N', 'D2+': '~HDMI_CK_P', 'D2-': '~HDMI_CK_N', 'GND': 'GND', 'NC': 'NC'}),
    ], width=220)
    sh.block('DDC LEVEL SHIFT (VREF1 = low side 3.3V on Orin AUX, VREF2/EN via 200k to 5V) and HPD (inverting, as P3768)', [
        Part('Interface:PCA9306DC', 'U403', 'PCA9306DCUR',
             {'GND': 'GND', 'VREF1': '~VDD_3V3_HDMI', 'SCL1': 'DP1_AUX_P', 'SDA1': 'DP1_AUX_N',
              'SDA2': '~HDMI_SDA', 'SCL2': '~HDMI_SCL', 'VREF2': '~DDC_VREF2', 'EN': '~DDC_VREF2'}),
        R('R411', '200k', '~VDD_5V0_HDMI', '~DDC_VREF2', vertical=True), C('C411', '0.1uF', '~DDC_VREF2'), FLAG('#FLG401', '~DDC_VREF2'),
        R('R412', '10k', '~VDD_3V3_HDMI', 'DP1_AUX_P', vertical=True), R('R413', '10k', '~VDD_3V3_HDMI', 'DP1_AUX_N', vertical=True),
        R('R414', '1.8k', '~VDD_5V0_HDMI', '~HDMI_SCL', vertical=True), R('R415', '1.8k', '~VDD_5V0_HDMI', '~HDMI_SDA', vertical=True),
        R('R416', '100k', '~HDMI_HPD', '~HPD_G', vertical=True), R('R417', '100k', '~HPD_G', 'GND'),
        NFET('Q402', '~HPD_G', 'DP1_HPD'), R('R418', '10k', 'VDD_1V8', 'DP1_HPD'),
    ], width=220)
    sh.block('HDMI POWER: 3.3V on while module awake (MOD_SLEEP*), 5V follows 3.3V (TPS2069C EN is active-high)', [
        Part('Logic_LevelTranslator:SN74LV1T34DBV', 'U404', 'SN74LV1T34DBVR',
             {'A': 'MOD_SLEEP_N', 'Y': '~HDMI_3V3_EN', 'VCC': 'VDD_3V3_SYS', 'GND': 'GND', 'NC': 'NC'}),
        C('C412', '0.1uF', 'VDD_3V3_SYS'),
        Part('Power_Management:TPS2069CDBV', 'U405', 'TPS2069CDBVR',
             {'IN': 'VDD_3V3_SYS', 'OUT': '~VDD_3V3_HDMI', 'EN': '~HDMI_3V3_EN', 'FLT': 'NC', 'GND': 'GND'}),
        C('C413', '1uF', 'VDD_3V3_SYS', fp=C0603), C('C414', '10uF', '~VDD_3V3_HDMI', fp=C0805),
        R('R419', '100k', '~VDD_3V3_HDMI', 'GND', vertical=True),
        Part('Power_Management:TPS2069CDBV', 'U406', 'TPS2069CDBVR',
             {'IN': 'VDD_5V_SYS', 'OUT': '~VDD_5V0_HDMI', 'EN': '~VDD_3V3_HDMI', 'FLT': 'NC', 'GND': 'GND'}),
        C('C415', '1uF', 'VDD_5V_SYS', fp=C0603), C('C416', '10uF', '~VDD_5V0_HDMI', fp=C0805), C('C417', '0.1uF', '~VDD_5V0_HDMI'),
    ], width=220)


# ====================================================================== NVMe
def nvme_sheet(sh):
    conn = {'GND': 'GND', '3V3': 'VDD_3V3_SYS', 'NC': 'NC', 'LED': 'NC', 'SMB_CLK': 'NC', 'SMB_DATA': 'NC', 'ALERT': 'NC',
            'PERST': 'PCIE0_RST_N', 'CLKREQ': 'PCIE0_CLKREQ_N', 'REFCLK_N': 'PCIE0_CLK_N', 'REFCLK_P': 'PCIE0_CLK_P',
            'PEWAKE': 'PCIE_WAKE_N', 'SUSCLK': 'M2M_SUSCLK', 'MP': 'GND'}
    caps, n = [], 501
    for k in range(4):
        conn[f'PER{k}_N'] = f'PCIE0_RX{k}_N'
        conn[f'PER{k}_P'] = f'PCIE0_RX{k}_P'
        conn[f'PET{k}_N'] = f'~M2M_TX{k}_N'
        conn[f'PET{k}_P'] = f'~M2M_TX{k}_P'
        for pol in ('P', 'N'):
            caps.append(C(f'C{n}', '0.22uF', f'PCIE0_TX{k}_{pol}', f'~M2M_TX{k}_{pol}', vertical=False))
            n += 1
    sh.block('M.2 KEY M (2280) - NVMe SSD on PCIE0 x4 (host TX AC caps 220nF)', [
        Part('antmicroPciConnectors:Bus_M.2_1-2199230-6', 'J501', 'M.2 Key M', conn, src=PCI_LIB,
             fp='antmicro-footprints:Bus_M.2_Socket_Key_M_TE_1-2199230-6', props={'MPN': 'Amphenol MDT420M01001 (alt. TE 1-2199230-6)', 'Note': 'footprint = TE 1-2199230-6; check Amphenol drawing before layout'}),
        Part('Mechanical:MountingHole_Pad', 'H501', 'M.2 2280 standoff', {'1': 'GND'}, fp='Mounting_Wuerth:Mounting_Wuerth_WA-SMSI-M2_H2.5mm_9774025243',
             props={'MPN': 'Wurth 9774025243R', 'Note': 'SMT M2 spacer for the M.2 card, bottom side, 79.84 mm from J501 (as Antmicro baseboard); GND as P3768 MEC1'}),
    ] + caps + [
        CP('C509', '100uF 10V', 'VDD_3V3_SYS'), C('C510', '22uF', 'VDD_3V3_SYS', fp=C0805),
        C('C511', '22uF', 'VDD_3V3_SYS', fp=C0805), C('C512', '0.1uF', 'VDD_3V3_SYS'), C('C513', '0.1uF', 'VDD_3V3_SYS'),
    ], width=230)


# ====================================================================== WiFi / BT
def wifi_sheet(sh):
    conn = {'GND': 'GND', '3.3V': 'VDD_3V3_SYS', 'USB_D_P': 'M2E_USB_D_P', 'USB_D_N': 'M2E_USB_D_N',
            'LED_1': 'NC', 'LED_2': 'NC', 'PCM_CLK': 'I2S1_SCLK', 'PCM_SYNC': 'I2S1_FS', 'PCM_IN': 'I2S1_DIN', 'PCM_OUT': 'I2S1_DOUT',
            'SDIO_CLK': 'NC', 'SDIO_CMD': 'NC', 'SDIO_D0': 'NC', 'SDIO_D1': 'NC', 'SDIO_D2': 'NC', 'SDIO_D3': 'NC',
            'SDIO_WAKE': 'NC', 'SDIO_RESET': 'NC', 'UART_WAKE': 'BT_M2_WAKE_AP',
            'UART_RXD': 'UART0_RXD', 'UART_TXD': 'UART0_TXD', 'UART_CTS': 'UART0_CTS_N', 'UART_RTS': 'UART0_RTS_N',
            'PET0_P': '~M2E_TX0_P', 'PET0_N': '~M2E_TX0_N', 'PER0_P': 'PCIE1_RX0_P', 'PER0_N': 'PCIE1_RX0_N',
            'VENDOR_1': 'NC', 'VENDOR_2': 'NC', 'VENDOR_3': '~AP_WAKE_BT_M2', 'COEX3': 'NC', 'COEX_TXD': 'NC', 'COEX_RXD': 'NC',
            'REFCLK0_P': 'PCIE1_CLK_P', 'REFCLK0_N': 'PCIE1_CLK_N', 'SUSCLK': 'M2E_SUSCLK', 'PERST0': 'PCIE1_RST_N',
            'CLKREQ0': 'PCIE1_CLKREQ_N', 'W_DISABLE2': '~W_DISABLE2', 'PEWAKE0': 'PCIE_WAKE_N', 'W_DISABLE1': '~W_DISABLE1',
            'I2C_DATA': 'NC', 'I2C_CLK': 'NC', 'PET1_P': 'NC', 'PET1_N': 'NC', 'PER1_P': 'NC', 'PER1_N': 'NC',
            'ALERT': 'NC', 'RFU': 'NC', 'UIM_SWP': 'NC', 'UIM_POWER_SNK': 'NC', 'UIM_POWER_SRC': 'NC',
            'REFCLK1_P': 'NC', 'REFCLK1_N': 'NC', 'MP': 'GND'}
    sh.block('M.2 KEY E (2230) - WiFi on PCIE1, BT on USB (hub DN3) + UART0, PCM on I2S1 (as P3768 p20)', [
        Part('antmicroPciConnectors:Bus_M.2_2199230-6', 'J601', 'M.2 Key E', conn, src=PCI_LIB,
             fp='antmicro-footprints:Bus_M.2_Socket_Key_E_TE_2199230-4', props={'MPN': 'TE 2199230-4'}),
        Part('Mechanical:MountingHole', 'H601', 'M.2 2230 standoff', {}, fp='antmicro-footprints:Mech_M2_2230_H2.5mm'),
        C('C601', '0.22uF', 'PCIE1_TX0_P', '~M2E_TX0_P', vertical=False),
        C('C602', '0.22uF', 'PCIE1_TX0_N', '~M2E_TX0_N', vertical=False),
        C('C603', '10uF', 'VDD_3V3_SYS', fp=C0805), C('C604', '10uF', 'VDD_3V3_SYS', fp=C0805),
        C('C605', '0.1uF', 'VDD_3V3_SYS'), C('C606', '0.1uF', 'VDD_3V3_SYS'),
    ], width=230)
    sh.block('SIDEBAND LEVEL SHIFTING', [
        Part('74xGxx:74LVC1G07', 'U601', '74LVC1G07DCKR',
             {'NC': 'NC', '2': 'AP_WAKE_BT', 'GND': 'GND', '4': '~AP_WAKE_BT_M2', 'VCC': 'VDD_1V8'}, fp=SC70_5),
        C('C607', '0.1uF', 'VDD_1V8'),
        NFET('Q601', 'W_DISABLE1_CTRL', '~W_DISABLE1'), R('R601', '47k', 'VDD_3V3_SYS', '~W_DISABLE1'),
        R('R602', '100k', 'W_DISABLE1_CTRL', 'GND'),
        NFET('Q602', 'BT_M2_EN', '~W_DISABLE2'), R('R603', '47k', 'VDD_3V3_SYS', '~W_DISABLE2'),
        R('R604', '100k', 'BT_M2_EN', 'GND'),
        R('R605', '47k', 'VDD_3V3_SYS', 'BT_M2_WAKE_AP'),
    ], width=230)


# ====================================================================== LAN1
def rj45(ref, mdi, ct, led1k, led2k):
    conn = {'MXCT1': ct, 'MXCT2': ct, 'MXCT3': ct, 'MXCT4': ct, 'LED1+': 'VDD_3V3_SYS', 'LED1-': led1k,
            'LED2+': 'VDD_3V3_SYS', 'LED2-': led2k, 'SH': 'CGND'}
    for k in range(4):
        conn[f'MX{k + 1}+'] = mdi(k, 'P')
        conn[f'MX{k + 1}-'] = mdi(k, 'N')
    return Part('Connector:RJ45_JK0654219', ref, 'RJ45 MagJack 1G', conn,
                fp='Connector_RJ:RJ45_Pulse_JK0654219NL_Horizontal', props={'MPN': 'Pulse JK0654219NL'})


def lan1_sheet(sh):
    sh.block('LAN1 - Orin on-module GbE PHY -> MagJack (centre taps decoupled only, as P3768 p19)', [
        rj45('J701', lambda k, p: f'GBE_MDI{k}_{p}', '~LAN1_CT', '~LAN1_LED1_K', '~LAN1_LED2_K'),
        R('R701', '110', '~LAN1_LED1_K', 'GBE_LED_LINK'), R('R702', '120', '~LAN1_LED2_K', 'GBE_LED_ACT'),
        C('C701', '0.1uF', '~LAN1_CT'), C('C702', '10nF', '~LAN1_CT'),
        R('R703', '0', 'CGND', 'GND', fp=R0603), C('C703', '1nF 2kV', 'CGND', 'GND', fp=C1808),
        FLAG('#FLG701', 'CGND'),
    ], width=200)


# ====================================================================== LAN2 (I210)
def lan2_sheet(sh):
    u = Part('Interface_Ethernet:WGI210AT', 'U801', 'WGI210AT', {
        '1': 'VDD_3V3_SYS', '2': '~NCSI_CLK', '3': '~NCSI_CRS', '4': '~I210_TDO', '5': '~NCSI_RXD1', '6': '~NCSI_RXD0',
        '7': '~NCSI_TXEN', '8': '~NCSI_TXD1', '9': '~NCSI_TXD0', '10': 'VDD_3V3_SYS', '11': '~VDD0P9_LAN',
        '12': '~I210_NVM_SI', '13': 'NC', '14': 'NC', '15': 'NC', '16': 'PCIE_WAKE_N', '17': 'PCIE2_RST_N',
        '18': '~I210_TMS', '19': '~I210_TCK', '20': '~I210_TX_N', '21': '~I210_TX_P', '22': 'NC',
        '23': '~I210_RX_N', '24': '~I210_RX_P', '25': 'PCIE2_CLK_N', '26': 'PCIE2_CLK_P', '27': 'VDD_3V3_SYS',
        '28': '~I210_DEVOFF_N', '29': '~I210_TDI', '30': '~LAN2_LED_ACT', '31': 'NC', '32': '~VDD0P9_LAN', '33': '~LAN2_LED_1G',
        '34': '~I210_SMBCLK', '35': '~I210_SMBALRT', '36': '~I210_SMBDAT', '37': '~I210_CBOT', '38': '~VDD0P9_LAN',
        '39': '~VDD1P5_LAN', '40': '~I210_CTOP', '41': 'VDD_3V3_SYS', '42': '~VDD0P9_LAN', '43': '~NCSI_ARB_IN', '44': 'NC',
        '45': '~I210_XO', '46': '~I210_XI', '47': '~VDD1P5_LAN', '48': '~I210_RSET',
        '49': '~LAN2_MDI3_N', '50': '~LAN2_MDI3_P', '51': 'VDD_3V3_SYS', '52': '~LAN2_MDI2_N', '53': '~LAN2_MDI2_P',
        '54': '~LAN2_MDI1_N', '55': '~LAN2_MDI1_P', '56': '~VDD1P5_LAN', '57': '~LAN2_MDI0_N', '58': '~LAN2_MDI0_P',
        '59': '~VDD0P9_LAN', '60': 'NC', '61': 'NC', '62': 'NC', '63': 'NC', '64': 'VDD_3V3_SYS', '65': 'GND'},
        props={'MPN': 'Intel WGI210AT S LJXQ (Mouser 607-WGI210ATSLJXQ)', 'Note': 'flashless iNVM; drop-in alt WGI210IT (-40..85C)'})
    sh.block('INTEL I210-AT on PCIE2 x1 (Intel ref. 483190: integrated SVR for 1.5V/0.9V, flashless)', [
        u,
        C('C801', '0.1uF', '~I210_TX_P', 'PCIE2_RX0_P', vertical=False), C('C802', '0.1uF', '~I210_TX_N', 'PCIE2_RX0_N', vertical=False),
        C('C803', '0.1uF', 'PCIE2_TX0_P', '~I210_RX_P', vertical=False), C('C804', '0.1uF', 'PCIE2_TX0_N', '~I210_RX_N', vertical=False),
        R('R801', '100k', 'VDD_3V3_SYS', 'PCIE2_RST_N'), R('R802', '0', 'PCIE2_CLKREQ_N', 'GND'),
        C('C805', '39nF', '~I210_CTOP', '~I210_CBOT', vertical=False, fp=C0402, props={'Dielectric': 'X7R', 'Note': 'place at IC'}),
        R('R803', '4.99k', '~I210_RSET', 'GND', props={'Tolerance': '1%'}),
        Part('Device:Crystal_GND24', 'Y801', '25MHz', {'1': '~I210_XI', '3': '~I210_XO', 'G': 'GND'}, fp=XTAL3225),
        C('C806', '27pF', '~I210_XI'), C('C807', '27pF', '~I210_XO'),
    ], width=230)
    straps = [R('R804', '3.3k', 'VDD_3V3_SYS', '~I210_DEVOFF_N')]
    n = 805
    for net in ('~I210_TCK', '~I210_TDI', '~I210_TDO', '~I210_TMS'):
        straps.append(R(f'R{n}', '3.3k', 'VDD_3V3_SYS', net)); n += 1
    straps.append(R(f'R{n}', '33k', 'VDD_3V3_SYS', '~I210_NVM_SI')); n += 1
    straps.append(R(f'R{n}', '3.3k', '~I210_NVM_SI', 'GND', dnp=True, props={'Note': 'fit to disable iNVM security'})); n += 1
    for net in ('~I210_SMBCLK', '~I210_SMBDAT', '~I210_SMBALRT', '~NCSI_TXD0', '~NCSI_TXD1', '~NCSI_RXD0', '~NCSI_RXD1'):
        straps.append(R(f'R{n}', '10k', 'VDD_3V3_SYS', net)); n += 1
    for net in ('~NCSI_CLK', '~NCSI_CRS', '~NCSI_TXEN', '~NCSI_ARB_IN'):
        straps.append(R(f'R{n}', '10k', net, 'GND')); n += 1
    sh.block('STRAPS / UNUSED INTERFACES (JTAG, NVM, SMBus, NC-SI)', straps, width=230)
    dec = [C('C810', '22uF', 'VDD_3V3_SYS', fp=C0805)] + [C(f'C{811 + k}', '0.1uF', 'VDD_3V3_SYS') for k in range(5)]
    dec += [C('C816', '10uF', '~VDD1P5_LAN', fp=C0805)] + [C(f'C{817 + k}', '0.1uF', '~VDD1P5_LAN') for k in range(4)]
    dec += [C('C821', '10uF', '~VDD0P9_LAN', fp=C0805)] + [C(f'C{822 + k}', '0.1uF', '~VDD0P9_LAN') for k in range(4)]
    sh.block('DECOUPLING (3.3V, 1.5V and 0.9V internal-regulator rails)', dec, width=230)
    sh.block('LAN2 MAGJACK (LED1 = link/act, LED2 = 1000 link)', [
        rj45('J801', lambda k, p: f'~LAN2_MDI{k}_{p}', '~LAN2_CT', '~LAN2_L1K', '~LAN2_L2K'),
        R('R830', '160', '~LAN2_L1K', '~LAN2_LED_ACT'), R('R831', '160', '~LAN2_L2K', '~LAN2_LED_1G'),
        C('C830', '1uF', '~LAN2_CT', fp=C0603), C('C831', '0.1uF', '~LAN2_CT'), C('C832', '0.1uF', '~LAN2_CT'),
        C('C833', '0.1uF', '~LAN2_CT'), C('C834', '0.1uF', '~LAN2_CT'),
    ], width=230)


# ====================================================================== ESP32
def esp32_sheet(sh):
    sh.block('ESP32-WROOM-32E (always-on 3.3V) - industrial I/O + camera trigger co-processor', [
        Part('RF_Module:ESP32-WROOM-32E', 'U901', 'ESP32-WROOM-32E-N4', {
            'VDD': 'VDD_3V3_AO', 'GND': 'GND', 'EN': '~ESP_EN', 'SENSOR_VP': 'IMON_5V', 'SENSOR_VN': '~V5_SENSE',
            'IO34': 'DI1', 'IO35': 'DI2', 'IO32': 'DI3', 'IO33': 'DI4', 'IO25': 'DO1', 'IO26': 'DO2', 'IO27': 'DO3',
            'IO13': 'DO4', 'IO18': 'TRIG1', 'IO23': 'TRIG2', 'IO14': 'NC', 'IO12': '~ESP_IO12', 'IO15': '~ESP_IO15',
            'IO2': '~ESP_IO2', 'IO0': '~ESP_IO0', 'IO4': '~ESP_INT', 'IO16': 'NC', 'IO17': 'NC', 'IO5': 'NC',
            'IO19': '~ESP_CTS', 'IO21': '~ESP_LED', 'RXD0/IO3': '~ESP_RXD0', 'TXD0/IO1': '~ESP_TXD0', 'IO22': '~ESP_RTS',
            'NC': 'NC'}),
        C('C901', '22uF', 'VDD_3V3_AO', fp=C0805), C('C902', '0.1uF', 'VDD_3V3_AO'),
        R('R901', '10k', 'VDD_3V3_AO', '~ESP_EN'), C('C903', '1uF', '~ESP_EN', fp=C0603),
        R('R902', '10k', 'VDD_3V3_AO', '~ESP_IO0'),
        R('R903', '10k', '~ESP_IO12', 'GND'), R('R904', '10k', '~ESP_IO15', 'GND'), R('R905', '10k', '~ESP_IO2', 'GND'),
        R('R906', '10k', 'VDD_5V_SYS', '~V5_SENSE'), R('R907', '10k', '~V5_SENSE', 'GND'), C('C904', '0.1uF', '~V5_SENSE'),
        R('R908', '1k', '~ESP_LED', '~ESP_LED_A'),
        Part('Device:LED', 'D901', 'BLUE', {'A': '~ESP_LED_A', 'K': 'GND'}, fp=LED0603),
        Part('Connector_Generic:Conn_01x06', 'J901', 'ESP32 PROG',
             {'1': 'VDD_3V3_AO', '2': 'GND', '3': '~ESP_TXD0', '4': '~ESP_RXD0', '5': '~ESP_EN', '6': '~ESP_IO0'},
             fp='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical'),
    ], width=230)
    sh.block('ORIN CONTROL OF ESP32 RESET / BOOT (open-drain, VCC = 1.8V so it is Hi-Z when the module is off)', [
        Part('74xGxx:74LVC2G06', 'U902', '74LVC2G06DBVR', {'1': 'ESP32_EN_CTRL', '6': '~ESP_EN'}, unit=1, fp=SOT23_6),
        Part('74xGxx:74LVC2G06', 'U902', '74LVC2G06DBVR', {'3': 'ESP32_BOOT_CTRL', '4': '~ESP_IO0'}, unit=2, fp=SOT23_6),
        Part('74xGxx:74LVC2G06', 'U902', '74LVC2G06DBVR', {'VCC': 'VDD_1V8', 'GND': 'GND'}, unit=3, fp=SOT23_6),
        C('C905', '0.1uF', 'VDD_1V8'),
        R('R909', '100k', 'ESP32_EN_CTRL', 'GND'), R('R910', '100k', 'ESP32_BOOT_CTRL', 'GND'),
    ], width=230)
    sh.block('UART1 + INT LEVEL TRANSLATION 1.8V (Orin) <-> 3.3V (ESP32); Hi-Z when VDD_1V8 is off', [
        LVC1T45('U903', 'UART1_RXD', '~ESP_TXD0', 'GND'),
        LVC1T45('U904', 'UART1_TXD', '~ESP_RXD0_T', 'VDD_1V8'),
        R('R911', '1k', '~ESP_RXD0_T', '~ESP_RXD0'), R('R912', '10k', 'VDD_3V3_AO', '~ESP_RXD0'),
        LVC1T45('U905', 'UART1_RTS_N', '~ESP_CTS', 'VDD_1V8'), R('R913', '10k', 'VDD_3V3_AO', '~ESP_CTS'),
        LVC1T45('U906', 'UART1_CTS_N', '~ESP_RTS', 'GND'),
        LVC1T45('U907', 'ESP32_INT', '~ESP_INT', 'GND'),
        C('C906', '0.1uF', 'VDD_1V8'), C('C907', '0.1uF', 'VDD_1V8'), C('C908', '0.1uF', 'VDD_1V8'),
        C('C909', '0.1uF', 'VDD_3V3_AO'), C('C910', '0.1uF', 'VDD_3V3_AO'), C('C911', '0.1uF', 'VDD_3V3_AO'),
    ], width=230)


# ====================================================================== INDUSTRIAL I/O
def io_sheet(sh):
    sh.block('FIELD 24V INPUT (isolated domain, FIELD_GND) + DIGITAL INPUT TERMINALS', [
        Part('Connector:Screw_Terminal_01x06', 'J1001', 'FIELD PWR + DI',
             {'1': '~FIELD_24V_IN', '2': 'FIELD_GND', '3': '~DI1_IN', '4': '~DI2_IN', '5': '~DI3_IN', '6': '~DI4_IN'},
             fp='Connector_Phoenix_MC:PhoenixContact_MC_1,5_6-G-3.5_1x06_P3.50mm_Horizontal'),
        Part('Device:Polyfuse', 'F1001', '2.6A', {'1': '~FIELD_24V_IN', '2': '~FIELD_24V_F'}, rot=90, fp='Fuse:Fuse_2920_7451Metric', props={'MPN': 'Littelfuse 2920L260/33DR'}),
        Part('Device:D_Zener', 'D1001', 'SMBJ33A-TR', {'K': '~FIELD_24V_F', 'A': 'FIELD_GND'}, fp=D_SMB),
        Part('Device:D_Schottky', 'D1002', 'B540C-13-F', {'A': '~FIELD_24V_F', 'K': 'FIELD_24V_P'}, rot=180, fp=D_SMC),
        C('C1001', '1uF 50V', 'FIELD_24V_P', 'FIELD_GND', fp=C1206),
        C('C1002', '470pF 2kV', 'FIELD_GND', 'CGND', fp=C1808),
        FLAG('#FLG1001', 'FIELD_24V_P'), FLAG('#FLG1002', 'FIELD_GND'),
    ], width=230)
    dis = []
    for k in (1, 2, 3, 4):
        dis += [R(f'R{1000 + k}', '1k', f'~DI{k}_IN', f'~DI{k}_SNS', fp=RMELF, props={'Note': 'RTHR, 0.25W MELF'}),
                R(f'R{1010 + k}', '562', f'~DI{k}_SNS', f'~DI{k}_IN_I', props={'Tolerance': '1%', 'Note': 'RSENSE'}),
                C(f'C{1010 + k}', '10nF 50V', f'~DI{k}_SNS', 'FIELD_GND', fp=C0603)]
    for u, (a, b) in ((1, (1, 2)), (2, (3, 4))):
        dis.append(Part('Isolator:ISO1212', f'U{1000 + u}', 'ISO1212DBQ', {
            'GND1': 'GND', 'VCC1': 'VDD_3V3_AO', 'EN': 'VDD_3V3_AO', 'OUT1': f'DI{a}', 'OUT2': f'DI{b}', 'NC': 'NC',
            'FGND1': 'FIELD_GND', 'FGND2': 'FIELD_GND', 'IN1': f'~DI{a}_IN_I', 'SENSE1': f'~DI{a}_SNS',
            'IN2': f'~DI{b}_IN_I', 'SENSE2': f'~DI{b}_SNS', 'SUB1': 'NC', 'SUB2': 'NC'}))
        dis.append(C(f'C{1020 + u}', '0.1uF', 'VDD_3V3_AO'))
    sh.block('4x ISOLATED 24V DIGITAL INPUTS - IEC 61131-2 Type 3 (ISO1212: RTHR 1k, RSENSE 562R, CIN 10nF; SUB pins unconnected)', dis, width=230)
    outs = [Part('Connector:Screw_Terminal_01x08', 'J1002', 'DO + TRIG',
                 {'1': '~DO1_OUT', '2': '~DO2_OUT', '3': '~DO3_OUT', '4': '~DO4_OUT', '5': '~TRIG1_OUT', '6': '~TRIG2_OUT',
                  '7': 'FIELD_24V_P', '8': 'FIELD_GND'},
                 fp='Connector_Phoenix_MC:PhoenixContact_MC_1,5_8-G-3.5_1x08_P3.50mm_Horizontal')]
    opto_pins = {1: ('1', '2', '16', '15'), 2: ('3', '4', '14', '13'), 3: ('5', '6', '12', '11'), 4: ('7', '8', '10', '9')}
    for k in (1, 2, 3, 4):
        a, kk, c, e = opto_pins[k]
        outs += [R(f'R{1020 + k}', '330', f'DO{k}', f'~DO{k}_A'),
                 Part('Isolator:TLP291-4', 'U1003', 'TLP291-4', {a: f'~DO{k}_A', kk: 'GND', c: f'~DO{k}_C', e: f'~DO{k}_G'}, unit=k),
                 R(f'R{1030 + k}', '10k', 'FIELD_24V_P', f'~DO{k}_C'), R(f'R{1040 + k}', '10k', f'~DO{k}_G', 'FIELD_GND'),
                 NFET(f'Q{1000 + k}', f'~DO{k}_G', f'~DO{k}_D', s='FIELD_GND', val='IRLML2060', lib='Transistor_FET:IRLML2060'),
                 Part('Device:Polyfuse', f'F{1010 + k}', '0.5A', {'1': f'~DO{k}_D', '2': f'~DO{k}_OUT'}, rot=90, fp='Fuse:Fuse_2920_7451Metric', props={'MPN': 'Littelfuse 2920L050DR'}),
                 Part('Device:D_Schottky', f'D{1010 + k}', 'SS16', {'A': f'~DO{k}_OUT', 'K': 'FIELD_24V_P'}, fp=D_SMA)]
    sh.block('4x ISOLATED 24V SINKING OUTPUTS 0.5A (opto -> 60V NFET, PTC, flyback diode). Load between 24V (J1002-7) and DOx', outs, width=230)
    trig = []
    for k in (1, 2):
        a, kk, c, e = opto_pins[k]
        trig += [R(f'R{1050 + k}', '330', f'TRIG{k}', f'~TRIG{k}_A'),
                 Part('Isolator:TLP291-4', 'U1004', 'TLP291-4', {a: f'~TRIG{k}_A', kk: 'GND', c: f'~TRIG{k}_OUT', e: 'FIELD_GND'}, unit=k)]
    for k in (3, 4):
        a, kk, c, e = opto_pins[k]
        trig.append(Part('Isolator:TLP291-4', 'U1004', 'TLP291-4', {a: 'NC', kk: 'NC', c: 'NC', e: 'NC'}, unit=k))
    sh.block('2x CAMERA TRIGGER OUTPUTS - isolated open-collector (camera Line+ to J1002-7 24V, Line- to TRIGx)', trig, width=230)
