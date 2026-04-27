# Roboworks Jetson Orin Carrier Board — Design Specification

**Project:** RW-Vision Industrial AI Carrier Board  
**Revision:** 0.1 (Design Phase)  
**Date:** April 2026  
**Author:** Krishna / Roboworks Automation  
**Target SOM:** NVIDIA Jetson Orin Nano 8GB (260-pin SODIMM), upgrade path to Orin NX 16GB

---

## 1. Product Overview

An industrial-grade carrier board for NVIDIA Jetson Orin Nano/NX SOMs, designed as a "PLC with GPU" — an alternative to Advantech IPCs for AI-powered vision inspection systems. The board integrates machine vision camera interfaces (GigE + USB3), industrial 24V digital I/O via an STM32 co-processor, dual Gigabit Ethernet, and standard display/debug interfaces in a single board suitable for factory deployment.

### 1.1 Target Application

Mask R-CNN defect detection on 5MP industrial cameras (2448×2048 captured, resized to 1280×720 for inference, FP32 precision). Initial deployment: 2–4 cameras, scalable to 6 with Orin NX upgrade.

### 1.2 Key Design Decisions

- **SOM:** Orin Nano 8GB for prototype, pin-compatible upgrade to Orin NX 16GB for production
- **Power:** 5V-only input from external 40W adapter (eliminates HV power mux)
- **Camera Interface:** GigE Vision + USB3 (no MIPI CSI — not used in Indian factory environments)
- **PCB:** 6-layer stackup, designed in KiCad
- **Industrial I/O:** STM32 co-processor connected via UART1 for deterministic 24V I/O control

---

## 2. Interface Allocation Map

| SOM Interface | Assignment | Reference Design Page | Action |
|---|---|---|---|
| Built-in GbE MAC+PHY | LAN Port 1 → RJ45 #1 | Page 19 | Keep |
| PCIE0 x4 | M.2 Key M → NVMe SSD | Page 21 | Keep |
| PCIE1 x1 | M.2 Key E → WiFi/BT module | Page 20 | Keep |
| PCIE2 x1 (TX0/RX0/CLK) | LAN7430 → RJ45 #2 | Page 22 | Replace M.2 with soldered LAN7430 |
| PCIE2 x1 (TX1/RX1) | Unconnected | — | Remove |
| USB0 (2.0 only) | Micro USB-B recovery/debug | Page 13 | Replace Type-C with Micro-B |
| USB1 (2.0) + USBSS0 | USB5744 hub upstream | Page 14 | Replace RTS5420 with USB5744 |
| Hub DSP1–DSP4 | 4× USB 3.0 Type-A ports | Pages 15–16 | Keep both pages (all 4 ports) |
| USB2 (2.0) | M.2 Key E WiFi/BT | Part of page 20 | Keep |
| USBSS1 | Free (was Type-C) | — | Unconnected |
| USBSS2 | Free (was Type-C) | — | Unconnected |
| UART1 | STM32 co-processor (via level shifter) | — | New addition |
| UART2 | Debug console header | Page 24 | Keep |
| DP1/HDMI | HDMI Type-A connector | Page 17 | Simplify (HDMI only) |
| CSI0–3 | Not used | Page 18 | Remove entirely |
| I2C2 | EEPROM (optional, NO STUFF initially) | Page 24 | Keep footprint, don't populate |

---

## 3. Power Architecture

### 3.1 Design Philosophy

The reference design accepts 9–19V and uses complex multi-stage regulation (GS9230 buck converters, CVM power mux). By choosing 5V-only input from a regulated adapter, we eliminate approximately 50 components across pages 7, 8, and 9 of the reference design.

### 3.2 Power Tree

