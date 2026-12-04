# Roboworks Jetson Orin Carrier Board — Design Specification

**Project:** RW-Vision Industrial AI Carrier Board ("JetsonPLC")  
**Revision:** 0.3 (Design Phase)  
**Date:** 28 November 2026  
**Author:** Krishna / Roboworks Automation  
**Target SOM:** NVIDIA Jetson Orin Nano 8GB (260-pin SODIMM), upgrade path to Orin NX 16GB  
**Co-processor:** Espressif ESP32-WROOM-32E

### Revision History

| Rev | Date | Changes |
|---|---|---|
| 0.1 | Apr 2026 | Initial specification |
| 0.3 | 28 Nov 2026 | **Parts changed so every IC is in stock** at DigiKey India (checked 28 Nov 2026), except the Intel I210, which comes from Mouser India. The BOM was redone with digikey.in links, stock and INR prices, plus Indian-shop alternatives. **LAN2 stays on the Intel I210, now the I210-AT** (`WGI210AT S LJXQ`, 0…+70 °C) bought from Mouser India: DigiKey does not sell the I210 and the I210-IT is on back-order at Mouser. The Rev 0.2 LAN2 sheet is unchanged and the I210-IT is a drop-in. (A LAN7430 version of the sheet was drawn and then dropped once the I210 was found at Mouser.) Other footprint changes: 3.3 V buck inductor → Vishay IHLP-2525, USB3-A → Würth 692122030100, J101 → 16 A screw terminal, RTC connector → JST BM02B (top entry), field PTCs → 2920 size. M.2 socket → Amphenol MDT420M01001 on the TE footprint (to be verified). Several same-footprint MPN swaps (see BOM "Changes" tab). |
| 0.2b | 27 Nov 2026 | M.2 Key E (WiFi/BT) removed — USB dongle instead. Added block diagram (schematic page 2, `docs/JetsonPLC_block_diagram.svg`) and per-page BOM (`docs/JetsonPLC_BOM_by_page.xlsx`). |
| 0.2 | 27 Nov 2026 | Schematic re-captured to this spec (§14). ESP32 replaces STM32 co-processor. Port set changed to 2× USB3 + 2× USB2 + 2× GbE, built around industrial cameras. USB3 camera ports moved to dedicated SoC root ports; USB5744 SuperSpeed hub replaced by a USB 2.0 hub. Second GbE changed from LAN7430 to Intel I210-IT. Input changed to external 5V/10A on a terminal block with eFuse. 3.3V rail resized to 6A. USB0 pin polarity corrected. Added camera interface requirements and schematic review findings (§14). |

---

## 1. Product Overview

![JetsonPLC block diagram](docs/JetsonPLC_block_diagram.svg)

Per-page bill of materials (Rev 0.3, with digikey.in links, stock and INR prices, Indian-shop alternatives and a "Changes" tab): [`docs/JetsonPLC_BOM_by_page.xlsx`](docs/JetsonPLC_BOM_by_page.xlsx).

An industrial-grade carrier board for NVIDIA Jetson Orin Nano/NX SOMs, designed as a "PLC with GPU" — an alternative to Advantech IPCs for AI-powered vision inspection. The board connects industrial machine-vision cameras over **GigE Vision** and **USB3 Vision**, handles deterministic 24V I/O and camera triggering through an **ESP32 co-processor**, and provides standard display, storage, wireless and debug interfaces on a single board for factory deployment.

### 1.1 Target Application

Mask R-CNN defect detection on 5MP industrial cameras (2448×2048 captured, resized to 1280×720 for inference, FP32 precision). Initial deployment: 2–4 cameras (any mix of GigE and USB3), scalable with Orin NX upgrade.

Target camera vendors: **Hikrobot** (MV-CS/CA series), **Baumer** (CX series: VCXG GigE / VCXU USB3), **Teledyne FLIR** (Blackfly S GigE / USB3).

### 1.2 External Interfaces

| Interface | Qty | Purpose / Notes |
|---|---|---|
| Gigabit Ethernet (RJ45 MagJack) | 2 | GigE Vision cameras, one camera per port (point-to-point). Jumbo frames, IEEE 1588 PTP. One port can serve as the plant network uplink. |
| USB 3.x Type-A (SuperSpeed) | 2 | USB3 Vision cameras. **Each port on its own SoC root port — no hub.** 0.9A VBUS per port. |
| USB 2.0 Type-A | 2 | Keyboard/mouse, USB storage, licence dongles, **USB WiFi/BT dongle** (if wireless is needed). Via USB 2.0 hub. |
| HDMI Type-A | 1 | Local display / HMI |
| M.2 Key M (2280) | 1 | NVMe SSD, PCIe Gen3 x4 — boot + image storage |
| Micro-USB-B | 1 | Recovery / flashing only |
| Debug UART header | 1 | Orin UART2 console |
| Industrial I/O terminals | 1 set | ESP32-driven: 4× 24V DI, 4× 24V DO, 2× camera trigger out, encoder input (proposed counts — see §8) |
| Power input | 1 | External 5V / 10A, 2-pin 5.08mm screw terminal (16A rated) |

### 1.3 Key Design Decisions

- **SOM:** Orin Nano 8GB for prototype, pin-compatible upgrade to Orin NX 16GB for production.
- **Power:** 5V-only input from an external 5V/10A (50W) supply. A 24V-input version is deferred: it would add a ~50W 24V→5V stage and its losses. Rev A takes regulated 5V.
- **Camera interfaces:** GigE Vision + USB3 Vision only. No MIPI CSI.
- **USB3 cameras on dedicated root ports:** camera vendors and the USB3 Vision ecosystem advise against hubs for U3V cameras (shared bandwidth, extra hop). Each USB3 port gets its own Orin USBSS lane and USB 2.0 companion.
- **Second Ethernet:** Intel I210 on PCIe (mature `igb` driver, jumbo frames, IEEE 1588). Rev 0.3 fits the **I210-AT** (`WGI210AT S LJXQ`, 0…+70 °C ambient) from Mouser India, because DigiKey does not sell the I210 and the industrial I210-IT is on back-order. The I210-IT is pin- and footprint-identical; fit it on boards that must run below 0 °C or above +70 °C. The LAN7430 is kept as a fallback only (see §4.3).
- **Co-processor:** ESP32-WROOM-32E on Orin UART1 for deterministic 24V I/O and hardware camera triggering. The Orin can reflash it in the field.
- **No on-board WiFi/BT:** M.2 Key E removed; wireless, if needed, through a USB dongle on a USB 2.0 port.
- **PCB:** 6-layer stackup, designed in KiCad. Board 140 × 128 mm. Parts on top, except the M.2 SSD socket and its capacitors on the bottom (§14.2). Enclosure interface: §14.3.

---

## 2. Interface Allocation Map

SODIMM pin numbers verified against P3768 reference schematic pages 4–6. Confirm all P/N assignments against the Orin Nano pinmux spreadsheet before layout.

