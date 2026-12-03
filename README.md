# ISM Network Card

The [network-card design, firmware and fabrication files](network-card/README.md) are published here with their filtered history. This is the hardware adapter for the original motherboard's `J_EXP` connector.

This repository owns the [board generator](scripts/build_network_card.py), KiCad project, and firmware. The workflow cross-builds `ism_network_card.uf2` with Pico SDK 2.2.0 and stages the generator with exact revisions of [ism-kicad-library](https://github.com/international-squirrel-machines/ism-kicad-library/tree/c09acb1486e86010893a5bd4de3c2aac1ee1a7aa) and [ism-hardware-build-tools](https://github.com/international-squirrel-machines/ism-hardware-build-tools/tree/f15410ad648168ad31aaffbebaf7378b4bb1dd1f). Only `common/kicad/` and the reusable `scripts/ism_hw/` package are copied into the staging tree.

To assemble an equivalent workspace locally, check out those pins, then run `python .github/check_source_inputs.py PATH_TO_LIBRARY PATH_TO_BUILD_TOOLS NEW_STAGE` from this repository. Run `python3 scripts/build_network_card.py` from `NEW_STAGE` with KiCad 8, its system Python pcbnew module, and stock symbol and footprint libraries installed. For shell exports, run `network-card/shell/export.sh` with OpenSCAD installed.

Migration CI compares the UF2 to the original #290 build checksum. Its reproduction job runs the original and device generators and shell exporters in separate clean trees on the same runner. It compares the schematic, board, project settings, library tables, ERC/DRC reports, BOM, placement CSV, Gerber archive contents, STL and STEP outputs. The comparison disregards only output-root paths, generated CAD UUID values, and archive packaging or creation timestamps. Outputs, failures and tool logs are retained as evidence. The original shell exporter can generate printable STL files and STEP origin markers. Those STEP files do not contain solid geometry.

[Original network-card snapshot](https://github.com/squirelworks/international-squirrel-machines/tree/98f5c515602d6a5f3428cb543b7c2596f46ca887/network-card) Â· [Roadmap #16](https://github.com/squirelworks/international-squirrel-machines/issues/16) Â· [Follow-up #212](https://github.com/squirelworks/international-squirrel-machines/issues/212) Â· [Motherboard #12](https://github.com/squirelworks/international-squirrel-machines/issues/12)

Imported commits retain the source commit IDs in `Source-commit` trailers. The local KiCad project state file is excluded.
