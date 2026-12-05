"""Check pinned network-card inputs without running KiCad."""
import ast
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile


LIBRARY_PIN = "75ca79338607d014f96ca0aa0fdbeac130050ae1"
BUILD_TOOLS_PIN = "3b97d05f6cf80709f677e56f173c223b32064c65"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_checkout(path, expected):
    revision = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True)
    require(revision.strip() == expected, f"{path}: dependency revision differs")


common, scripts, staged = map(Path, sys.argv[1:])
check_checkout(common, LIBRARY_PIN)
check_checkout(scripts, BUILD_TOOLS_PIN)

kicad = Path("kicad")
library = common / "kicad"
board = (kicad / "ism-network-card.kicad_pcb").read_text(encoding="utf-8")
schematic = (kicad / "ism-network-card.kicad_sch").read_text(encoding="utf-8")
symbols = (library / "ISM.kicad_sym").read_text(encoding="utf-8")
footprints = set(re.findall(r'\(property "Footprint" "ISM:([^"]+)"', schematic))
board_footprints = set(re.findall(r'\(footprint "([^"]+)"', board))
require(footprints and footprints <= board_footprints, "expected shared footprint on the board")
# The generator embeds this shared symbol under its unqualified library ID.
symbol_names = {"RP2040_MOD"}
require('(lib_id "RP2040_MOD")' in schematic, "expected the shared RP2040 symbol in the schematic")
for name in footprints:
    require((library / "ISM.pretty" / f"{name}.kicad_mod").is_file(), f"missing footprint {name}")
for name in symbol_names:
    require(f'(symbol "{name}"' in symbols, f"missing symbol {name}")

generator = Path("scripts/build_network_card.py")
for path in [generator, *(scripts / "ism_hw").glob("*.py")]:
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
require((scripts / "ism_hw/pcb_builder.py").is_file(), "missing PCB generator helper")

with ZipFile("fab/ism-network-card-gerbers.zip") as archive:
    require(archive.testzip() is None, "corrupt fabrication archive")
    suffixes = {".gbr", ".drl", ".gbrjob", ".gbl", ".gbs", ".gbp", ".gbo",
                ".gm1", ".gtl", ".gts", ".gtp", ".gto", ".g2", ".g3"}
    members = archive.namelist()
    require(members and all(Path(item).name == item and "\\" not in item
                            and Path(item).suffix.lower() in suffixes for item in members),
            "unexpected fabrication archive member")
print(f"Checked {len(footprints)} shared footprint reference(s), {len(symbol_names)} symbol reference(s), the generator syntax, and fabrication archive.")

# Assemble a self-contained flat tree for the KiCad container (separate /parity
# mount). Workspace CI still symlinks the pinned checkout roots as common/ and
# scripts helpers; this stage only copies what the generator needs to run.
staged.mkdir(parents=True)
shell = staged / "shell"
shell.mkdir(parents=True)
for name in ("case.scad", "export.sh"):
    shutil.copy2(Path("shell") / name, shell / name)
shutil.copytree(library, staged / "common/kicad")
device_scripts = staged / "scripts"
device_scripts.mkdir()
shutil.copytree(scripts / "ism_hw", device_scripts / "ism_hw")
shutil.copy2(generator, device_scripts / "build_network_card.py")
print("Assembled the device generator with its pinned sibling dependencies.")
