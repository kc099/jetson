"""DigiKey India sourcing data (stock/price read from www.digikey.in on 28 Nov 2026; Intel I210 from Mouser India) and BOM part selection."""
import re
from urllib.parse import quote

DK = 'https://www.digikey.in/en/products/'


def dk_search(mpn):
    return DK + 'result?keywords=' + quote(mpn, safe='')


# MPN -> (manufacturer, description, package, DigiKey.in stock, INR @1, detail path or None, change note)
P = {
    # ------------------------------------------------------------------ ICs
    'LM74700QDBVRQ1': ('Texas Instruments', 'Ideal-diode controller (reverse polarity), 3.2-65 V', 'SOT-23-6 (DBV)', 1505, 241.58, None, ''),
    'TPS259823ONRGER': ('Texas Instruments', 'eFuse 2.7-24 V 15 A, OVLO 7.6 V, circuit breaker', 'VQFN-24 4x4 (RGE)', 2603, 462.23, None, ''),
    'TPS566231PRQFR': ('Texas Instruments', 'Sync buck 6 A, 3-18 V in (3.3 V rail)', 'VQFN-HR-9 2x1.5 (RQF)', 10687, 223.51, None, ''),
    'SN74LV1T34DBVR': ('Texas Instruments', 'Single buffer / 1.8 V-input level shifter', 'SOT-23-5 (DBV)', 65330, 37.09,
                       'detail/texas-instruments/SN74LV1T34DBVR/4555575', ''),
    'AP2112K-3.3TRG1': ('Diodes Inc.', 'LDO 3.3 V 600 mA (always-on rail)', 'SOT-23-5', 397909, 27.58, None, ''),
    'AP2127K-1.8TRG1': ('Diodes Inc.', 'LDO 1.8 V 300 mA', 'SOT-23-5', 141065, 19.97, None, ''),
    'SN74LVC2G14DBVT': ('Texas Instruments', 'Dual Schmitt-trigger inverter', 'SOT-23-6 (DBV)', 6317, 115.08,
                        'detail/texas-instruments/SN74LVC2G14DBVT/1592274',
                        'was SN74LVC2G14DBVR (0 stock) - same die/package, 250-pc reel. Alt: Nexperia 74LVC2G14GV,125 (512k stock)'),
    'SN74LVC1G175DBVT': ('Texas Instruments', 'D flip-flop with async clear (POWER_EN latch)', 'SOT-23-6 (DBV)', 22699, 87.50,
                         'detail/texas-instruments/SN74LVC1G175DBVT/1592015', 'was SN74LVC1G175DBVR (0 stock) - same part, 250-pc reel'),
    'SN74LVC1T45DBVR': ('Texas Instruments', '1-bit dual-supply level translator', 'SOT-23-6 (DBV)', 79164, 58.97,
                        'detail/texas-instruments/SN74LVC1T45DBVR/639455', ''),
    'SN74LVC1G07DBVR': ('Texas Instruments', 'Single buffer, open-drain (32 kHz SUSCLK)', 'SOT-23-5 (DBV)', 97917, 14.27,
                        'detail/texas-instruments/SN74LVC1G07DBVR/377455', ''),
    'SN74LVC2G06DBVR': ('Texas Instruments', 'Dual inverter, open-drain (ESP32 EN/IO0)', 'SOT-23-6 (DBV)', 74153, 32.34,
                        'detail/texas-instruments/SN74LVC2G06DBVR/486424', ''),
    'TPS2069CDBVR': ('Texas Instruments', 'Current-limited power switch 1.5 A', 'SOT-23-5 (DBV)', 7953, 86.55, None, ''),
    'TPS2065CDBVR': ('Texas Instruments', 'Current-limited power switch 1 A', 'SOT-23-5 (DBV)', 8673, 92.26,
                     'detail/texas-instruments/TPS2065CDBVR/2797944', ''),
    'TPD4EUSB30DQAR': ('Texas Instruments', '4-ch ESD protection, USB 3.0', 'USON-10 2.5x1 (DQA)', 104967, 169.30,
                       'detail/texas-instruments/TPD4EUSB30DQAR/2503665', ''),
    'TPD2EUSB30ADRTR': ('Texas Instruments', '2-ch ESD protection, USB 2.0 D+/D-', 'SOT-5X3 3-pin (DRT)', 81359, 109.38, None,
                        'was TPD2EUSB30DRTR (0 stock) - A-version, same DRT package/pinout'),
    'FSUSB42MUX': ('onsemi', 'USB 2.0 HS 2:1 switch (recovery mux)', 'MSOP-10', 52820, 81.79, None, ''),
    'USB2514BI-AEZG': ('Microchip', '4-port USB 2.0 hub controller, industrial', 'QFN-36 6x6', 21570, 303.40,
                       'detail/microchip-technology/USB2514BI-AEZG/2258528', ''),
    'PCA9306DCUR': ('Texas Instruments', '2-bit I2C level translator (HDMI DDC)', 'VSSOP-8 (DCU)', 150504, 93.21,
                    'detail/texas-instruments/PCA9306DCUR/768359', ''),
    'TPD4E05U06QDQARQ1': ('Texas Instruments', '4-ch ESD protection, HDMI TMDS (automotive grade)', 'USON-10 2.5x1 (DQA)', 143321, 132.20, None,
                          'was TPD4E05U06DQAR (0 stock) - Q1 grade, same DQA package/pinout'),
    'WGI210AT S LJXQ': ('Intel', 'PCIe x1 GbE controller, integrated copper PHY, flashless iNVM, 0 to +70 C (I210-AT)', 'QFN-64 9x9 EP',
                        4538, 1002.21, None,
                        'MOUSER INDIA (DigiKey does not sell the I210): Mouser 607-WGI210ATSLJXQ, cut tape; stock/price from the mouser.in page. '
                        'Rev 0.2 had I210-IT; WGI210IT S LJXS (-40..+85 C) is a drop-in, on order. Do not buy I210-IS (SerDes only)'),
    'ESP32-WROOM-32E-N4': ('Espressif', 'Wi-Fi/BT MCU module, 4 MB flash, PCB antenna', 'SMD module 18x25.5', 2326, 474.60,
                           'detail/espressif-systems/ESP32-WROOM-32E-N4/11613125', ''),
    'ISO1212DBQ': ('Texas Instruments', 'Dual isolated 24 V digital-input receiver (IEC 61131-2)', 'SSOP-16 (DBQ)', 1874, 164.54,
                   'detail/texas-instruments/ISO1212DBQ/7896919', 'was ISO1212DBQR (0 stock) - same part in tube'),
    'TLP291-4(GB-TP,E)': ('Toshiba', '4-ch phototransistor optocoupler', 'SO-16', 114792, 159.78, None, ''),
    # ------------------------------------------------------------------ discretes
    'CSD17573Q5B': ('Texas Instruments', 'N-MOSFET 30 V 1 mOhm (ideal-diode FET)', 'SON-8 5x6', 17678, 252.99,
                    'detail/texas-instruments/CSD17573Q5B/4914143', ''),
    'DMG2302U-7': ('Diodes Inc.', 'N-MOSFET 20 V 2.8 A, low Vth', 'SOT-23', 37081, 58.97, None, ''),
    'IRLML2060TRPBF': ('Infineon', 'N-MOSFET 60 V 1.2 A logic level (24 V outputs)', 'SOT-23', 262, 38.04, None, 'low stock (262) - order early'),
    'RB521S30T5G': ('onsemi', 'Schottky 30 V 200 mA', 'SOD-523', 4576, 15.22, 'detail/onsemi/RB521S30T5G/2797278',
                    'was RB521S30T1G (0 stock) - same part, different reel'),
    'SMBJ5.0A': ('Littelfuse', 'TVS 5 V uni, 600 W', 'SMB (DO-214AA)', 40248, 47.56, 'detail/littelfuse-inc/SMBJ5-0A/285950', ''),
    'SMBJ33A-TR': ('STMicroelectronics', 'TVS 33 V uni, 600 W', 'SMB (DO-214AA)', 2432, 66.58,
                   'detail/stmicroelectronics/SMBJ33A-TR/1039141', 'was Littelfuse SMBJ33A (0 stock). Alt: Vishay SMBJ33A-E3/52 (8790)'),
    'B540C-13-F': ('Diodes Inc.', 'Schottky 40 V 5 A (field reverse polarity)', 'SMC (DO-214AB)', 125776, 90.35,
                   'detail/diodes-incorporated/B540C-13-F/768771', 'was generic SS54 (DigiKey only has marketplace SMA parts). Alt: onsemi MBRS540T3G'),
    'SS16': ('Taiwan Semiconductor', 'Schottky 60 V 1 A (output flyback)', 'SMA (DO-214AC)', 37229, 34.24,
             'detail/taiwan-semiconductor-corporation/SS16/7369359', ''),
    'LTST-C191KGKT': ('Lite-On', 'Green LED 0603 (power)', '0603', 2040102, 14.27, 'detail/liteon/LTST-C191KGKT/386835', ''),
    'LTST-C191TBKT': ('Lite-On', 'Blue LED 0603 (ESP32 status)', '0603', 270678, 23.78, 'detail/liteon/LTST-C191TBKT/388530', ''),
    'ABM8-24.000MHZ-12-B1U-T': ('Abracon', 'Crystal 24 MHz, CL 12 pF, +/-10 ppm (USB2514B, with 18 pF caps)', '3.2x2.5 4-pad', 42815, 43.75, None, ''),
    'ABM8-25.000MHZ-B2-T': ('Abracon', 'Crystal 25 MHz, CL 18 pF, +/-20 ppm (I210, with 27 pF caps)', '3.2x2.5 4-pad', 22388, 67.53,
                            'detail/abracon-llc/ABM8-25-000MHZ-B2-T/675335', ''),
    'IHLP2525CZER2R2M01': ('Vishay Dale', 'Power inductor 2.2 uH, Isat 14 A, Irms 8 A (3.3 V buck)', '6.9x6.5x3.0', 26213, 114.13, None,
                           'REPLACES Coilcraft XAL6030-222 (not on DigiKey) - footprint changed to IHLP-2525'),
    'BLM18PG121SN1D': ('Murata', 'Ferrite bead 120 Ohm @100 MHz, 2 A', '0603', 2394102, 13.32, None, ''),
    '2920L260/33DR': ('Littelfuse', 'PTC resettable fuse, hold 2.6 A, 33 V (field 24 V input)', '2920', 24629, 140.76,
                      'detail/littelfuse-inc/2920L260-33DR/21801850', 'was 1812 3 A PTC (no >=30 V part in stock) - footprint now 2920'),
    '2920L050DR': ('Littelfuse', 'PTC resettable fuse, hold 0.5 A, 60 V (24 V outputs)', '2920', 27942, 80.84, None,
                   'was 1206 0.5 A PTC (no >=30 V part in stock) - footprint now 2920'),
    # ------------------------------------------------------------------ connectors / mechanics
    '2309413-1': ('TE Connectivity', '260-pin DDR4 SO-DIMM socket (Jetson Orin)', 'SMD', 53334, 235.87, None, ''),
    'TB007-508-02BE': ('Same Sky (CUI)', 'Screw terminal 2-pos 5.08 mm, 16 A (5 V/10 A input)', 'THT 5.08 mm', 6935, 52.31, None,
                       'was Phoenix MSTBA header + MSTB plug (plug 0 stock) - fixed screw terminal now'),
    'BM02B-SRSS-TB(LF)(SN)': ('JST', 'SH 1.0 mm 2-pos header, vertical (RTC battery lead)', 'SMD vertical', 39379, 37.09, None,
                              'was SM02B-SRSS-TB side-entry (0 stock) - top-entry, same SHR-02V-S mating plug'),
    '53398-0471': ('Molex', 'PicoBlade 1.25 mm 4-pos vertical (fan)', 'SMD vertical', 31376, 76.09, None, ''),
    'PREC003SAAN-RC': ('Sullins', 'Pin header 1x3 2.54 mm (debug UART)', 'THT', 35544, 9.51, None, ''),
    'PREC006SAAN-RC': ('Sullins', 'Pin header 1x6 2.54 mm (ESP32 programming)', 'THT', 17913, 9.51, None, ''),
    '692122030100': ('Wurth Elektronik', 'USB 3.0 Type-A receptacle, right angle', 'SMD + THT shell', 10675, 321.47, None,
                     'REPLACES Molex 48393-0001 (obsolete) - footprint changed'),
    '105017-0001': ('Molex', 'Micro-USB-B receptacle (recovery)', 'SMD', 57285, 95.11, None, ''),
    'UJ2-ADH-1-TH': ('Same Sky (CUI)', 'USB 2.0 Type-A dual stacked, board lock', 'THT', 2377, 135.06,
                     'detail/same-sky-formerly-cui-devices/UJ2-ADH-1-TH/6187916', 'orderable variant of the UJ2-ADH-TH series (same footprint)'),
    '208658-1001': ('Molex', 'HDMI Type-A receptacle, right angle', 'SMD/THT', 18745, 274.87, None, ''),
    'MDT420M01001': ('Amphenol ICC', 'M.2 Key M socket, 67-pos 0.5 mm (NVMe 2280)', 'SMD', 5807, 230.17, None,
                     'was TE 1-2199230-6 (0 stock until ~11 Dec). Footprint kept = TE 1-2199230-6: CHECK Amphenol drawing before layout'),
    '9774065151R': ('Wurth Elektronik', 'SMT standoff M2.5 thread, 6.5 mm (Jetson module mounting, as Antmicro baseboard)', 'SMD', 13207, 97.01, None,
                    'new: Jetson module standoffs (H201, H202)'),
    '9774025243R': ('Wurth Elektronik', 'SMT standoff M2 thread, 2.5 mm (M.2 SSD retention)', 'SMD', 121741, 110.33,
                    'detail/w%C3%BCrth-elektronik/9774025243R/5320622', ''),
    'JK0654219NL': ('Pulse Electronics', 'RJ45 MagJack 10/100/1000 with LEDs', 'THT', 866, 1877.47, None, ''),
    '1844252': ('Phoenix Contact', 'MC 1,5/6-G-3,5 header 6-pos 3.5 mm (24 V + DI)', 'THT 3.5 mm', 2276, 236.82,
                'detail/phoenix-contact/1844252/349198', ''),
    '1844278': ('Phoenix Contact', 'MC 1,5/8-G-3,5 header 8-pos 3.5 mm (DO + triggers)', 'THT 3.5 mm', 1143, 310.06,
                'detail/phoenix-contact/1844278/349199', ''),
    '1840405': ('Phoenix Contact', 'MC 1,5/6-ST-3,5 mating plug 6-pos (for J1001)', 'cable plug', 3626, 668.62,
                'detail/phoenix-contact/1840405/349181', 'not on schematic - mating plug'),
    '1840421': ('Phoenix Contact', 'MC 1,5/8-ST-3,5 mating plug 8-pos (for J1002)', 'cable plug', 3750, 886.43,
                'detail/phoenix-contact/1840421/349182', 'not on schematic - mating plug'),
    'TL3342F160QG/TR': ('E-Switch', 'Tactile switch SMD (POWER / RESET / RECOVERY)', 'SMD 4.2x3.2', 119142, 56.11, None, ''),
    # ------------------------------------------------------------------ resistors
    'RC0402FR-07100KL': ('Yageo', 'Resistor 100k 1% 0402', '0402', 9722344, 9.51, None, ''),
    'RC0402FR-0738K3L': ('Yageo', 'Resistor 38.3k 1% 0402', '0402', 85230, 9.51, None, ''),
    'RC0402FR-07120RL': ('Yageo', 'Resistor 120R 1% 0402', '0402', 476354, 9.51, None, ''),
    'RC0402FR-07887RL': ('Yageo', 'Resistor 887R 1% 0402', '0402', 71916, 9.51, None, ''),
    'RC0402FR-0710KL': ('Yageo', 'Resistor 10k 1% 0402', '0402', 14897442, 9.51, None, ''),
    'RC0402FR-0790K9L': ('Yageo', 'Resistor 90.9k 1% 0402', '0402', 312157, 9.51, None, ''),
    'RC0402FR-0720KL': ('Yageo', 'Resistor 20k 1% 0402', '0402', 2412965, 9.51, None, ''),
    'RMCF0402FT200R': ('Stackpole', 'Resistor 200R 1% 0402', '0402', 167850, None, None, 'Yageo RC0402FR-07200RL is 0 stock'),
    'RC0402FR-071KL': ('Yageo', 'Resistor 1k 1% 0402', '0402', 7514533, 9.51, None, ''),
    'RC0402FR-074K7L': ('Yageo', 'Resistor 4.7k 1% 0402', '0402', 441447, 9.51, None, ''),
    'RC0402FR-07130RL': ('Yageo', 'Resistor 130R 1% 0402', '0402', 268358, 10.46, None, ''),
    'CRCW040247K0FKED': ('Vishay Dale', 'Resistor 47k 1% 0402', '0402', 1533699, None, None, 'Yageo RC0402FR-0747KL is 0 stock'),
    'RC0402FR-0712KL': ('Yageo', 'Resistor 12.0k 1% 0402', '0402', 483806, 9.51, None, ''),
    'RC0402FR-071ML': ('Yageo', 'Resistor 1M 1% 0402', '0402', 552552, 9.51, None, ''),
    'RMCF0402FT499R': ('Stackpole', 'Resistor 499R 1% 0402', '0402', 218549, None, None, 'Yageo RC0402FR-07499RL is 0 stock'),
    'RC0402FR-07200KL': ('Yageo', 'Resistor 200k 1% 0402', '0402', 1481219, 9.51, None, ''),
    'RC0402FR-071K8L': ('Yageo', 'Resistor 1.8k 1% 0402', '0402', 156839, 9.51, None, ''),
    'RC0402FR-07110RL': ('Yageo', 'Resistor 110R 1% 0402', '0402', 3081, 9.51, None, ''),
    'RC0603JR-070RL': ('Yageo', 'Resistor 0R jumper 0603', '0603', 7130648, 9.51, 'detail/yageo/RC0603JR-070RL/726675', ''),
    'RC0402JR-070RP': ('Yageo', 'Resistor 0R jumper 0402', '0402', 1779080, None, None, 'RC0402JR-070RL is 0 stock'),
    'RC0402FR-074K99L': ('Yageo', 'Resistor 4.99k 1% 0402 (I210 RSET)', '0402', 1761619, 9.51, None, ''),
    'RC0402FR-073K3L': ('Yageo', 'Resistor 3.3k 1% 0402', '0402', 577216, 9.51, None, ''),
    'RC0402FR-0733KL': ('Yageo', 'Resistor 33k 1% 0402', '0402', 676045, 9.51, None, ''),
    'ERJ-2RKF1600X': ('Panasonic', 'Resistor 160R 1% 0402', '0402', 161352, None, None, 'Yageo RC0402FR-07160RL is 0 stock'),
    'RC0402FR-07562RL': ('Yageo', 'Resistor 562R 1% 0402 (ISO1212 RSENSE)', '0402', 1374, 9.51, None, ''),
    'RC0402FR-07330RL': ('Yageo', 'Resistor 330R 1% 0402', '0402', 2290931, 9.51, None, ''),
    'MMA02040C1001FB300': ('Vishay Beyschlag', 'Resistor 1k 1% 0.25 W MiniMELF (ISO1212 RTHR)', 'MiniMELF 0204', 48648, 9.51, None, ''),
    # ------------------------------------------------------------------ capacitors
    'C0402C393K4RACTU': ('KEMET', 'Capacitor 39 nF 16 V X7R 0402 (I210 CTOP-CBOT)', '0402', 131882, 49.46, None,
                         'Murata GRM155R71C393KA01D (32,600 @ 9.51) is Not For New Designs; Samsung CL05B393KO5NNNC obsolete'),
    'GRM155R71C104KA88J': ('Murata', 'Capacitor 0.1 uF 16 V X7R 0402', '0402', 5833738, None, None, 'Samsung CL05B104KO5NNNC is 0 stock'),
    'CC0805KRX5R6BB106': ('Yageo', 'Capacitor 10 uF 10 V X5R 0805', '0805', 545363, None, None, 'Samsung CL21A106KPFNNNE discontinued'),
    'CL05B103KB5NNNC': ('Samsung', 'Capacitor 10 nF 50 V X7R 0402', '0402', 3290391, 9.51, None, ''),
    'GRM155R71H472KA01J': ('Murata', 'Capacitor 4.7 nF 50 V X7R 0402', '0402', 63151, None, None, ''),
    'CL21A226MPQNNNE': ('Samsung', 'Capacitor 22 uF 10 V X5R 0805', '0805', 12772, 18.07, None, 'Murata GRM21BR61A226ME44L is 0 stock'),
    'CC0603KRX7R7BB105': ('Yageo', 'Capacitor 1 uF 16 V X7R 0603', '0603', 3311439, None, None, 'Samsung CL10B105KO8NNNC is 0 stock'),
    'GRM1555C1H470JA01D': ('Murata', 'Capacitor 47 pF 50 V C0G 0402', '0402', 1434547, 9.51, None, ''),
    'CL10A225KO8NNNC': ('Samsung', 'Capacitor 2.2 uF 16 V X5R 0603', '0603', 1038, 10.46, None, ''),
    'CL31A107MQHNNNE': ('Samsung', 'Capacitor 100 uF 6.3 V X5R 1206 (VBUS)', '1206', 34427, 67.53, None, 'Murata GRM31CR60J107ME39L discontinued'),
    'GRM1555C1H180JA01D': ('Murata', 'Capacitor 18 pF 50 V C0G 0402', '0402', 449721, 9.51, None, ''),
    'CC0603KRX5R6BB475': ('Yageo', 'Capacitor 4.7 uF 10 V X5R 0603', '0603', 280893, 28.53, None, ''),
    'CL05B224KO5NNND': ('Samsung', 'Capacitor 0.22 uF 16 V X7R 0402 (PCIe AC caps)', '0402', 270152, 9.51, None, ''),
    'C1808C102KGRACTU': ('KEMET', 'Capacitor 1 nF 2 kV X7R 1808 (chassis)', '1808', 56994, 162.64, None, ''),
    'GRM1555C1H270JA01D': ('Murata', 'Capacitor 27 pF 50 V C0G 0402', '0402', 4216229, 9.51, None, ''),
    'CL31B105KBHSNNE': ('Samsung', 'Capacitor 1 uF 50 V X7R 1206', '1206', 219425, 22.83, None, ''),
    'C1808C471KGGACTU': ('KEMET', 'Capacitor 470 pF 2 kV C0G 1808 (isolation barrier)', '1808', 1000, 136.01, None, ''),
    'CL10B103KC8NNNC': ('Samsung', 'Capacitor 10 nF 100 V X7R 0603', '0603', 286064, 9.51, None, ''),
    'T520D227M006ATE015': ('KEMET', 'Polymer tantalum 220 uF 6.3 V, 15 mOhm', '7343-31 (D)', 11740, 257.75,
                           'detail/kemet/T520D227M006ATE015/3760616', ''),
    'T520D107M010ATE018': ('KEMET', 'Polymer tantalum 100 uF 10 V, 18 mOhm', '7343-31 (D)', 59227, 202.58,
                           'detail/kemet/T520D107M010ATE018/3724868', 'was 100 uF 6.3 V (no D-case 6.3 V part found) - 10 V rating'),
}

