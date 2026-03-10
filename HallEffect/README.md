# Lily58 Hall Effect (HE)

A hall effect switch adaptation of the Lily58 split ergonomic keyboard, based on the Lily58 Pro V2 design.

## Overview

This variant replaces the traditional mechanical Cherry MX-style switches with **analog hall effect switches** (e.g., Gateron KS-20, Wooting Lekker, or similar MX-compatible hall effect switches). Hall effect switches use a magnet and a Hall sensor to detect key travel position as an analog voltage, enabling advanced features like:

- **Adjustable actuation points** — set per-key trigger depth in firmware
- **Rapid trigger** — re-trigger on direction change without returning to reset point
- **Analog input** — use keys as analog axes for gaming
- **No contact bounce** — magnetic sensing has zero debounce delay

## Architecture Changes from Pro V2

### Switch Scanning: Diode Matrix → Analog Multiplexers

The original Lily58 Pro V2 uses a traditional **diode matrix** (5 rows × 6 columns) where each mechanical switch is paired with a diode for ghost-free digital scanning.

Hall effect switches output an **analog voltage** proportional to magnet proximity, so the diode matrix is replaced with **analog multiplexers**:

```
Original Pro V2:                    Hall Effect Version:

  COL0  COL1  COL2  ...              +3.3V ──┬──┬──┬── ...
   │     │     │                             │  │  │
   ┤     ┤     ┤                            [HE][HE][HE]
  SW──D──┤    SW──D──┤                       │  │  │
   │     │     │                     OUT ────┤  │  │
  ROW0───┴─────┴───                          │  │  │
                                    MUX1 ◄───┴──┴──┴── C0..C15
                                      │
                                     COM ──► ADC0 (GPIO26)

                                    MUX2 ◄──── C0..C12
                                      │
                                     COM ──► ADC1 (GPIO27)
```

### Component Summary (per half)

| Component | Original (Pro V2) | Hall Effect Version |
|---|---|---|
| Switches | 29× Cherry MX (2-pin) | 29× Hall Effect (3-pin: VCC, GND, Signal) |
| Diodes | 29× 1N4148W (SOD-123) | **Removed** — not needed |
| Analog Muxes | None | 2× CD74HC4067 (TSSOP-24) |
| Decoupling Caps | ~20× 100nF | ~50× 100nF (added per-switch caps) |
| MCU | RP2040 | RP2040 (same) |
| Flash | W25Q128JVS | W25Q128JVS (same) |
| Regulator | AP2112K-3.3 | AP2112K-3.3 (same) |
| USB | USB-C | USB-C (same) |
| Split Comm | TRRS (UART) | TRRS (UART, same) |
| OLED | 4-pin I2C | 4-pin I2C (same) |

### MCU Pin Assignment (Left Half)

| GPIO | Function | Notes |
|---|---|---|
| GPIO0 | MUX_S0 | Mux address bit 0 (shared) |
| GPIO1 | MUX_S1 | Mux address bit 1 (shared) |
| GPIO2 | MUX_S2 | Mux address bit 2 (shared) |
| GPIO3 | MUX_S3 | Mux address bit 3 (shared) |
| GPIO4 | MUX1_EN | Enable mux 1 (active low) |
| GPIO5 | MUX2_EN | Enable mux 2 (active low) |
| GPIO6 | I2C1_SDA | OLED display data |
| GPIO7 | I2C1_SCL | OLED display clock |
| GPIO8 | UART1_TX | Split keyboard TX |
| GPIO9 | UART1_RX | Split keyboard RX |
| GPIO10 | LED_DATA | WS2812 LED chain (optional) |
| GPIO11-19 | Available | For future features |
| GPIO20 | USB_BOOT | Boot button |
| GPIO23 | SPLIT_HAND | Left/right detection |
| GPIO26 | ADC0 / MUX1_COM | Analog input from multiplexer 1 |
| GPIO27 | ADC1 / MUX2_COM | Analog input from multiplexer 2 |
| GPIO28 | ADC2 | Available analog input |

### Switch-to-Multiplexer Mapping

**MUX1 (U4)** — 16 channels via ADC0:
| Channel | Key Position |
|---|---|
| C0 | Row0, Col0 |
| C1 | Row0, Col1 |
| C2 | Row0, Col2 |
| C3 | Row0, Col3 |
| C4 | Row0, Col4 |
| C5 | Row0, Col5 |
| C6 | Row1, Col0 |
| C7 | Row1, Col1 |
| C8 | Row1, Col2 |
| C9 | Row1, Col3 |
| C10 | Row1, Col4 |
| C11 | Row1, Col5 |
| C12 | Row2, Col0 |
| C13 | Row2, Col1 |
| C14 | Row2, Col2 |
| C15 | Row2, Col3 |

**MUX2 (U5)** — 13 channels via ADC1:
| Channel | Key Position |
|---|---|
| C0 | Row2, Col4 |
| C1 | Row2, Col5 |
| C2 | Row3, Col0 |
| C3 | Row3, Col1 |
| C4 | Row3, Col2 |
| C5 | Row3, Col3 |
| C6 | Row3, Col4 |
| C7 | Row3, Col5 |
| C8 | Row4, Col0 |
| C9 | Row4, Col1 |
| C10 | Row4, Col2 |
| C11 | Row4, Col3 |
| C12 | Row4, Col4 |