| SOM Interface | SODIMM Pins | Assignment | Ref Page | Action |
|---|---|---|---|---|
| GbE MAC+PHY | MDI0 184/186, MDI1 190/192, MDI2 196/198, MDI3 202/204; LED_LINK 188, LED_ACT 194 | **LAN1** → RJ45 MagJack #1 | 19 | Keep |
| PCIE0 x4 | — | M.2 Key M → NVMe SSD | 21 | Keep |
| PCIE1 x1 | 167–175, 182, 183 | Unused (M.2 Key E removed) | 20 | NC |
| PCIE2 x1 (lane 0) | RX0 40/42, TX0 46/48, CLK_N 52 / CLK_P 54, RST* 219, CLKREQ* 221 | Intel I210-AT → **LAN2** → RJ45 MagJack #2 | 22 | Replace M.2 Key M [B] |
| PCIE2 lane 1 / PCIE3 | RX1 58/60, TX1 64/66, 223–229 | Unused | — | NC |
| USB1 (2.0) + USBSS0 | USB1 N 115 / P 117; USBSS0 RX 161/163, TX 166/168 | **USB3 camera port 1** (direct) | 14–15 | Changed — no hub |
| USB0 (2.0) + USBSS1 | USB0 N 109 / P 111; USBSS1 RX 39/41, TX 45/47 | **USB3 camera port 2** (direct). USB0 D+/D− shared with the recovery Micro-B through a 2:1 USB 2.0 switch | 13 | Changed — same USB0↔USBSS1 pairing as P3768's Type-C port |
| USB2 (2.0) | N 121 / P 123 | USB 2.0 hub (USB2514B) upstream | 14, 20 | Changed |
| USBSS2 | 51/53, 57/59 | Unused | — | NC |
| GPIO00 | 87 | `USB0_VBUS_DET*` (recovery Micro-B VBUS detect, as P3768) | 13 | Keep |
| GPIO02 / GPIO03 / GPIO05 / GPIO11 | 124 / 126 / 128 / 216 | Spare (were M.2 Key E sideband) | 20 | NC |
| GPIO04 | 127 | PWR_LED_CTRL | 4 | Keep |
| GPIO06 / GPIO07 / GPIO09 | 130 / 206 / 211 | ESP32_EN_CTRL / ESP32_BOOT_CTRL / ESP32_INT | — | New |
| GPIO08 / GPIO14 | 208 / 230 | FAN_TACH / FAN_PWM (as P3768) | 24 | Keep |
| GPIO10 | 212 | CAM_VBUS_FLT_N (both camera VBUS switches, open-drain) | — | New |
| GPIO01 / GPIO12 / GPIO13, CAN, SPI0/1, I2C0/1, I2S0, CSI, DSI, DP0 | — | Unused (no-connect) | — | — |
| UART0, I2S1 | 99–105, 220–226 | Unused (were M.2 Key E BT UART / PCM) | 20 | NC |
| UART1 | TXD 203, RXD 205, RTS 207, CTS 209 | ESP32 co-processor (1.8V ↔ 3.3V translator) | 23 | New |
| UART2 | TXD 236, RXD 238 | Debug console header | 24 | Keep |
| DP1 → HDMI | TXD0 63/65, TXD1 69/71, TXD2 75/77, TXD3 81/83; CEC 94; HPD 96; AUX_N(SDA) 98; AUX_P(SCL) 100 | HDMI Type-A | 17 | Simplify |
| CLK_32K_OUT | 210 | M.2 SUSCLK, both slots | 6, 20, 21 | Keep (no carrier oscillator) |
| I2C2 | SCL 232, SDA 234 | Not used in Rev A (no EEPROM — see §11.4) | 24 | Deferred |
| Control | MOD_SLEEP* 178, SHUTDOWN_REQ* 233, PMIC_BBAT 235, POWER_EN 237, SYS_RST* 239, FORCE_RECOVERY* 214, MODULE_ID 217 | Power/boot control | 4, 12, 24 | Simplify (§3.5) |
| VDD_IN | 251–260 | 5V system rail | 8 | Keep |
| CSI0–3 | — | Not used | 18 | Remove entirely |

---

## 3. Power Architecture

### 3.1 Design Philosophy

The reference design accepts 9–20V and uses multi-stage regulation (GS9230 bucks, CVM power mux). Rev A takes a regulated 5V/10A input, which removes reference pages 8 and 9. At 5V the currents are high, so connector, protection and copper sizing matter more than in the reference.

At 5V, the Orin Nano expects roughly 4.75–5.25V at the SODIMM pins. The input-to-SODIMM path (terminal → protection → VDD_IN pins) must drop **≤100 mV at 5A**.

### 3.2 Power Tree

```
External 5V / 10A (50W) supply
│
├─► 2-pin 5.08mm pluggable terminal block (rated ≥12A)   [no barrel jack: barrel jacks are ~5A max]
├─► TVS (5V working, ≥600W) to GND
├─► Reverse-polarity: LM74700-Q1 ideal-diode controller + CSD17573Q5B N-FET (1 mΩ)
├─► eFuse TPS259823ONRGER: OVLO 7.6V, UVLO ~4.3V (100k/38.3k), ILIM ~12A (120Ω), 2 ms ITIMER, IMON → ESP32 ADC
│
└─► VDD_5V_SYS  (bulk: 2× 220µF polymer + 2× 100µF polymer + 4× 22µF at SODIMM VDD_IN)
    │
    ├─► VDD_IN (SODIMM 251–260) ─► SOM PMIC
    │     3.0A @ 15W, 5.0A @ 25W
    │
    ├─► AP2112K-3.3 LDO (600mA) ─► VDD_3V3_AO   [ALWAYS ON while 5V present]
    │     ESP32, power-on logic (74LVC1G175/74LVC2G14), ISO1212 logic side, USB0 mux, MODULE_ID pull-up
    │
    ├─► TPS566231P sync buck, 6A, 3–18V in ─► VDD_3V3_SYS   [enabled by SYS_RESET* via SN74LV1T34]
    │     NVMe, I210-AT, USB2514B, translators, HDMI 3.3V switch — off while the module is off
    │     │
    │     └─► AP2127K-1.8 LDO (300mA) ─► VDD_1V8 (follows VDD_3V3_SYS)
    │           Module-side I/O of all translators/buffers → Hi-Z when the module is off (no back-powering)
    │
    ├─► USB VBUS current-limited switches
    │     2× USB3 camera ports: ≥1.0A limit each (TPS2069C-class)
    │     2× USB2 ports: ~0.6–1A limit each (TPS2065C-class), OC flags to USB2514B OCS inputs
    │
    ├─► HDMI +5V: TPS2069C ─► HDMI pin 18 (55mA min)
    │
    └─► Fan header (5V, PWM + tach)
```

**Removed vs. Rev 0.1:** the USB hub 1.1V/1.2V core rail (USB5744 dropped; USB2514B runs from 3.3V).

### 3.3 Power Budget (5V input)

| Load | Typical | Peak |
|---|---|---|
| Orin Nano 8GB, 15W mode | 3.0 A | 3.5 A |
| *(Orin Nano 25W Super / Orin NX 25W)* | *(5.0 A)* | *(5.5 A)* |
| 2× USB3 camera ports (≈3W typ, 4.5W max each) | 1.2 A | 1.8 A |
| 2× USB2 ports (0.5A each) | 0.2 A | 1.0 A |
| 3.3V rail via 90% buck (NVMe ≤2.5A, I210 ≈0.25A, hub, translators, misc) | 0.9 A | 2.6 A |
| ESP32 + always-on logic (AP2112K LDO from 5V) | 0.1 A | 0.4 A |
| Fan, HDMI 5V, LEDs | 0.3 A | 0.4 A |
| **Total, 15W mode** | **≈5.7 A** | **≈9.7 A** |
| **Total, 25W mode** | **≈7.7 A** | **≈11.7 A** |