```
5V / 8A DC Adapter (40W, barrel jack)
│
├─► Reverse polarity MOSFET + Bulk caps (100µF tantalum × 2 + 22µF ceramic × 4)
│   │
│   ├─► VDD_IN (SODIMM pins 251–260) ─► SOM internal PMIC
│   │   Direct 5V, no regulator. ~3A at 15W mode, up to 5A at 25W Super mode.
│   │
│   ├─► TPS563202 (5V → 3.3V, 3A sync buck) ─► VDD_3V3_SYS
│   │   │   Powers: USB hub, WiFi M.2, NVMe M.2, Ethernet ICs, level shifters, STM32
│   │   │
│   │   ├─► AP2127K-1.8TRG1 (3.3V → 1.8V, 300mA LDO) ─► VDD_1V8
│   │   │   Powers: Level shifters (TXB0108/TXB0302), EEPROM, debug UART shifter
│   │   │
│   │   └─► TPS62080 or equivalent (3.3V → 1.1V, 1.2A sync buck) ─► VDD_AV10_HUB
│   │       Powers: USB5744 hub core voltage only
│   │
│   └─► USB VBUS (5V via AP22811 load switches) ─► 4× USB Type-A ports
│       ~0.5A per port max, total ~2A
│
└─► 3V3_AO rail: Tied directly to VDD_3V3_SYS (no separate LDO needed
    for always-on industrial system)
```

### 3.3 Power Budget

| Rail | Consumer | Current | Source |
|---|---|---|---|
| 5V → VDD_IN | SOM (15W mode) | 3.0A | Direct from adapter |
| 5V → USB VBUS | 4× USB ports (cameras + peripherals) | 2.0A max | Via load switches |
| 5V → 3.3V buck | 3.3V rail consumers | ~1.5A input | TPS563202 |
| 3.3V → 1.8V LDO | Level shifters, debug | ~0.2A | AP2127K |
| 3.3V → 1.1V buck | USB hub core | ~0.5A | TPS62080 |
| **Total from adapter** | | **~6A @ 5V = 30W** | **40W adapter gives 2A headroom** |

### 3.4 Power Mode Reference (Orin Nano 8GB)

| Mode | TDP | VDD_IN Current | GPU Perf | Use Case |
|---|---|---|---|---|
| 7W | 7W | ~1.4A | Reduced | Development/idle only |
| 15W (MAXN) | 15W | ~3.0A | Full (40 TOPS) | **Target: AI inference** |
| 25W (Super) | 25W | ~5.0A | Boosted (67 TOPS) | Future, needs 5A VDD_IN path |

---

## 4. Component Selection and Alternatives

### 4.1 Regulators

| Function | NVIDIA Reference IC | Status | Our Selection | Package | Notes |
|---|---|---|---|---|---|
| 19V→5V main buck | GS9230NVTQ-R | **ELIMINATED** | Not needed (5V adapter) | — | Saves ~40 components |
| 5V→3.3V buck | GS9230NVTQ-R | Unavailable | **TPS563202DDCR** (TI) | SOT-563 | 3A sync buck, $0.50, WEBENCH design tool available |
| 3.3V→1.8V LDO | AP2127K-1.8TRG1 | **Available** | AP2127K-1.8TRG1 (Diodes Inc) | SOT-23-5 | Keep as-is from reference design |
| 5V→3.3V always-on | GS7116S5-ADJ-R | Unavailable | **ELIMINATED** | — | Tie 3V3_AO to VDD_3V3_SYS |
| 3.3V→1.1V hub core | GS7303ACTD-R | Unavailable | **TPS62080DSGT** (TI) | SOT-23-6 | 1.2A sync buck, adjustable to 1.1V |

**Alternative 3.3V buck options (if TPS563202 unavailable):**
- MP2315GJ (MPS) — 3A sync buck, SOT23-8, widely available in India
- AP3418KTR (Diodes Inc) — 2A sync buck, SOT23-5
- TPS54302DDCR (TI) — 3A sync buck with internal compensation
- AMS1117-3.3 (LDO fallback) — only if 3.3V current is under 800mA, wastes 1.36W as heat

**Do NOT use LM2596** — obsolete, non-synchronous, 150kHz switching, huge TO-263 package, ~75% efficiency. Modern sync bucks are 90%+ efficient in packages 1/10th the size.

### 4.2 USB Hub

| Option | Ports | Package | SPI Flash Required | Availability | Status |
|---|---|---|---|---|---|
| RTS5420-GR (Realtek) | 4-port USB 3.2 Gen2 | QFN-88 | Yes (mandatory) | **Not available** | Reference design IC |
| **USB5744 (Microchip)** | 4-port USB 3.2 Gen1 | **QFN-56** | Optional (internal defaults) | **In stock Digikey** | **SELECTED** |
| GL3523 (Genesys Logic) | 4-port USB 3.2 Gen1 | QFN-64 | Yes | Limited | Alternative |
| VL822 (VIA Labs) | 4-port USB 3.2 Gen1 | QFN-76 | Yes | Moderate | Alternative |

