from __future__ import annotations

from pathlib import Path


project = Path(__file__).resolve().parents[1]
old_library = project / "ClimaSmart_NPTH.pretty"
new_library = project / "ClimaSmart_BoardParts.pretty"
if not old_library.is_dir():
    raise SystemExit(f"Expected source library missing: {old_library}")
if new_library.exists():
    raise SystemExit(f"Target library already exists: {new_library}")

old_library.rename(new_library)
renamed = 0
for footprint_path in sorted(new_library.glob("NPTH_*.kicad_mod")):
    old_name = footprint_path.stem
    new_name = old_name.removeprefix("NPTH_")
    content = footprint_path.read_text(encoding="utf-8")
    content = content.replace(f'(footprint "{old_name}"', f'(footprint "{new_name}"', 1)
    new_path = footprint_path.with_name(f"{new_name}.kicad_mod")
    footprint_path.rename(new_path)
    new_path.write_text(content, encoding="utf-8")
    renamed += 1

for filename in ("ClimaSmart_ESP32_RevA.kicad_pcb", "ClimaSmart_ESP32_RevA.kicad_sch"):
    file_path = project / filename
    source = file_path.read_text(encoding="utf-8")
    updated = source.replace("ClimaSmart_NPTH:NPTH_", "ClimaSmart_BoardParts:")
    if updated == source and "ClimaSmart_NPTH:NPTH_" in source:
        raise SystemExit(f"Could not update legacy footprint IDs in {filename}")
    file_path.write_text(updated, encoding="utf-8")

table_path = project / "fp-lib-table"
table = table_path.read_text(encoding="utf-8")
table = table.replace('name "ClimaSmart_NPTH"', 'name "ClimaSmart_BoardParts"')
table = table.replace("ClimaSmart_NPTH.pretty", "ClimaSmart_BoardParts.pretty")
table = table.replace(
    "Project-owned footprints with 1.00 mm clearance lands",
    "Project-owned mixed through-hole and back-side SMD footprints",
)
table_path.write_text(table, encoding="utf-8")

remaining = []
for filename in ("ClimaSmart_ESP32_RevA.kicad_pcb", "ClimaSmart_ESP32_RevA.kicad_sch", "fp-lib-table"):
    if "ClimaSmart_NPTH:NPTH_" in (project / filename).read_text(encoding="utf-8"):
        remaining.append(filename)
if remaining:
    raise SystemExit(f"Legacy NPTH footprint IDs remain in {remaining}")

print(f"Renamed {renamed} misleading NPTH-prefixed footprints to the neutral ClimaSmart_BoardParts library")