**Conclusion:** 5V/10A supports 15W mode with all ports at full load. 25W mode fits typical loads but not a simultaneous worst case. Default production mode is **15W**. 25W/Super is allowed with the eFuse limit set accordingly, and only if USB and NVMe peaks are not expected to coincide.

**Orin NX note:** MAXN SUPER (40W) on Orin NX requires VDD_IN ≥ 8V, so a 5V-input board caps Orin NX at 25W. A 24V-input revision is needed to use 40W.

### 3.4 Power Mode Reference (Orin Nano 8GB, 5V input)

| Mode | TDP | VDD_IN Current | Use Case |
|---|---|---|---|
| 7W | 7W | ~1.4A | Development / idle |
| 15W | 15W | ~3.0A | **Default: AI inference** |
| 25W (Super) | 25W | ~5.0A | Optional, see budget above |

### 3.5 Power Sequencing and Control (Rev A)

- **Auto power-on:** POWER_EN (237) asserted by a supervisor/RC once VDD_5V_SYS (eFuse PG) and VDD_3V3_SYS (buck PG) are good. Follow the Orin Nano Design Guide auto-power-on circuit, including SHUTDOWN_REQ* (233) handling so the module can request power-off.
- **3.3V buck enable:** from eFuse power-good (replaces BUCK_3V3_EN from the P3768 button MCU, page 12). VDD_1V8 LDO enabled from 3.3V PG (as P3768 page 11).
- **Buttons:** SYS_RESET (to SYS_RST*, 239), FORCE_RECOVERY (to FORCE_RECOVERY*, 214), optional POWER button.
- **MODULE_ID (217):** strap per Design Guide / P3768 page 4.
- **PMIC_BBAT (235):** RTC backup coin cell, recommended for an industrial unit without guaranteed NTP.
- **MOD_SLEEP* (178):** gates the HDMI 3.3V switch (§6).
- Rev B option: move power management to the ESP32 (replacing P3768's EFM8 button MCU). This needs an always-on 3.3V rail for the ESP32 and a hardware auto-power-on fallback.

---

## 4. Component Selection

### 4.1 Regulators and Protection

| Function | Selection | Notes |
|---|---|---|
| Reverse polarity | LM74700-Q1 + CSD17573Q5B | Ideal-diode controller, near-zero drop at 10A |
| eFuse / OVP | **TPS259823ONRGER** (15A class) | OVLO 7.6V variant. RILIM 120Ω (≈12A typ, ≈10.6A min), EN divider 100k/38.3k, CITIMER 4.7nF, RIMON 887Ω, latch-off (RETRY_DLY = GND) |
| 5V → 3.3V | **TPS566231PRQFR** (6A, 3–18V in, 600kHz) | 90.9k/20k divider (VFB 0.6V), 2.2µH Vishay IHLP2525CZER2R2M01 (Isat 14A; Coilcraft XAL6030 is not on DigiKey), 4× 22µF out. Footprint downloaded from LCSC (C3190178) |
| 5V → 3.3V always-on | **AP2112K-3.3** (600mA) | ESP32 + power-on logic |
| 3.3V → 1.8V | AP2127K-1.8TRG1 | Keep from reference |
| Current monitoring (optional) | INA226 on 5V input → Orin I2C | Module already monitors VDD_IN internally; this adds total board current |

### 4.2 USB

| Function | Selection | Notes |
|---|---|---|
| USB 2.0 hub | **Microchip USB2514B(i)** | 4-port USB 2.0, 3.3V only (internal regulator), 24MHz crystal, QFN-36. Replaces USB5744. |
| USB0 2:1 switch | **onsemi FSUSB42** (USB 2.0 HS mux, stock KiCad symbol) | Routes USB0 to recovery Micro-B or camera port 2. Replaces TS3USB221A from Rev 0.2 draft |
| USB3 port ESD | TPD4EUSB30 (SS pairs + D+/D−) | Low-capacitance, place at connector |
| USB2 port ESD | TPD2EUSB30A (recovery port, camera D+/D−) / TPD4EUSB30 (stacked USB2 ports) | |
| VBUS switches | TPS2069C (camera ports), TPS2065C (USB2 ports) | Active-high EN; check current limit in datasheet |
| USB3 connectors | Single-port USB 3.x Type-A, through-hole, shielded | Prefer a screw-lock / retention option for vibration |

### 4.3 Second Ethernet Controller

| Option | Driver | Package | Supply | Notes |
|---|---|---|---|---|
| **Intel I210-AT / I210-IT** | `igb` (mainline) | QFN-64 9×9 | 3.3V + internal regulators | **Selected.** PCIe x1, jumbo frames, IEEE 1588, flashless iNVM mode (MAC programmed in iNVM). Widely used for GigE Vision. Rev 0.3 fits the **I210-AT** (0…+70 °C) from Mouser India: `WGI210AT S LJXQ`, Mouser 607-WGI210ATSLJXQ, 4,538 in stock, ₹1,002 at qty 1 (28 Nov 2026). The I210-IT (−40…+85 °C, `WGI210IT S LJXS`) is a drop-in once Mouser has stock. Do not use the I210-IS (SerDes/SGMII only, no copper PHY). DigiKey does not sell the I210. |
| Microchip LAN7430 | `lan743x` | QFN-48 | 3.3V | Fallback. In stock at DigiKey India, but there are reports on NVIDIA forums of driver crashes and packet loss on Orin custom carriers, and NVIDIA does not support the driver. A LAN7430 sheet was drawn for Rev 0.3 and dropped once the I210 was found at Mouser. |
| Realtek RTL8111H | `r8169` | QFN-32 | 3.3V | Low cost, less suited to high-rate GigE Vision |

### 4.4 HDMI

| Function | Selection |
|---|---|
| TMDS ESD | TPD4E05U06QDQARQ1 ×2 (Q1 grade of TPD4E05U06, same DQA package) |
| DDC level shifter | PCA9306 (pin-compatible with NLA9306; orientation per §6) |
| 3.3V / 5V switches | TPS2069C ×2 (active-high EN, no inverters); MOD_SLEEP* buffered by SN74LV1T34 |

### 4.5 Connectors

| Connector | Part (or equivalent) |
|---|---|
| 260-pin SODIMM | TE 2309413-1 (DDR4 SO-DIMM, 9.2mm) — symbol + footprint from Antmicro (Apache-2.0) |
| RJ45 MagJack ×2 | **Pulse JK0654219NL** (1000BASE-T, integrated magnetics + 2 LEDs). **Not** RJHSE-3381 (no magnetics, discontinued). |
| USB 3.x Type-A ×2 | Würth 692122030100 (single, shielded). Molex 48393-0001 is obsolete. |
| USB 2.0 Type-A ×2 | Same Sky (CUI) UJ2-ADH-1-TH (dual stacked) |
| HDMI Type-A | Molex 208658-1001 |
| Micro-USB-B | Molex 105017-0001 |
| M.2 Key M | Amphenol MDT420M01001 on the TE 1-2199230-6 footprint (Antmicro). **Verify the land pattern against Amphenol's drawing.** TE is out of stock until about 11 Dec 2026. |
| Power input | Same Sky TB007-508-02BE, 2-pin 5.08mm screw terminal, 16A. The Phoenix pluggable plug is out of stock. |
| Industrial I/O | Phoenix MC 1,5/6-G-3,5 (1844252) + MC 1,5/8-G-3,5 (1844278), with plugs 1840405 / 1840421 |
| RTC battery | JST BM02B-SRSS-TB (SH 1.0mm, top entry) |
| Fan | 4-pin (5V, GND, PWM, TACH) |

---

## 5. USB Architecture

### 5.1 Topology

The Orin Nano has 3× USB 2.0 (USB0–2) and 3× USBSS ports. Every USB3 connector needs a USBSS pair *and* a USB 2.0 companion. USB3 Vision cameras should not share a hub, so both camera ports take SoC root ports. The remaining low-bandwidth ports share a USB 2.0 hub.

```
SODIMM USB1 (2.0) + USBSS0 ──────────────────────────────► USB3 Type-A  CAM-USB1
SODIMM USBSS1 ───────────────────────────────────────────► USB3 Type-A  CAM-USB2 (SS pairs)
SODIMM USB0 (2.0) ──► FSUSB42 ────┬─(normal)─────────────► USB3 Type-A  CAM-USB2 (D+/D−)
                                  └─(Micro-B VBUS present)► Micro-USB-B  RECOVERY
SODIMM USB2 (2.0) ──► USB2514B hub ─┬─ DSP1 ─► USB 2.0 Type-A  USB-A  (keyboard / WiFi-BT dongle)
                                    ├─ DSP2 ─► USB 2.0 Type-A  USB-B
                                    ├─ DSP3 ─► disabled (strap)
                                    └─ DSP4 ─► disabled (strap)
USBSS2 ─► unused
```

### 5.2 USB0 Sharing (Recovery vs. Camera Port 2)

- The FSUSB42 select line is driven from the **Micro-B VBUS** through a 100k/100k divider and an NFET (SEL low = Micro-B). When a host PC is plugged in, USB0 goes to the Micro-B; otherwise it goes to camera port 2. No software is involved.
- `USB0_VBUS_DET*` (GPIO00, pin 87, active low, 1.8V) is pulled low by a second NFET from the same divider — the same GPIO P3768 uses for USB0 VBUS detection.
- In Linux, USB0 is configured as **OTG with role switching on VBUS**. This is the same arrangement P3768 uses for its Type-C port, which also pairs USB0 with USBSS1. Flashing tools (RCM and `l4t_initrd_flash.sh`) use device mode on USB0.
- While a recovery cable is attached, USB0 is in device mode, so camera port 2 is unavailable. Flashing is a service operation, so this is acceptable.

### 5.3 Camera Port Requirements

- **Bandwidth:** each USB3 camera port gets a full 5 Gb/s link (≈380–400 MB/s usable). Orin root ports are Gen2-capable; cameras run Gen1.
- **VBUS:** ≥0.9A per port, current-limited, OC flag to a GPIO.
- **Routing:** 85Ω differential SS pairs, 0.1µF AC caps on TX near the SODIMM, ESD at the connector, length-matched, kept away from the ESP32 antenna.
- **Cable:** passive USB3 ≤3m; use active/optical cables beyond that. USB is not galvanically isolated, so for long runs on machines with VFDs, prefer GigE.

### 5.4 Recovery Port

Micro-USB-B on USB0 via the switch. Pin polarity (corrected from Rev 0.1): **pin 109 = USB0_D_N, pin 111 = USB0_D_P**. Includes ESD, VBUS divider to USB0_VBUS_DET and the FORCE_RECOVERY button.

---

## 6. HDMI Display Output (Simplified)

The reference design (page 17) supports DP and HDMI through a PI3AUX221 AUX switch, a DP connector, an HPD inverter (U49) and extra ESD. Only HDMI is kept.

- **TMDS:** DP1_TXD0→HDMI D2, TXD1→D1, TXD2→D0, TXD3→CLK. 0.1µF AC caps, 499Ω 1% pull-downs switched by an NFET gated from VDD_3V3_HDMI (as reference), TPD4E05U06 ESD.
- **DDC (PCA9306):** VREF1 / SCL1 / SDA1 = **Orin side** (DP1_AUX_P = SCL, DP1_AUX_N = SDA), 3.3V. VREF2 + EN tied together, 200kΩ to 5V + 0.1µF; SCL2/SDA2 = connector side, 1.8kΩ pull-ups to HDMI +5V.
- **HPD:** connector HPD → 100k/100k divider → NFET → DP1_HPD with 10k pull-up to VDD_1V8. **DP1_HPD is inverted**, matching the reference (U50 HPD path + U49 inverter). Do not wire HPD directly.
- **Power switches (TPS2069C, active-high EN):** VDD_3V3_SYS → VDD_3V3_HDMI enabled by MOD_SLEEP*. VDD_5V_SYS → HDMI pin 18 enabled by VDD_3V3_HDMI. Check that 1.8V MOD_SLEEP* meets the EN V_IH; otherwise buffer it with a 1.8V-input buffer (e.g., SN74LV1T34).
- **CEC:** not connected in Rev A (HDMI pin 13 and SOM pin 94 left open). Add the P3768 CEC circuit (Q52/D85) later if needed.
- Connector mounting tabs to GND/shield.

---

## 7. Dual Ethernet / GigE Vision

### 7.1 LAN1: Built-in SOM GbE

MDI0–3 from the SODIMM go directly to a 1000BASE-T MagJack. Copy P3768 page 19, including the center-tap capacitors, Bob-Smith termination to CGND, LED resistors and the GND–CGND bridge.

### 7.2 LAN2: Intel I210-AT on PCIE2 x1

Follows Intel reference schematic 483190 (integrated regulators, flashless). The sheet is the Rev 0.2 I210-IT sheet; only the part number changed.

- **PCIe:** RX0 40/42 and TX0 46/48 with 0.1µF AC caps in both directions, REFCLK 52/54, PERST* 219 (100k pull-up), WAKE*. CLKREQ* 221 is tied low by a 0Ω resistor (REFCLK always on).
- **Power:** 3.3V only. The internal regulators make 1.5V and 0.9V (VDD1p5_OUT / VDD0p9_OUT feed the VDD1p5 / VDD0p9 pins), with a 39nF X7R capacitor between CTOP and CBOT placed at the IC. Decoupling: 22µF + 5× 0.1µF on 3.3V, and 10µF + 4× 0.1µF on each internal rail. LAN_PWR_GOOD is tied to 3.3V (internal power-on reset).
- **Bias and clock:** RSET 4.99k 1%, 25MHz crystal (Abracon ABM8-25.000MHZ-B2-T, CL 18pF) with 27pF load caps.
- **Straps and unused pins:** DEV_OFF* and the JTAG pins have 3.3k pull-ups. SMBus and the NC-SI inputs/outputs are tied off with 10k (NC_SI_ARB_IN pulled down). NVM_SI has a 33k pull-up and a DNP 3.3k pull-down (fit it to disable iNVM security). The SDP pins are not connected.
- **Flashless (iNVM), no SPI flash:** NVM_SK/SO/CS are not connected. The MAC address and LED configuration must be programmed into the iNVM (one-time programmable) before the board is used. A blank part enumerates as PCI ID 8086:1531 ("I210 unprogrammed"), and the stock `igb` driver does not bind to that ID. Program it with Intel's tools (EEUPDATE / LANConf, from Intel's Resource & Documentation Center), and get them before bring-up.
- **LEDs:** LED1 (pin 30) → MagJack LED1 (link/activity) and LED2 (pin 33) → MagJack LED2 (1000 Mb/s link), each 160Ω to 3.3V. LED0 is unused. The LED modes come from the iNVM.
- **MDI** to the second MagJack. Centre taps are decoupled only, as on LAN1.
- **Temperature grade:** the I210-AT is rated 0…+70 °C. The I210-IT (−40…+85 °C) has the same pinout and footprint.

