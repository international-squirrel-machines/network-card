# ISM Network Card

The [network-card design, firmware and fabrication files](network-card/README.md) are published here with their filtered history. This is the hardware adapter for the original motherboard's `J_EXP` connector.

The workflow cross-builds `ism_network_card.uf2` with Pico SDK 2.2.0. Its source-input check uses the pinned standalone [common](https://github.com/international-squirrel-machines/common/tree/c09acb1486e86010893a5bd4de3c2aac1ee1a7aa) and [scripts](https://github.com/international-squirrel-machines/scripts/tree/b306162738b3a72ff9fc6a0c042bec448aa033f3) revisions. It verifies references, generator syntax, and fabrication archive integrity. Board regeneration and ERC/DRC still require the source layout, KiCad 8/pcbnew, stock libraries and OpenSCAD.

[Original network-card snapshot](https://github.com/squirelworks/international-squirrel-machines/tree/98f5c515602d6a5f3428cb543b7c2596f46ca887/network-card) · [Roadmap #16](https://github.com/squirelworks/international-squirrel-machines/issues/16) · [Follow-up #212](https://github.com/squirelworks/international-squirrel-machines/issues/212) · [Motherboard #12](https://github.com/squirelworks/international-squirrel-machines/issues/12)

Imported commits retain the source commit IDs in `Source-commit` trailers. The local KiCad project state file is excluded.
