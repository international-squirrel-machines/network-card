# ISM Network Card

SPI Ethernet NIC for the ISM motherboard `J_EXP` slot. Original International Squirrel Machines design.

Generate: `python3 scripts/build_network_card.py` — **ERC 0 / DRC 0**.

Pin [ism-kicad-library](https://github.com/international-squirrel-machines/ism-kicad-library/tree/03ef1296e7b5082cb1ba091fed146666599f1cbb), [ism-hardware-build-tools](https://github.com/international-squirrel-machines/ism-hardware-build-tools/tree/c3c0c61636a2f96c0ee50e68ff98bfe933381b8f), and [ism-cad-verifier](https://github.com/international-squirrel-machines/ism-cad-verifier/tree/69b12c03051669784ef25d67d9bab177906ffdce), then symlink the library as `common/` (and `.deps/common` when build-tools is mounted as `scripts/`). Overlay the device generator onto the build-tools `scripts/` tree; CI also mounts the verifier as `tools/`. CI builds the local UF2, regenerates CAD with those pins, runs cad-verify / device-projects, and exports the OpenSCAD shell — it does not check out or pin SW.

## Layout

| Block | Notes |
|-------|--------|
| Host | `J1` 1×10 — mates motherboard `J_EXP` |
| NIC MCU | RP2040 module (`U1`) + USB-C bring-up |
| PHY/MAC | W5500 (`U3`) — SPI Ethernet (LCSC **C113367**) |
| Port | RJ45 HR911105A (`J3`) with magnetics (LCSC **C2839419**) |
| Clock | 25 MHz crystal (`Y1`) |
| Mech | Cooler shroud + slot bracket |

## Fab ordering

1. `python3 scripts/build_network_card.py`
2. Upload `fab/ism-network-card-gerbers.zip`
3. SMT: CPL + `BOM.csv`
4. `cd shell && ./export.sh`

### Off-board BOM

- Motherboard with `J_EXP` populated
- Cat5e/Cat6 patch cable
- M2 screws (4×)

## Flash

```bash
cd firmware
mkdir -p build && cd build && cmake .. && make -j
# copy ism_network_card.uf2 to RPI-RP2
```

VID/PID **0x1209 / 0x0017**.

## Steve interface

| Signal | Module pad | GPIO | Notes |
|--------|------------|------|-------|
| EXP_SCK/MOSI/MISO/CS | 2–5 | GP0–3 | From MB `J_EXP` |
| ETH_SCLK/MOSI/MISO/CS | 6–9 | GP4–7 | To W5500 SPI |
| SDA/SCL | 10–11 | GP8–9 | MB I2C |
| ETH_INT / ETH_RST | 12–13 | GP10–11 | W5500 |
| LED_ACT | 19 | GP17 | W5500 probe and PHY link indicator |
| USB | 16–17 | — | Bring-up |

## W5500 bring-up

The firmware uses GPIO-driven mode 0 SPI because the board's GP4–GP7
signal order differs from the RP2040 hardware SPI mapping. The probe
reads W5500 `VERSIONR` after reset and expects `0x04`. When detection
passes, the firmware reads the PHY link bit every 400 ms.

- Solid LED means the PHY reports link up.
- LED toggling every 400 ms means the chip responded and the PHY reports link down.
- LED toggling every 100 ms means the chip did not return its expected version at startup.

USB HID enumeration remains a bring-up check. The motherboard expansion
SPI pins remain inputs until a host protocol is implemented. Link status
does not establish packet forwarding. Physical validation remains pending.

[W5500 datasheet](https://docs.wiznet.io/img/products/w5500/W5500_ds_v110e.pdf) · [RP2040 datasheet](https://pip.raspberrypi.com/categories/814-rp2040)

## Related

- [Original network-card snapshot](https://github.com/squirelworks/international-squirrel-machines/tree/1e7f6c93bb9fa88a6060b67d5cb8532861da5914/network-card)
- [#16](https://github.com/squirelworks/international-squirrel-machines/issues/16) · follow-up [#212](https://github.com/squirelworks/international-squirrel-machines/issues/212)
- Motherboard [#12](https://github.com/squirelworks/international-squirrel-machines/issues/12) · Sound [#15](https://github.com/squirelworks/international-squirrel-machines/issues/15)

Imported commits retain the source commit IDs in `Source-commit` trailers. The local KiCad project state file is excluded.