### 7.3 GigE Vision Requirements

| Requirement | Design Response |
|---|---|
| One camera per port | Two independent MACs, no switch IC |
| Jumbo frames (MTU 9000) | I210 supports jumbo frames; verify built-in GbE MTU 9000 on JetPack |
| IEEE 1588 PTP | Both MACs support hardware timestamping (multi-camera sync) |
| Camera power | **No on-board PoE.** A 5V-input board cannot supply 2× 15W PoE from a 48V stage. Power cameras via external PoE injectors or 12–24V on the camera I/O cable. |
| Isolation | MagJacks with ≥1500 Vrms isolation; shield to CGND |
| Throughput | ≈115 MB/s per port (≈23 fps at 5MP Mono8) |

---

## 8. ESP32 Co-Processor (Industrial I/O + Camera Trigger)

### 8.1 Module

**ESP32-WROOM-32E** (ESP32-WROOM-32 is NRND). Use **ESP32-WROOM-32UE** (U.FL) if the board goes into a metal enclosure and wireless is needed. Wireless is not a requirement; the ESP32's role is deterministic I/O.

### 8.2 Connection to SOM

- **UART:** ESP32 UART0 (IO1 TXD0, IO3 RXD0, IO19 CTS, IO22 RTS) ↔ Orin UART1 (203/205/207/209) through 4× SN74LVC1T45 (fixed direction, VCCA = VDD_1V8, VCCB = VDD_3V3_AO). The RX line has a 1k series resistor so a USB-UART on the bring-up header can override it. UART0 is used so the same link serves both firmware updates and the runtime protocol.
- **Reset / boot control:** Orin GPIO06 / GPIO07 drive ESP32 **EN** and **IO0** through a 74LVC2G06 open-drain inverter powered from VDD_1V8 (GPIO high = pull low; 100k input pull-downs keep the ESP32 running while the Orin boots or is off). EN has a 10k pull-up + 1µF (Espressif RC delay); IO0 has a 10k pull-up. The Orin can reset the ESP32 and enter download mode, then reflash it with esptool.
- **Interrupt:** one ESP32 GPIO → translator → Orin GPIO (event/attention line).
- **Boot log:** IO15 pulled low to silence the ROM boot log on UART0.
- **Bring-up header:** 6-pin (3V3, GND, TXD0, RXD0, EN, IO0) for a USB-UART adapter.