**USB5744 advantages:** Works with internal defaults (no SPI flash for basic hub operation), 56-pin QFN is smaller than RTS5420's 88-pin, Microchip has excellent distribution, evaluation board with schematics available (EVB-USB5744), industrial temp variant available (-40°C to +85°C).

**Key difference from RTS5420:** The USB5744's pinout and register configuration are completely different. You cannot copy pages 14–16 verbatim — the hub IC page must be redesigned using Microchip's USB5744 reference design / evaluation board schematics as the starting point. The downstream port connections (Type-A connectors, ESD protection, load switches) remain largely the same.

### 4.3 PCIe-to-GbE Bridge (Second Ethernet Port)

| Option | Interface | Integrated PHY | Package | Supply | Availability |
|---|---|---|---|---|---|
| **LAN7430 (Microchip)** | PCIe 3.1 x1 @ 2.5GT/s | **Yes** (10/100/1000) | **QFN-48** (7×7mm) | 3.3V single supply | **In stock** |
| RTL8111H (Realtek) | PCIe Gen1 x1 | Yes (10/100/1000) | LQFP-64 | 3.3V + 1.5V | Available |
| Intel I210-AT | PCIe Gen1 x1 | Yes (10/100/1000) | QFP-64 | 3.3V | Expensive, ~$8 |

**LAN7430 advantages:** Integrated voltage regulators (needs only 3.3V input), integrated PHY (no external PHY chip), integrated OTP (no mandatory EEPROM), excellent Microchip documentation and design files, automotive-grade variant available, Linux driver mainlined (`lan743x` kernel module). IEEE 1588 timestamping support is a bonus for future industrial synchronization needs.

**Pin mapping confirmed:** LAN7430 PCIe x1 interface maps directly to Orin's PCIE2 x1 lanes:
- SODIMM pins 52/54 (PCIE2_CLK) → LAN7430 PCIE_CLKP/CLKN
- SODIMM pins 46/48 (PCIE2_TX0) → LAN7430 PCIE_TXP/TXN
- SODIMM pins 40/42 (PCIE2_RX0) → LAN7430 PCIE_RXP/RXN
- SODIMM pin 219 (PCIE2_RST) → LAN7430 PERST_N
- SODIMM pin 221 (PCIE2_CLKREQ) → LAN7430 CLKREQ_N

### 4.4 HDMI Load Switch

| NVIDIA Reference | Status | Replacement Options |
|---|---|---|
| GS7612S5MC-R | Unavailable | **AP22802AW5-7** (Diodes Inc, SOT-23-5) — load switch with OCP |
| | | **TPS22918DBVR** (TI, SOT-23-5) — 2A load switch |
| | | **Ferrite bead + 100mA polyfuse** — simplest option for HDMI 5V (only 55mA needed) |

### 4.5 Connectors

| Connector | Reference Part | Replaceable With |
|---|---|---|
| HDMI Type-A | AC3168-0011-008-HH (Amphenol) | Molex 2086581051, Amphenol 10029449-001RLF, Wurth 651019111422 |
| USB Type-A dual stacked | G3509CE04C-008-H | Any standard dual-stacked USB3.0 Type-A receptacle |
| Micro USB-B (recovery) | Standard | Molex 1050170001, Amphenol 10118194-0001LF |
| RJ45 MagJack (×2) | G7412CE04K-004-H | Any GbE RJ45 with integrated magnetics and LED |
| M.2 Key M | 1-2199230-5 (TE) | Standard 77-pin M.2 Key M connector |
| M.2 Key E | 2199230-4 (TE) | Standard 67-pin M.2 Key E connector |
| 260-pin SODIMM | DDR4 SO-DIMM socket | Must match NVIDIA specification exactly |
| DC barrel jack | 2DC-0005B206F | Standard 5.5×2.1mm or 5.5×2.5mm barrel jack |

---

## 5. USB Architecture Detail

### 5.1 Why a Hub Is Required

The Orin Nano provides 3× USB 2.0 and 3× USBSS ports. Each physical USB 3.0 Type-A connector requires BOTH a USB 2.0 pair AND a USBSS pair wired together. After allocating USB0 for recovery and USB2 for WiFi/BT, only one USB 2.0 port (USB1) remains free — supporting only one USB 3.0 port without a hub.