## Scanning Algorithm

The firmware scans all 29 keys per half by:

1. **Select channel** — Set GPIO0-3 to the target mux channel (0-15)
2. **Enable mux** — Pull MUX1_EN (GPIO4) LOW to activate MUX1
3. **Read ADC** — Sample ADC0 (GPIO26) for the selected channel's voltage
4. **Disable mux** — Pull MUX1_EN HIGH
5. **Repeat** for MUX2 via ADC1 (GPIO27) with MUX2_EN (GPIO5)

With the RP2040's ADC at 500ksps and 16+13 = 29 channels, a full scan takes ~60μs, enabling scan rates well over 8kHz.

```c
// Pseudocode for scanning one half
for (int ch = 0; ch < 16; ch++) {
    set_mux_address(ch);         // GPIO0-3
    gpio_put(MUX1_EN, 0);       // Enable MUX1
    delayMicroseconds(2);        // Settling time
    values[ch] = adc_read(0);   // Read ADC0
    gpio_put(MUX1_EN, 1);       // Disable MUX1
}
for (int ch = 0; ch < 13; ch++) {
    set_mux_address(ch);         // GPIO0-3
    gpio_put(MUX2_EN, 0);       // Enable MUX2
    delayMicroseconds(2);        // Settling time
    values[16 + ch] = adc_read(1); // Read ADC1
    gpio_put(MUX2_EN, 1);       // Disable MUX2
}
```

## PCB Design Notes

### Power Distribution
- Hall effect switches draw ~5-10mA each (vs. ~0mA for mechanical switches)
- 29 switches × 10mA = 290mA worst case per half
- AP2112K-3.3 supplies up to 600mA — sufficient margin
- Each switch has a local 100nF decoupling capacitor
- Ground plane on back copper recommended for clean ADC readings

### Signal Integrity
- Keep analog signal traces (switch outputs to mux inputs) away from digital noise sources
- Use ground fills around the ADC input traces
- Place mux decoupling capacitors close to VCC pins
- Consider series resistors (100Ω) on mux address lines to reduce switching noise

### Physical Compatibility
- Switch footprint maintains MX-compatible mounting (center post, alignment pins)
- 19.05mm (3/4") key spacing preserved
- Plate mount compatible with standard 14mm square cutouts
- Hotswap socket pads on back copper for 3-pin hall effect sockets

## File Structure

```
HallEffect/
├── README.md                          # This file
├── Lily58_HE.kicad_pro               # KiCad project file
├── Lily58_HE.kicad_sch               # Main schematic
├── lib/
│   └── Lily58_HE.kicad_sym           # Custom symbol library
│       ├── HallEffect_Switch_3pin    # Hall effect switch symbol
│       └── CD74HC4067                # 16-ch analog multiplexer
└── Lily58_HE-footprint.pretty/
    └── HallEffect_MX_Hotswap.kicad_mod  # MX-compatible 3-pin footprint
```

## Bill of Materials (per half)

| Qty | Reference | Value | Package | Description |
|---|---|---|---|---|
| 1 | U1 | RP2040 | QFN-56 | Dual-core ARM Cortex-M0+ MCU |
| 1 | U2 | AP2112K-3.3 | SOT-23-5 | 3.3V LDO regulator (600mA) |
| 1 | U3 | W25Q128JVS | SOIC-8 | 128Mbit QSPI flash |
| 2 | U4, U5 | CD74HC4067 | TSSOP-24 | 16-channel analog multiplexer |
| 29 | HE1-HE29 | Hall Effect Switch | MX-compatible | Gateron KS-20 or similar |
| 1 | J1 | USB-C | SMD | USB Type-C receptacle |
| 1 | J2 | OLED Header | 4-pin | I2C OLED display connector |
| 1 | J3 | TRRS Jack | TH | 3.5mm 4-pole audio jack |
| 1 | Y1 | 12MHz | HC49/SMD | Crystal oscillator |
| ~35 | C1-C35 | 100nF | 0402/0603 | Decoupling capacitors |
| 3 | C36-C38 | 10uF | 0805 | Bulk capacitors |
| 2 | C39, C40 | 20pF | 0402 | Crystal load capacitors |
| 1 | C41 | 1uF | 0402 | USB PHY capacitor |
| 3 | R1-R3 | 4.7kΩ-10kΩ | 0402 | Pull-up resistors |
| 2 | R4, R5 | 5.1kΩ | 0402 | USB CC resistors |
| 2 | R6, R7 | 27Ω | 0402 | USB series resistors |
| 1 | SW1 | Reset | 6mm | Tactile reset button |
| 1 | SW2 | Boot | 6mm | USB boot button |

## Firmware Compatibility

This design requires custom firmware support for analog scanning. Compatible frameworks:
- **QMK** with custom analog matrix driver
- **ZMK** with custom sensor driver
- **KMK** (CircuitPython) with analog multiplexer module
- **Custom RP2040 firmware** using Pico SDK ADC + DMA

## License

Same license as the original Lily58 project.