### 8.3 Power and Layout

- 22µF + 0.1µF at the module's 3V3 pin; budget 500mA peaks.
- Antenna at the board edge with copper keep-out on all layers, away from the USB3 connectors and the USB dongle port.

### 8.4 Pin Rules

- **Strapping:** IO12 must be low at reset (high selects 1.8V flash → no boot); 10k pull-down. IO2 low/floating for download mode. IO0, IO2, IO5, IO12, IO15 are not used for field outputs.
- **IO6–IO11** (module pins 17–22) connect to internal flash. Never connect them; place no-connect flags.
- **IO34–IO39** are input-only with no internal pull-ups.
- **ADC2** is unavailable while WiFi is on.
- IO1, IO3, IO5, IO14, IO15 toggle during boot. Do not drive actuators from them. All output drivers default OFF (input pull-downs) while the ESP32 is in reset.

### 8.5 Proposed GPIO Map

| Function | ESP32 Pins | Notes |
|---|---|---|
| UART to Orin | IO1 (TX), IO3 (RX), IO19 (CTS), IO22 (RTS) | UART0 IOMUX default pins |
| 24V digital inputs DI1–DI4 | IO34, IO35, IO32, IO33 | From ISO1212 outputs |
| 24V outputs DO1–DO4 | IO25, IO26, IO27, IO13 | Drive opto LEDs (330Ω) |
| Camera trigger TRIG1–TRIG2 | IO18, IO23 | RMT/MCPWM for µs-accurate pulses |
| Board input current | IO36 (SENSOR_VP, ADC1) | eFuse IMON (887Ω → 0–3.3V = 0–15A) |
| 5V rail monitor | IO39 (SENSOR_VN, ADC1) | VDD_5V_SYS / 2 |
| Interrupt to Orin | IO4 | Via SN74LVC1T45 to GPIO09 |
| Status LED | IO21 | Blue LED |
| Spare | IO5, IO14, IO16, IO17 | Not connected |
| Strapping | IO0 (10k PU), IO2 (10k PD), IO12 (10k PD), IO15 (10k PD, silences boot log) | |

### 8.6 Industrial I/O (field side, isolated)

Field 24V is supplied by the plant on the I/O terminal block and is **galvanically isolated** from logic GND. It is not used to power the board.

- **Field supply (J1001):** 2.6A/33V PTC (Littelfuse 2920L260/33DR), SMBJ33A TVS, B540C (40V/5A) reverse-polarity diode → FIELD_24V_P; FIELD_GND coupled to chassis by 470pF/2kV.
- **Digital inputs (4, J1001):** IEC 61131-2 Type 3 sinking inputs, 2× ISO1212 (per TI Fig. 8-2: field input → RTHR 1k MELF → SENSE; SENSE → RSENSE 562Ω → IN; CIN 10nF to FGND; SUB pins left open).
- **Digital outputs (4, J1002-1..4):** **sinking (NPN-type), 0.5A**: TLP291-4 opto → IRLML2060 (60V) low-side NFET, 0.5A/60V PTC (2920L050DR), SS16 flyback diode to 24V. Load connects between J1002-7 (24V) and DOx.
- **Camera trigger outputs (2, J1002-5..6):** isolated open-collector (TLP291-4). Wire camera Line+ to J1002-7 (24V) and Line− to TRIGx.
- No encoder input in Rev A. Pluggable Phoenix MC 3.5mm terminals.

---

## 9. M.2 Slots

### 9.1 Key M (NVMe)

PCIE0 x4 per P3768 page 21: 0.22µF AC caps on TX, SUSCLK from CLK_32K_OUT (pin 210, as reference M2M0_SUSCLK_32KHZ), PERST*/CLKREQ*/PEWAKE* with pull-ups per reference. 3.3V decoupling: 2× 22µF + 100µF bulk + 0.1µF per supply pin group (SSDs draw 2–2.5A bursts).

### 9.2 Key E (WiFi/BT) — removed

Not fitted (decision 27 Nov 2026). If wireless is needed, use a USB WiFi/BT dongle on a USB 2.0 port; choose one with an in-kernel Linux driver for the JetPack kernel. PCIE1, UART0, I2S1 and GPIO02/03/05/11 are unused (no-connect).

---

## 10. PCB Design Specifications

### 10.1 Layer Stackup (6-Layer, based on NVIDIA P3768)

| Layer | Usage | Notes |
|---|---|---|
| TOP | Signal + components | High-speed diff pairs (USB3, PCIe), SOM connector fanout |
| L2 | Solid GND plane | Primary impedance reference for TOP |
| L3 | Signal | Inner routing, PCIe/USB3 overflow |
| L4 | Signal | Low-speed routing (I2C, SPI, UART, ESP32 connections) |
| L5 | Power/GND plane | 5V (10A) and 3.3V islands + GND fill |
| BOTTOM | Signal + M.2 SSD socket | Only the NVMe sheet (J501, H501, 13 capacitors) is on the bottom, as on the Antmicro and P3768 carriers; see §14.2 |

Target thickness: 1.57mm ±0.15mm. Material: FR-4 (Dk ≈ 4.2–4.5). **Use 2oz outer copper, or a wide L5 pour + TOP pour, for the 10A 5V input path.**

