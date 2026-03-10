# Lily58 Hall Effect Migration - Final Completion Checklist

This document outlines the manual steps required in the KiCad GUI to finalize the transition from mechanical switches to Hall Effect (HE) analog sensing.

## 1. PCB Synchronization
- [ ] Open `Pro_V2/Pro_V2.kicad_pcb`.
- [ ] Press **F8** (Update PCB from Schematic).
- [ ] **Crucial Settings**: 
    - [x] Re-link footprints to schematic symbols based on reference designators.
    - [x] Replace footprints with those specified in the schematic.
    - [x] Delete footprints with no symbols (this removes the 1N4148 diodes).
- [ ] **Verify**: Ensure 58 `DRV5053_MX` footprints are now centered at (0,0) and the USB-C connectors have replaced the TRRS jacks.

## 2. Electrical Connectivity (Schematic)
- [ ] **Power Rails**:
    - [ ] Bulk-connect `Pin 1` of all `SW1-SW58` to the `+3.3V` net.
    - [ ] Bulk-connect `Pin 3` of all `SW1-SW58` to the `GND` net.
- [ ] **Analog Signal Mapping**:
    - [ ] Connect `Pin 2` (OUT) of each sensor to a unique Global Label (e.g., `HE_OUT1` through `HE_OUT58`).
    - [ ] Map these labels to the inputs (S0-S15) of the four `74HC4067` multiplexers.
- [ ] **Mux Control**:
    - [ ] Verify `S0-S3` are tied to RP2040 GPIOs 2, 3, 4, 5.
    - [ ] Connect Mux `COM` pins to RP2040 `GPIO 26` (ADC0) and `GPIO 27` (ADC1).

## 3. Physical Routing (PCB Editor)
- [ ] **Cleanup**: Run `Edit -> Cleanup Tracks and Vias` to purge the legacy matrix traces that are no longer connected.
- [ ] **Copper Zones**:
    - [ ] **Top Layer**: Create a `+3.3V` power plane covering the switch area.
    - [ ] **Bottom Layer**: Create a `GND` plane covering the entire board.
- [ ] **Analog Traces**: Route the analog signals (`OUT`) with adequate spacing to minimize crosstalk. Since physical MX holes are removed, use the center of the footprint area for routing.
- [ ] **USB-C Interconnect**: Route the data lines (Serial/I2C) between the two halves. Ensure shield pads are tied to `GND`.

## 4. Final Validation
- [ ] Run **DRC (Design Rule Check)** and resolve all clearance/unconnected net errors.
- [ ] Verify the **Edge.Cuts** layer hasn't been disturbed by footprint changes.
- [ ] Generate manufacturing files:
    - [ ] Gerber Files (Copper, Mask, Silk).
    - [ ] NC Drill Files.
    - [ ] PCBA Files (BOM and CPL/Position file) for the SMD sensors and muxes.