RES = {  # (value, size) -> MPN
    ('100k', '0402'): 'RC0402FR-07100KL', ('38.3k', '0402'): 'RC0402FR-0738K3L', ('120', '0402'): 'RC0402FR-07120RL',
    ('887', '0402'): 'RC0402FR-07887RL', ('10k', '0402'): 'RC0402FR-0710KL', ('90.9k', '0402'): 'RC0402FR-0790K9L',
    ('20k', '0402'): 'RC0402FR-0720KL', ('200', '0402'): 'RMCF0402FT200R', ('1k', '0402'): 'RC0402FR-071KL',
    ('4.7k', '0402'): 'RC0402FR-074K7L', ('130', '0402'): 'RC0402FR-07130RL', ('47k', '0402'): 'CRCW040247K0FKED',
    ('12.0k', '0402'): 'RC0402FR-0712KL', ('1M', '0402'): 'RC0402FR-071ML', ('499', '0402'): 'RMCF0402FT499R',
    ('200k', '0402'): 'RC0402FR-07200KL', ('1.8k', '0402'): 'RC0402FR-071K8L', ('110', '0402'): 'RC0402FR-07110RL',
    ('0', '0603'): 'RC0603JR-070RL', ('0', '0402'): 'RC0402JR-070RP', ('4.99k', '0402'): 'RC0402FR-074K99L', ('3.3k', '0402'): 'RC0402FR-073K3L', ('33k', '0402'): 'RC0402FR-0733KL',
    ('160', '0402'): 'ERJ-2RKF1600X', ('562', '0402'): 'RC0402FR-07562RL', ('330', '0402'): 'RC0402FR-07330RL',
    ('1k', 'MELF'): 'MMA02040C1001FB300',
}
CAP = {
    ('0.1uF', '0402'): 'GRM155R71C104KA88J', ('10uF', '0805'): 'CC0805KRX5R6BB106', ('10nF', '0402'): 'CL05B103KB5NNNC',
    ('4.7nF', '0402'): 'GRM155R71H472KA01J', ('22uF', '0805'): 'CL21A226MPQNNNE', ('1uF', '0603'): 'CC0603KRX7R7BB105',
    ('47pF', '0402'): 'GRM1555C1H470JA01D', ('2.2uF', '0603'): 'CL10A225KO8NNNC', ('100uF 6.3V', '1206'): 'CL31A107MQHNNNE',
    ('18pF', '0402'): 'GRM1555C1H180JA01D', ('4.7uF', '0603'): 'CC0603KRX5R6BB475', ('0.22uF', '0402'): 'CL05B224KO5NNND',
    ('1nF 2kV', '1808'): 'C1808C102KGRACTU', ('27pF', '0402'): 'GRM1555C1H270JA01D', ('1uF 50V', '1206'): 'CL31B105KBHSNNE',
    ('470pF 2kV', '1808'): 'C1808C471KGGACTU', ('10nF 50V', '0603'): 'CL10B103KC8NNNC', ('39nF', '0402'): 'C0402C393K4RACTU',
    ('220uF 6.3V', '7343'): 'T520D227M006ATE015', ('100uF 10V', '7343'): 'T520D107M010ATE018',
}
BYVAL = {  # schematic value -> MPN
    'LM74700QDBVRQ1': 'LM74700QDBVRQ1', 'TPS259823ONRGER': 'TPS259823ONRGER', 'TPS566231PRQFR': 'TPS566231PRQFR',
    'SN74LV1T34DBV': 'SN74LV1T34DBVR', 'SN74LV1T34DBVR': 'SN74LV1T34DBVR', 'AP2112K-3.3TRG1': 'AP2112K-3.3TRG1',
    'AP2127K-1.8TRG1': 'AP2127K-1.8TRG1', 'SN74LVC2G14DBVT': 'SN74LVC2G14DBVT', 'SN74LVC1G175DBVT': 'SN74LVC1G175DBVT',
    'SN74LVC1T45DBV': 'SN74LVC1T45DBVR', '74LVC1G07DBVR': 'SN74LVC1G07DBVR', '74LVC2G06DBVR': 'SN74LVC2G06DBVR',
    'TPS2069CDBVR': 'TPS2069CDBVR', 'TPS2065CDBVR': 'TPS2065CDBVR', 'TPD4EUSB30DQAR': 'TPD4EUSB30DQAR',
    'TPD2EUSB30ADRTR': 'TPD2EUSB30ADRTR', 'FSUSB42MUX': 'FSUSB42MUX', 'USB2514Bi-AEZG': 'USB2514BI-AEZG',
    'PCA9306DCUR': 'PCA9306DCUR', 'TPD4E05U06QDQARQ1': 'TPD4E05U06QDQARQ1', 'WGI210AT': 'WGI210AT S LJXQ',
    'ESP32-WROOM-32E-N4': 'ESP32-WROOM-32E-N4', 'ISO1212DBQ': 'ISO1212DBQ', 'TLP291-4': 'TLP291-4(GB-TP,E)',
    'CSD17573Q5B': 'CSD17573Q5B', 'DMG2302U': 'DMG2302U-7', 'IRLML2060': 'IRLML2060TRPBF', 'RB521S30T5G': 'RB521S30T5G',
    'SMBJ5.0A': 'SMBJ5.0A', 'SMBJ33A-TR': 'SMBJ33A-TR', 'B540C-13-F': 'B540C-13-F', 'SS16': 'SS16',
    'GREEN': 'LTST-C191KGKT', 'BLUE': 'LTST-C191TBKT', '24MHz': 'ABM8-24.000MHZ-12-B1U-T', '25MHz': 'ABM8-25.000MHZ-B2-T',
    '2.2uH': 'IHLP2525CZER2R2M01', 'BLM18PG121SN1D': 'BLM18PG121SN1D',
    '2.6A': '2920L260/33DR', '0.5A': '2920L050DR',
}
BYREF = {
    'J1': '2309413-1', 'J101': 'TB007-508-02BE', 'J102': 'BM02B-SRSS-TB(LF)(SN)', 'J201': '53398-0471', 'J202': 'PREC003SAAN-RC',
    'J301': '692122030100', 'J311': '692122030100', 'J321': '105017-0001', 'J341': 'UJ2-ADH-1-TH', 'J401': '208658-1001',
    'J501': 'MDT420M01001', 'J701': 'JK0654219NL', 'J801': 'JK0654219NL', 'J901': 'PREC006SAAN-RC',
    'J1001': '1844252', 'J1002': '1844278', 'H501': '9774025243R', 'H201': '9774065151R', 'H202': '9774065151R',
    'SW101': 'TL3342F160QG/TR', 'SW102': 'TL3342F160QG/TR', 'SW103': 'TL3342F160QG/TR',
}
# extra orderable items that are not schematic symbols: (MPN, qty, page tab, for refs)
EXTRA = [('1840405', 1, '10 Industrial IO', 'J1001 plug'), ('1840421', 1, '10 Industrial IO', 'J1002 plug')]


def size_of(fp):
    n = fp.split(':', 1)[1]
    for k in ('0402', '0603', '0805', '1206', '1808', '7343'):
        if f'_{k}_' in n or f'-{k}-' in n or f'EIA-{k}' in n:
            return k
    if 'MiniMELF' in n:
        return 'MELF'
    return n


def pick(p):
    """Schematic part -> orderable MPN."""
    if p.ref in BYREF:
        return BYREF[p.ref]
    lib = p.sym.lib_id
    if lib == 'Device:R':
        return RES[(p.value, size_of(p.fp))]
    if lib in ('Device:C', 'Device:C_Polarized'):
        return CAP[(p.value, size_of(p.fp))]
    return BYVAL[p.value]


MOUSER = {'WGI210AT S LJXQ': 'https://www.mouser.in/ProductDetail/607-WGI210ATSLJXQ'}  # parts DigiKey India does not sell


def site(mpn):
    return 'mouser.in' if mpn in MOUSER else 'digikey.in'


def url(mpn):
    if mpn in MOUSER:
        return MOUSER[mpn]
    det = P[mpn][5]
    return DK + det if det else dk_search(mpn.split('/TR')[0] if mpn.endswith('/TR') else mpn)