### 10.2 Impedance Targets

| Interface | Type | Target |
|---|---|---|
| USB 3.x SuperSpeed | Differential | 85Ω ±10% |
| PCIe Gen3 TX/RX | Differential | 85Ω ±10% |
| HDMI TMDS | Differential | 100Ω ±10% |
| GbE MDI pairs | Differential | 100Ω ±10% |
| USB 2.0 D+/D− | Differential | 90Ω ±10% |
| Single-ended control | Single-ended | 50Ω ±10% |
| I2C, SPI, UART, GPIO, power | — | No control needed |

### 10.3 Net Classes

| Net Class | Impedance | Applies To |
|---|---|---|
| PEXGEN4_SIGNALS | 85Ω diff | NVMe, I210 |
| USB3_SIGNALS | 85Ω diff | USBSS0, USBSS1 camera ports |
| USB_SIGNALS | 90Ω diff | All USB 2.0 |
| DP_HDMI_SIGNALS | 100Ω diff | HDMI TMDS |
| ETH_SIGNALS | 100Ω diff | Both RJ45 ports |
| 50OHM_NETCLASS | 50Ω SE | Select control signals |
| POWER_5V | Width for 10A | Input → eFuse → VDD_IN path |
| FIELD_24V | Creepage/clearance for isolation barrier | Industrial I/O field side |

### 10.4 Coexistence and EMI

1. Keep USB3 traces and connectors ≥25mm from the ESP32 antenna.
2. Metal-shielded USB connectors, shields to CGND.
3. Ground-stitching vias along all high-speed pairs and around connectors.
4. VBUS ferrites (BLM18PG121SN1D) on USB ports.
5. If a USB WiFi dongle is used, prefer 5 GHz and plug it into a USB 2.0 port away from the USB3 cameras (USB3 noise is strongest at 2.4 GHz).
6. Isolation barrier for field I/O: no copper crossing except the isolators; respect creepage.

---

## 11. Booting and BSP

### 11.1 Boot

The SOM boots from NVMe (M.2 Key M); the bootloader is in the module's QSPI. Flashing: connect the host PC to Micro-USB-B (this switches USB0 to the recovery connector), hold FORCE_RECOVERY, press SYS_RESET, flash with SDK Manager or `l4t_initrd_flash.sh`.

### 11.2 Device Tree / BSP Customization

- UPHY: PCIE0 x4, PCIE2 x1, USBSS0, USBSS1 (confirm a valid configuration in the pinmux spreadsheet).
- USB ports: USBSS0 ↔ USB1 (host); USBSS1 ↔ USB0 (OTG, role switch on VBUS detect, VBUS enable on GPIO00); USB2 → hub (host).
- PCIE2 x1 enabled for the I210 (`igb`); confirm `CONFIG_IGB` in the JetPack kernel. Program the iNVM (MAC address, LED modes) before first use — a blank I210 enumerates as 8086:1531 and `igb` will not bind (§7.2).
- UART1 for the ESP32; GPIOs for ESP32 EN / IO0 / interrupt.
- Disable CSI nodes. If no EEPROM: `cvb_eeprom_read_size = 0` in MB2 BCT.

### 11.3 Camera Host Tuning (Linux)

- USB3 Vision: raise `usbfs_memory_mb` (e.g., 1000) for multi-camera buffers.
- GigE Vision: MTU 9000 on both ports; increase `net.core.rmem_max` / `rmem_default`; set camera packet delay if frames drop.
- SDKs: Hikrobot MVS, Baumer neoAPI/GAPI and Teledyne Spinnaker all provide Linux ARM64 builds. Confirm the version that matches the JetPack Ubuntu release.

### 11.4 EEPROM

No carrier EEPROM in Rev A (I2C2 voltage domain to be confirmed first). Set `cvb_eeprom_read_size = 0` in the MB2 BCT.

---

## 12. Reference Design Page Disposition

| Page | Title | Action | Rationale |
|---|---|---|---|
| 1–3 | TOC, block diagram, power tree | Redesign | New architecture |
| 4–6 | SODIMM connector | Modify | Remove CSI/DP0/DSI, map per §2 |
| 7 | DC jack power path | **Replace** | Terminal block + LM74700 + TPS25982 |
| 8 | CVM power mux | **Remove** (keep VDD_IN caps) | 5V-only input |
| 9 | Pre-reg 5V DCDC | **Remove** | 5V supplied externally |
| 10 | Pre-reg 3.3V DCDC | **Replace** | 6A buck |
| 11 | 1V8 LDO & 3V3 AO | Simplify | Keep AP2127K-1.8; 3V3_AO tied to VDD_3V3_SYS |
| 12 | Button MCU | **Replace** | Auto-power-on + reset/recovery buttons |
| 13 | USB Type-C | **Replace** | Micro-B recovery + FSUSB42 USB0 switch + camera port 2 (USB0+USBSS1) |
| 14 | USB 3.1 hub | **Replace** | USB2514B USB 2.0 hub on USB2 |
| 15–16 | USB Type-A | **Redesign** | 2× USB3 direct (USBSS0, USBSS1) + 2× USB2 from hub |
| 17 | DisplayPort/HDMI | Simplify | HDMI only (§6) |
| 18 | Camera CSI | **Remove** | Not used |
| 19 | Ethernet | Keep | LAN1 |
| 20 | M.2 Key E | **Remove** | WiFi/BT via USB dongle on a USB 2.0 port |
| 21 | M.2 Key M [A] | Keep | NVMe |
| 22 | M.2 Key M [B] | **Replace** | Intel I210-AT + LAN2 MagJack |
| 23 | 40-pin GPIO header | **Replace** | ESP32 + UART translator + industrial I/O |
| 24 | Fan, debug, EEPROM | Simplify | Keep debug UART, fan, EEPROM footprint |
| 25 | Mechanical | Modify | New form factor, DIN-rail/enclosure mounting |

---

## 13. Essential Documentation

| Document | Purpose | Priority |
|---|---|---|
| Orin NX/Nano Product Design Guide (DG-10931-001) | Pin mux, power sequencing, USB/PCIe config | **Read first** |
| Pin and Function Names Guide (DA-11434-001) | Pin cross-reference | Essential |
| Pinmux spreadsheet | UPHY lane allocation | Essential |
| P3768 carrier schematic | Reference implementation | Reference |
| Thermal Design Guide | Heatsink, placement | Important |
| Intel I210 datasheet, reference schematic 483190 and iNVM programming tool (EEUPDATE / LANConf) | LAN2 | Essential |
| Microchip USB2514B datasheet + EVB | USB 2.0 hub | Essential |
| Espressif ESP32-WROOM-32E datasheet + hardware design guidelines | Co-processor | Essential |
| Camera vendor hardware manuals (Hikrobot, Baumer, FLIR) | I/O pinout, trigger levels, power | Important |

---

## 14. Schematic Status (Rev 0.3, 28 Nov 2026)

The schematic was re-captured to this specification. All Rev 0.1 sheet bugs from the review are resolved by the re-capture: SODIMM fully wired, single global GND, consistent net names, WiFi PCIe lanes, W_DISABLE FETs, HDMI 5V/enable logic/DDC orientation, gigabit MagJacks, SUSCLK from CLK_32K_OUT.

