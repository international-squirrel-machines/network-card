"""Compare outputs from two clean network-card builds on the same runner."""
from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile


FILES = (
    "kicad/ism-network-card.kicad_pro",
    "kicad/ism-network-card.kicad_sch",
    "kicad/ism-network-card.kicad_pcb",
    "kicad/sym-lib-table",
    "kicad/fp-lib-table",
    "kicad/erc.rpt",
    "kicad/drc.rpt",
    "fab/BOM.csv",
    "fab/ism-network-card-cpl.csv",
    "fab/ism-network-card-gerbers.zip",
    "shell/cooler_shroud.stl",
    "shell/slot_bracket.stl",
    "shell/cooler_shroud.step",
    "shell/slot_bracket.step",
)
UUID = re.compile(rb"\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b")


def fabrication(file, root):
    from kicad_gerber_geometry import geometry

    gerber_layers = 0
    with ZipFile(file) as archive:
        entries = {}
        for name in archive.namelist():
            if name in entries:
                raise ValueError(f"duplicate archive member {name}")
            data = archive.read(name)
            if name.endswith(".gbrjob"):
                job = json.loads(data)
                job.get("Header", {}).pop("CreationDate", None)
                data = json.dumps(job, sort_keys=True).encode()
            elif data.rstrip().endswith(b"M02*"):
                gerber_layers += 1
                data = geometry(data)
            else:
                data = b"\n".join(line for line in data.splitlines()
                                   if b"TF.CreationDate" not in line
                                   and not line.startswith((b";Date:", b"G04 Created by KiCad ", b"; DRILL file ")))
            entries[name] = data
    if gerber_layers != 11:
        raise ValueError(f"missing or invalid Gerber layers in {file.relative_to(root)}")
    if not any(name.endswith(".drl") and isinstance(data, bytes) and data.startswith(b"M48") for name, data in entries.items()):
        raise ValueError(f"missing or invalid drill output in {file.relative_to(root)}")
    return entries


def normalized(file, root):
    if file.suffix == ".zip":
        return fabrication(file, root)
    data = file.read_bytes()
    if file.suffix == ".stl":
        # OpenSCAD can enumerate the same ASCII STL facets in different orders.
        lines = data.splitlines()
        if (len(lines) > 2 and lines[0].startswith(b"solid ")
                and lines[-1].startswith(b"endsolid ")):
            body = b"\n".join(lines[1:-1])
            facets = re.findall(rb"(?m)^ *facet normal [^\n]+\n(?:[^\n]*\n){5} *endfacet$", body)
            if facets and len(b"\n".join(facets)) == len(body):
                return lines[0], lines[-1], sorted(facets)
        return data
    data = data.replace(b"\r\n", b"\n").replace(str(root).encode(), b"<device-root>")
    # Lib tables differ only by nesting depth after the device flatten.
    if file.name in {"sym-lib-table", "fp-lib-table"}:
        data = data.replace(b"${KIPRJMOD}/../../common/", b"${KIPRJMOD}/../common/")
    if file.suffix == ".kicad_pcb":
        from kicad_pcb_order import canonical_board

        return canonical_board(data.decode("utf-8"))
    if file.suffix == ".rpt":
        data = re.sub(rb"(?m)^ERC report \([^\n]+\)$", b"ERC report", data)
        data = re.sub(rb"(?m)^\*\* Created on [^\n]+ \*\*$", b"", data)
    if file.suffix == ".kicad_sch":
        # Preserve relationships between repeated identifiers while ignoring UUID randomness.
        ids = {}
        data = UUID.sub(lambda m: ids.setdefault(
            m.group(), f"<id-{len(ids)}>".encode()
        ), data)
    return data


def locate(stage, name):
    flat = stage / name
    nested = stage / "network-card" / name
    if flat.is_file():
        return flat
    if nested.is_file():
        return nested
    return flat


def main(root, mechanical_only=False):
    old, new = root / "original", root / "device"
    success = True
    for stage in (old, new):
        statuses = (stage / "status.txt").read_text().split()
        print(f"{stage.name}: exit codes {' '.join(statuses)}")
        if statuses != ["0"]:
            success = False
    for name in FILES:
        if mechanical_only != name.startswith("shell/"):
            continue
        left, right = locate(old, name), locate(new, name)
        if not left.is_file() or not right.is_file():
            print(f"Missing output: {name} (original={left.is_file()}, device={right.is_file()})")
            success = False
        elif normalized(left, old) != normalized(right, new):
            print(f"Output differs: {name}")
            success = False
        else:
            print(f"Equivalent: {name}")
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]).resolve(), "--mechanical" in sys.argv[2:]))