The USB5744 hub takes one upstream connection (USB1 2.0 + USBSS0 SuperSpeed) and provides four complete downstream ports, each with independent USB 2.0 + USB 3.0 signaling.

### 5.2 USB Signal Routing

```
SODIMM USB1_AP_P/N (2.0) ──► USB5744 USP_DP/DN (upstream 2.0)
SODIMM USBSS0_TX/RX (SS) ──► USB5744 USP_TX/RX (upstream SS)

USB5744 DSP1 (2.0 + SS) ──► USB Type-A Port 1 (cameras)
USB5744 DSP2 (2.0 + SS) ──► USB Type-A Port 2 (cameras)
USB5744 DSP3 (2.0 + SS) ──► USB Type-A Port 3 (peripherals)
USB5744 DSP4 (2.0 + SS) ──► USB Type-A Port 4 (peripherals)

SODIMM USB0_AP_P/N (2.0) ──► Micro USB-B (recovery/flashing only)
SODIMM USB2_AP_P/N (2.0) ──► M.2 Key E WiFi/BT module
```

### 5.3 USB Type-A Connector Wiring

The dual-stacked USB Type-A connector (e.g., G3509CE04C-008-H) has 9 pins per port:
- Front 4 pins: VBUS, D- (USB 2.0), D+ (USB 2.0), GND
- Rear 5 pins: GND_DRAIN, SSTX-, SSTX+, SSRX-, SSRX+ (SuperSpeed)

Both USB 2.0 and USB 3.0 must be wired for the port to function with all device types. USB 2.0 devices only touch the front 4 pins physically (shorter plug). USB 3.0 devices have a longer plug that contacts all 9 pins.

### 5.4 Recovery/Debug USB (Replacing Type-C)

The NVIDIA reference design uses a complex USB Type-C circuit (page 13) with:
- FUSB301 Type-C controller (CC detection)
- PI3DBS12212A USB3 mux (lane flipping for reversible connector)
- Multiple ESD arrays
- ~20 components total

**Our replacement:** A simple Micro USB-B connector wired to USB0 (2.0 only):
- USB0_AP_P (SODIMM pin 109) → ESD → Micro-B D+
- USB0_AP_N (SODIMM pin 111) → ESD → Micro-B D-
- VBUS → voltage divider → USB0_VBUS_DET*
- FORCE_RECOVERY button + SYS_RESET button

Total: ~5 components. Recovery mode is USB 2.0 only — SuperSpeed is not needed for flashing.

---

## 6. HDMI Display Output (Simplified)

### 6.1 What Was Removed from Reference Design (Page 17)

| Component/Block | Function | Action |
|---|---|---|
| PI3AUX221ZTAEX (U50) | DP/HDMI AUX channel switch | **Removed** — only one connector |
| GS7612S5MC-R (U10) | DP connector 5V load switch | **Removed** — no DP connector |
| DisplayPort connector (J8) | 20-pin DP receptacle | **Removed entirely** |
| SN74LVC1G04 (U49) | HPD inversion logic | **Removed** — direct HPD connection |
| DP-mode detection resistors | Dual-mode switching | **Removed** |
| Second set of ESD arrays | DP connector protection | **Removed** |

### 6.2 What Remains (HDMI-Only Circuit)

- 4× TMDS differential pairs: SODIMM → 0Ω series resistors (optional) → ESD (TPD4E02B04DQAR) → HDMI connector
- DDC (I2C for EDID): DP1_AUX_P/N → 47kΩ pull-ups to 3.3V → ESD → HDMI pins 15/16
- HPD: DP1_HPD → 100kΩ pull-down to GND → HDMI pin 19
- CEC: Optional — simple transistor level shifter or omit for industrial use
- 5V power: VDD_5V_SYS → ferrite bead or AP22802 load switch → HDMI pin 18 (55mA for monitor EDID)
- Physical connector: HDMI Type-A receptacle (19-pin, shielded, right-angle SMD)

Approximate component count: 15–20 components (vs. 60+ in reference design page 17).

---

## 7. Dual Ethernet Architecture

### 7.1 LAN Port 1: Built-in SOM GbE

The Orin Nano/NX has an integrated GbE MAC and PHY. The MDI differential pairs (GBE_MDI0–3) come directly from the SODIMM connector to the RJ45 MagJack with integrated magnetics. No external PHY or controller IC needed. Copy page 19 of the reference design.