| Sheet (file) | Content |
|---|---|
| Root (`jetson.kicad_sch`) | J1 SODIMM (8 units), every pin labelled; 98 unused pins marked no-connect |
| Power (`Power.kicad_sch`) | 5V input, LM74700, TPS259823 eFuse, TPS566231P 3.3V, AP2112K always-on 3.3V, AP2127K 1.8V, power-on flip-flop, buttons, RTC battery, LED, test points |
| System (`System.kicad_sch`) | Fan, debug UART2 header, 32 kHz SUSCLK buffer (M.2 Key M), shared pull-ups |
| USB (`USB3.1.kicad_sch`) | 2× USB3 camera ports (direct), FSUSB42 recovery mux + Micro-B, USB2514B hub (DN3/DN4 disabled), 2× USB2 ports, VBUS switches, ESD |
| HDMI (`HDMI.kicad_sch`) | TMDS AC coupling + switched 499Ω terminations, ESD, PCA9306 DDC, HPD, power switches |
| NVMe (`NVMe.kicad_sch`) | M.2 Key M, PCIE0 x4 |
| BlockDiagram (`BlockDiagram.kicad_sch`) | Top-level block diagram (page 2; source `docs/JetsonPLC_block_diagram.svg`) |
| LAN1_GbE (`Gbe.kicad_sch`) | On-module GbE → Pulse JK0654219NL |
| LAN2_I210 (`LAN2_I210.kicad_sch`) | Intel I210-AT per Intel reference 483190 (same circuit as Rev 0.2; the I210-IT is a drop-in) |
| ESP32 (`esp32wroom.kicad_sch`) | ESP32-WROOM-32E, UART/INT translators, reset/boot control, bring-up header |
| IndustrialIO (`IndustrialIO.kicad_sch`) | Field 24V input, 4× ISO1212 inputs, 4× sinking outputs, 2× trigger outputs |

**Checks run:** KiCad ERC 0 violations; netlist exported with kicad-cli and every one of 1540 intended pin connections verified; every footprint resolves in the stock or registered libraries.

**Libraries added** (registered in the global KiCad tables; originals backed up as `*.before-roboworks`):
- `D:/Footprint/antmicro/` — Jetson Orin SODIMM and M.2 Key M/E symbols + footprints (Antmicro, Apache-2.0)
- `D:/Footprint/TPS25982/` — TPS25982 symbol/footprint/3D (LCSC C2876709, pin types corrected)
- `D:/Footprint/TPS566231/` — TPS566231P footprint/3D (LCSC C3190178)
- `D:/Footprint/LAN7430/` — LAN7430 symbol generated from datasheet Table 3-1 (fallback only; not used by the current schematic)

**Style note:** sheets are generated "netlist style" — every pin connects through a label or power symbol at the pin end. Electrically complete; tidy placement is left for manual clean-up.

### 14.1 Items to Verify Before Layout

- TPS25982: dVdt capacitor value (10nF placeholder — datasheet §8.2.2.5), confirm RILIM 120Ω margin against the 10A adapter.
- LM74700: VCAP capacitor reference (ANODE vs GND) per datasheet typical application.
- TPS566231P: EN threshold with SN74LV1T34 drive; check the 2.2µH / 4× 22µF choice against Table 7-2.
- Power-on logic: confirm SHUTDOWN_REQ* is high/Hi-Z while the module is off (Antmicro uses the same topology); confirm the module accepts 3.3V on POWER_EN.
- I210:
  - NC_SI_ARB_IN termination (10k pull-down used).
  - iNVM programming flow: get Intel's programming tool before bring-up. A blank part shows as 8086:1531 and `igb` does not bind until it is programmed.
  - `CONFIG_IGB` in the JetPack kernel.
  - Footprint: KiCad `QFN-64-1EP_9x9mm_P0.5mm_EP3.4x3.4mm` (the stock footprint made for the I210). Check the exposed-pad size against the package drawing in the Intel datasheet.
  - Temperature: the I210-AT is rated 0…+70 °C ambient. Fit the I210-IT if the enclosure can go outside that range.
- M.2: compare Amphenol MDT420M01001's recommended PCB layout with the TE 1-2199230-6 footprint (pads, pegs, hold-downs), or use the TE part once it is back in stock. Also confirm, from the connector drawing, which side the card enters, the 80 mm socket-to-standoff distance used in the placement, and that a 2.5 mm standoff matches the connector's seating height.
- New footprints since Rev 0.2:
  - Vishay IHLP-2525 (L101)
  - Würth USB3-A (J301/J311: SMD signal pins + THT shell)
  - CUI TB007 screw terminal (J101)
  - JST BM02B top-entry (J102)
  - 2920 PTCs (F1001, F1011–F1014)
  - Würth WA-SMSI M2 SMT standoff (H501), which replaces the pad-less antmicro M.2 outline footprint
  - Würth WA-SMSI M2.5 × 6.5 mm module standoffs (H201, H202, new parts, tied to GND)
- USB2514B: straps (CFG_SEL = 00, NON_REM = 00, port 4 disabled via 10k pull-ups on DM4/DP4), 1MΩ across the 24MHz crystal.
- ISO1212: RTHR is a 0.25W MELF; keep 4mm between field-side high-voltage pads and the IC.
- I2C2 voltage domain (for a future EEPROM); built-in GbE MTU 9000 on JetPack; valid UPHY configuration in the pinmux spreadsheet.
- PCB: initial placement is done (§14.2). The schematic-parity check is clean; nothing is routed yet.

### 14.2 PCB Placement (Rev 0.3, placement v2, 29 Nov 2026)

`jetson.kicad_pcb` holds the placement of all 378 footprints, plus 4 M3 mounting holes (MH1–MH4). It keeps the 6-layer stackup from §10.1 and is a starting point for layout. The first, all-top placement (160 × 135 mm, 28 Nov) was replaced.

**Reference designs used:**
- **Antmicro `jetson-orin-baseboard`** (open source, Apache-2.0, KiCad 9, 8 layers, 120 × 60 mm). It uses the same SODIMM socket (TE 2309413-1), the same M.2 socket footprint and the same Würth spacers.
- **NVIDIA P3768**, the Orin Nano dev-kit carrier. Its standoffs and module mounting holes are tied to GND.

**Why the M.2 SSD is on the bottom side:** both references put the M.2 Key M socket on the bottom. Doing the same:
- removes a 30 mm-wide column from the top side;
- shortens the PCIe traces to about 30 mm;
- lets the SSD dump heat into the enclosure floor instead of sitting in the module heatsink's exhaust.

Only the NVMe sheet (J501, the H501 standoff and 13 capacitors) is on the bottom, so the second side is one small reflow pass. Everything else is on top.

- **Board:** 140 × 128 mm, 2 mm corner radius.
  - M3 holes: MH1 (4, 4) and MH2 (136, 4) at the top corners. MH3 (4, 89) and MH4 (136, 89) sit just above the two RJ45s, which fill the bottom corners.
  - Coordinates are from the board's top-left corner, y down.
- **Bottom edge (data I/O), left → right:** LAN2 RJ45, USB3 CAM2, HDMI, Micro-B recovery, 2× USB2 stacked, USB3 CAM1, LAN1 RJ45. This follows the SODIMM pin order. Connector fronts are flush with the board edge.
- **Top edge (all wiring terminals):** J1001 (24 V + DI), J1002 (DO + triggers), the ESP32 (antenna at the edge), and J101 (5 V in).
  - The 5 V input moved to the top edge, so all screw and plug terminals are on one face.
  - The isolated I/O circuits sit behind the field terminals.