### 7.2 LAN Port 2: LAN7430 via PCIe

The Microchip LAN7430 connects to the PCIE2 x1 interface (SODIMM pins 40–54), replacing the second M.2 Key M slot from page 22. The LAN7430 has an integrated PHY, so its MDI outputs connect directly to a second RJ45 MagJack.

**LAN7430 power:** Single 3.3V supply. Internal switching regulator and LDO generate 1.2V core voltage. No external regulators needed.

**Linux driver:** `lan743x` module, mainlined in kernel. Should be available in JetPack's kernel.

---

## 8. STM32 Co-Processor (Industrial I/O)

### 8.1 Connection to SOM

UART1 from SODIMM (pins 203/205 TX/RX, optionally 207/209 RTS/CTS) connects through a TXB0104 bidirectional level shifter (1.8V SOM ↔ 3.3V STM32) to the STM32G4's UART peripheral.

**Why UART1:** UART0 is used by WiFi/BT Bluetooth HCI. UART2 is the debug console. UART1 is routed to the 40-pin GPIO header in the reference design — since we're eliminating that header, UART1 is available.

### 8.2 STM32 Responsibilities

- 24V digital inputs (via optocouplers, e.g., TLP290-4) → GPIO expander or direct GPIO
- 24V digital outputs (via optocoupler-isolated MOSFET drivers) → rejection valves, solenoids
- Deterministic timing for inspection reject signals
- CommandEnvelope protocol communication with Orin over UART

---

## 9. PCB Design Specifications

### 9.1 Layer Stackup (6-Layer, Based on NVIDIA P3768 Reference)

| Layer | Usage | Notes |
|---|---|---|
| TOP | Signal + components | High-speed diff pairs (USB3, PCIe), SOM connector fanout |
| L2 | Solid GND plane | Primary impedance reference for TOP |
| L3 | Signal | Inner routing, PCIe/USB3 overflow from TOP |
| L4 | Signal | Low-speed routing (I2C, SPI, UART, STM32 connections) |
| L5 | Split Power/GND plane | 5V, 3.3V power islands + GND fill |
| BOTTOM | Signal + components | Power supply, industrial I/O, terminal blocks |

Target thickness: 1.57mm ±0.15mm  
Material: FR-4 (manufacturer's standard, Dk ≈ 4.2–4.5)

### 9.2 Impedance Targets

| Interface | Type | Target | Trace Width (calculate per manufacturer stackup) |
|---|---|---|---|
| USB 3.2 SuperSpeed | Differential | 85Ω ±10% | ~0.10mm trace, ~0.12mm gap (varies by stackup) |
| PCIe Gen3 TX/RX | Differential | 85Ω ±10% | Same as USB3 |
| HDMI TMDS | Differential | 100Ω ±10% | ~0.10mm trace, ~0.22mm gap |
| GbE MDI pairs | Differential | 100Ω ±10% | Same as HDMI |
| USB 2.0 D+/D- | Differential | 90Ω ±10% | Forgiving, ~0.10mm trace |
| Single-ended control | Single-ended | 50Ω ±10% | ~0.10mm on outer, ~0.09mm on inner layers |
| I2C, SPI, UART, GPIO, power | None | No control needed | Standard trace widths |

### 9.3 Impedance Calculation Workflow

1. Get manufacturer's standard 6-layer stackup (layer thicknesses, Dk values)
2. Calculate trace widths using Saturn PCB Toolkit (free) or JLCPCB impedance calculator
3. Cross-check with KiCad's built-in PCB Calculator (TransLine → Coupled Microstrip)
4. Create KiCad net classes: USB3_SS, PCIE, USB2, HDMI, ETH, SE_50, DEFAULT

### 9.4 Net Classes from Reference Design

| Net Class Label | Meaning | Impedance | Applies To |
|---|---|---|---|
| PEXGEN4_SIGNALS | PCIe Gen3/4 diff pairs | 85Ω differential | NVMe, LAN7430, WiFi M.2 PCIe |
| USB3_SIGNALS | USB 3.2 SuperSpeed | 85Ω differential | Hub upstream/downstream SS pairs |
| USB_SIGNALS | USB 2.0 | 90Ω differential | All USB 2.0 D+/D- |
| DP_HDMI_SIGNALS | HDMI TMDS | 100Ω differential | HDMI data and clock lanes |
| ETH_SIGNALS | GbE MDI pairs | 100Ω differential | Both RJ45 ports |
| 50OHM_NETCLASS1/2 | Controlled SE | 50Ω single-ended | Select control signals |
| DAP_SIGNALS | Audio I2S | Grouped routing | Not impedance-critical |
| CSI_NCLS | Camera CSI | Not used | Remove from design |

---

## 10. Schematic Reading Guide (NVIDIA Reference Design)

### 10.1 Cross-Reference Notation

Format: `PAGE.ROW COLUMN DIRECTION`

Example: `20.2C>` means signal continues on page 20, row 2, column C, going out (>).

- Rows: 1–5 (top to bottom, marked on page edges)
- Columns: A–H (left to right, marked on page edges)
- Directions: `>` = output, `<` = input, `<>` = bidirectional

### 10.2 "NO STUFF" / "DNI" Components

Footprint exists on PCB but component is intentionally not soldered. Used for multi-SKU support, optional features, and debug provisions. On your custom board, simply omit footprints for features you won't use.

### 10.3 "PCB CO-LAYOUT"

Components marked must be placed physically adjacent on PCB layout (within 2–3mm). Critical for: series components on high-speed pairs, decoupling caps near switching regulators, and bypass caps near IC power pins.

---

## 11. Booting and BSP

### 11.1 Boot Requirements

The SOM boots from NVMe SSD via M.2 Key M. The bootloader resides in onboard QSPI flash (on the SOM module itself). No external boot ROM, BIOS, or flash memory needed on the carrier board.

**For initial flashing:** Connect host PC (running Ubuntu) to Micro USB-B port, hold FORCE_RECOVERY button, release SYS_RESET, flash JetPack image via NVIDIA SDK Manager.

### 11.2 BSP Customization Required

After first boot (which uses P3768 default device tree), create a custom device tree:
- Enable PCIE2 x1 for LAN7430
- Configure UPHY lane mapping (USBSS0 for hub, PCIE2 x1 for GbE)
- Disable unused CSI nodes
- Configure UART1 for STM32 communication
- If no EEPROM: set `cvb_eeprom_read_size = 0` in MB2 BCT file

### 11.3 EEPROM

Optional AT24C02D I2C EEPROM for carrier board identification. Skip for prototype (add footprint, mark NO STUFF). Add for production to enable auto-detection of board configuration.

---

## 12. Reference Design Page Disposition

| Page | Title | Action | Rationale |
|---|---|---|---|
| 1 | Table of Contents | Redesign | New TOC for our board |
| 2 | Block Diagram | Redesign | Updated block diagram |
| 3 | Power Tree | Redesign | Simplified 5V-only tree |
| 4 | SODIMM Connector 1/3 | Modify | Remove unused signal routing |
| 5 | SODIMM Connector 2/3 | Modify | Remove CSI references |
| 6 | SODIMM Connector 3/3 | Modify | Remove unused DP/DSI |
| 7 | DC Jack Power Path | **Replace** | Simple 5V barrel jack + protection |
| 8 | CVM Power Mux | **Remove** | Not needed with 5V-only input |
| 9 | Pre-Reg 5V DCDC | **Remove** | 5V comes directly from adapter |
| 10 | Pre-Reg 3.3V DCDC | **Replace** | TPS563202 circuit (much simpler) |
| 11 | 1V8 LDO & 3V3 AO | **Simplify** | Keep AP2127K for 1.8V, eliminate 3V3_AO LDO |
| 12 | Button MCU | **Simplify** | Auto-power-on circuit (or keep EFM8 for graceful shutdown) |
| 13 | USB Type-C | **Replace** | Micro USB-B (~5 components vs ~20) |
| 14 | USB3.1 Hub | **Redesign** | USB5744 replaces RTS5420 |
| 15 | USB3.1 Type-A [A] | Keep | First pair of USB ports |
| 16 | USB3.1 Type-A [B] | Keep | Second pair of USB ports (now keeping all 4) |
| 17 | DisplayPort/HDMI | **Simplify** | HDMI-only (~15 components vs ~60) |
| 18 | Camera CSI | **Remove** | Not using CSI interface |
| 19 | Ethernet | Keep | Built-in GbE port 1 |
| 20 | M.2 Key-E WiFi/BT | Keep | WiFi/BT module |
| 21 | M.2 Key-M NVMe [A] | Keep | NVMe SSD slot |
| 22 | M.2 Key-M NVMe [B] | **Replace** | LAN7430 GbE controller (soldered) |
| 23 | 40-Pin GPIO Header | **Replace** | STM32 co-processor + UART level shifter |
| 24 | Fan, Debug, EEPROM | **Simplify** | Keep debug UART + fan, simplify EEPROM |
| 25 | Mechanical | Modify | Updated mounting for new form factor |

**New pages to add:**
- STM32 co-processor + 24V industrial I/O (optocouplers, terminal blocks)
- LAN7430 PCIe GbE controller + second RJ45
- 24V input protection section (if adding industrial 24V→5V in the future)

---

## 13. WiFi + USB 3.0 Coexistence

USB 3.0 SuperSpeed signaling at 5GHz creates EMI in the 2.4GHz WiFi band. Mitigation:

1. **Physical separation:** Place M.2 Key E WiFi module on opposite side of board from USB Type-A connectors (minimum 20–25mm between USB3 traces and WiFi antenna feed)
2. **USB connector shielding:** Use metal-shielded USB Type-A connectors, grounded to PCB GND plane
3. **Ground stitching:** Dense ground vias around USB5744 hub IC footprint
4. **Ferrite beads:** BLM18PG121SH1D on each USB3 port's VBUS line
5. **Prefer 5GHz WiFi:** USB3 interference is strongest in 2.4GHz band

Refer to NVIDIA Product Design Guide Chapter 18 for detailed layout guidelines.

---

## 14. Essential NVIDIA Documentation

| Document | Purpose | Priority |
|---|---|---|
| Product Design Guide (DG-10931-001) | Pin mux, power sequencing, USB/PCIe config | **Read first** |
| Pin and Function Names Guide (DA-11434-001) | Cross-reference chip/module/carrier pin names | Essential |
| Pinmux Spreadsheet (Excel) | Configure UPHY lane allocation | Essential |
| Carrier Board Specification (P3768) | Reference schematic implementation details | Reference |
| Thermal Design Guide | Heatsink requirements, component placement | Important |
| Supported Components List | Validated part numbers | Reference |
| Jetson Linux Developer Guide | BSP customization, device tree | For software |

All available from: developer.nvidia.com/embedded/downloads (free registration required)

---

## 15. Estimated BOM Cost (Per Prototype Unit)

| Category | Approximate Cost |
|---|---|
| Jetson Orin Nano 8GB SOM | $200 (₹16,500) |
| PCB fabrication (6-layer, impedance-controlled, 5 boards) | $50–80 per board (₹4,000–6,600) |
| USB5744 hub IC | $2 (₹165) |
| LAN7430 GbE controller | $4 (₹330) |
| TPS563202 + TPS62080 regulators | $2 (₹165) |
| Connectors (HDMI, USB×2, RJ45×2, M.2×2, SODIMM, barrel jack) | $20 (₹1,650) |
| ESD protection, level shifters, passives | $15 (₹1,250) |
| STM32G4 + industrial I/O components | $10 (₹830) |
| NVMe SSD (256GB) | $25 (₹2,070) |
| WiFi/BT M.2 module | $15 (₹1,250) |
| SMT assembly (per board, small batch) | $40–80 (₹3,300–6,600) |
| **Total per prototype unit (with SOM)** | **~$400–450 (₹33,000–37,000)** |

At production volumes (100+ units), carrier board cost (excluding SOM) drops to approximately $80–120 per board.

---

## 16. Timeline

| Phase | Duration | Deliverable |
|---|---|---|
| Schematic capture in KiCad | 3–4 weeks | Complete schematic with all sections |
| Design review + component procurement | 1–2 weeks | BOM finalized, parts ordered |
| PCB layout | 4–5 weeks | Gerbers with impedance control |
| DRC review + fab order | 1 week | PCBs ordered (7–14 day lead time) |
| Assembly + bring-up | 2–3 weeks | First power-on, boot validation |
| BSP customization + driver testing | 2–3 weeks | All interfaces functional |
| Vision pipeline integration | 2–3 weeks | Mask R-CNN running on 4 cameras |
| **Total** | **~4–5 months** | **Validated working prototype** |

---

*Document generated from Roboworks × Claude brainstorming sessions, April 2026.*