- **Right column:** the 5 V chain (J101 → TVS → ideal-diode FET → eFuse → bulk caps) runs down to the SODIMM VDD_IN end. The 3.3 V buck and LDOs sit next to it, and the POWER / RESET / RECOVERY buttons are on the edge.
- **Left column:** the I210 next to the LAN2 RJ45, plus the debug-UART header.
- **SODIMM (J1):** origin (70, 80), rotated 180°. The module lies over the area above the connector.
  - **Module standoffs:** H201 at (101.8, 45.9) and H202 at (38.2, 45.9), Würth 9774065151R (M2.5 × 6.5 mm). They are ±31.8 mm from the socket centre and 34.08 mm towards the module, copied from Antmicro's board. Confirm against NVIDIA's module drawing.
  - **Module area:** a footprint keep-out rule area on the top (tracks, vias and pours are still allowed).
- **M.2 2280 (J501, bottom side):** placed in the same position relative to the SODIMM as on Antmicro's board (offset 27.88 / 2.73 mm, mirrored for our 180° SODIMM). The card runs towards +x to the H501 standoff 79.84 mm away, and the card area is a bottom-side footprint keep-out.
- **Support parts** were placed automatically next to the pins they connect to. Decoupling capacitors are spread across their IC's power pins.
- **DRC:**
  - No courtyard overlaps and no keep-out violations.
  - Schematic parity is clean.
  - Remaining errors are inside footprints and depend on the rules, which are still defaults:
    - Fine-pitch pads (SODIMM, M.2, PCA9306, FSUSB42) are 0.15–0.199 mm apart, against a 0.2 mm default clearance.
    - The ESP32 ground pad has 0.2 mm vias, against a 0.3 mm minimum drill.
    - Each Würth spacer has a pad-to-hole error inside its own land pattern.
    - One M.2 locating-peg hole lands under the SODIMM housing; Antmicro has the same arrangement. Check that the peg doesn't stick out above the board.
  - Set the net classes and fab rules (§10.3) before routing.
- **To check:**
  - Which side J101's wires enter. The placement assumes the footprint's −y side, facing the top edge.
  - The ≥4 mm creepage on the isolated I/O (§14.1).
  - Which side the M.2 card enters the socket (§14.1).

### 14.3 Enclosure Interface (design the enclosure to this PCB)

Drawing: `docs/JetsonPLC_mechanical.pdf` (A3; outline, holes, connector cut-outs, operator items). 3D: `docs/JetsonPLC_PCB_3D.step`.

| Item | Spec | Basis |
|---|---|---|
| PCB | 140 × 128 × ~1.67 mm (6-layer), R2 corners | Placement v2 |
| Mounting | 4× M3 at (4, 4), (136, 4), (4, 89), (136, 89). Boss Ø ≤ 6 mm | Pad keep-out Ø 9 mm |
| Space **below** the PCB | **Minimum 7 mm, recommended 10 mm** boss height | Bottom envelope ≈ 4.8 mm: SSD on 2.5 mm standoff + 0.8 mm card + ≤ 1.5 mm parts. Tantalum cap 3.2 mm, through-hole leads ≤ 1.9 mm. Antmicro uses 6.5 mm spacers. 10 mm leaves room for an SSD heat-spreader or a 3–5 mm thermal pad to a metal floor. |
| SSD thermal | Optional thermal pad from the SSD (x 47–125, y 66–88, bottom side) to the floor | NVMe throttles at about 70 °C |
| Module support | Optional posts under H201/H202 on the bottom side: not fixed, with a recess for the M2.5 screw tip | Carries heatsink weight under vibration |
| Space **above** the PCB | Over the module: **≥ 45 mm placeholder** until the heatsink/fan is chosen. Elsewhere ≥ 20 mm. | Module PCB sits 6.5 mm up and the SODIMM socket is 9.2 mm tall. Tallest connectors: stacked USB2 ≈ 16, RJ45 13.9 (datasheet) / 15.0 (model), terminal ≈ 12 mm |
| Walls | Inner wall 0.5 mm from the PCB edge. Cut-outs = connector body + 0.5 mm per side, using the vendor STEP models | Connector fronts are flush with the PCB edge |
| Top wall | Openings for the Phoenix MC 1,5 plugs (6 and 8 pin) and 5 V screw-terminal wiring. Keep field wiring apart from data cables. | IEC 61131-2 practice |
| Antenna | If Wi-Fi/BT is used, no metal wall at the top edge over x ≈ 68–117 | ESP32 PCB antenna |
| Operator | SW101 POWER (134.9, 59.9), SW102 RESET (134.9, 67.9), SW103 RECOVERY (134.9, 77.1): top-actuated, so use lid plungers. LEDs D104 (119.9, 55.4) and D901 (120.4, 13.4): light pipes. | |
| Internal access | Debug UART J202 (31.6, 41.4), ESP32 prog J901 (96.8, 29.6), fan J201 (76.5, 34.4), RTC battery lead J102 (123.8, 90.0) | |
| Chassis | MH1–MH4 have no net yet. For a metal enclosure, decide whether to bond them to CGND. | |

The STEP has no models for the SODIMM, the M.2 socket, the USB-A ×3, the Micro-B, J101, the PTCs or the I210. Add the vendor STEP files, plus NVIDIA's module and heatsink STEP, in CAD. Heights marked ≈ above are datasheet estimates; confirm them from those models.

---

## 15. Estimated BOM Cost (Per Prototype Unit, rough)

| Category | Approximate Cost |
|---|---|
| Jetson Orin Nano 8GB SOM | $200 |
| PCB fabrication (6-layer, impedance-controlled, 2oz outer, 5 boards) | $60–90 per board |
| Intel I210-AT (₹1,002 at qty 1, Mouser India) | $12 |
| USB2514B + FSUSB42 + USB ESD + VBUS switches | $6 |
| Power: LM74700 + FET, TPS259823, TPS566231P, 2 LDOs, bulk caps | $9 |
| Connectors (SODIMM, HDMI, 4× USB-A, 2× RJ45 MagJack, 2× M.2, Micro-B, terminals) | $25 |
| ESP32-WROOM-32E + translators | $5 |
| Industrial I/O (2× ISO1212, 2× TLP291-4, NFETs, PTCs, TVS, terminals) | $12–15 |
| Passives, misc. ESD | $10 |
| NVMe SSD (256GB) | $25 |
| USB WiFi/BT dongle (optional) | $10 |
| SMT assembly (small batch) | $40–80 |
| **Total per prototype unit (with SOM)** | **≈ $420–490** |

---

## 16. Timeline

| Phase | Duration | Deliverable |
|---|---|---|
| Schematic capture in KiCad | 3–4 weeks | Complete schematic, ERC clean |
| Design review + component procurement | 1–2 weeks | BOM finalized, parts ordered |
| PCB layout | 4–5 weeks | Gerbers with impedance control |
| DRC review + fab order | 1 week | PCBs ordered |
| Assembly + bring-up | 2–3 weeks | Power-on, boot, flash |
| BSP customization + driver testing | 2–3 weeks | All interfaces functional, ESP32 reflash from Orin |
| Vision pipeline integration | 2–3 weeks | Mask R-CNN on 2 GigE + 2 USB3 cameras |
| **Total** | **~4–5 months** | **Validated working prototype** |

---

*Rev 0.1 generated from Roboworks × Claude brainstorming sessions, April 2026. Rev 0.2 updated after schematic review, November 2026. Rev 0.3: in-stock parts for DigiKey India, 28 Nov 2026.*
