from __future__ import annotations

import hashlib
import re
import zipfile
from pathlib import Path


project = Path(__file__).resolve().parents[1]
workspace = project.parent
package_dir = project / "print_package"
archive_path = workspace / "ClimaSmart_ESP32_RevA_PRINT_READY_R8_DOUBLE_LAYER_PTH_2026-11-19.zip"
fresh_dir = project / "verification_R8"

expected_members = {
    "ClimaSmart_ESP32_RevA-F_Cu.gtl",
    "ClimaSmart_ESP32_RevA-B_Cu.gbl",
    "ClimaSmart_ESP32_RevA-F_Mask.gts",
    "ClimaSmart_ESP32_RevA-B_Mask.gbs",
    "ClimaSmart_ESP32_RevA-F_Silkscreen.gto",
    "ClimaSmart_ESP32_RevA-B_Silkscreen.gbo",
    "ClimaSmart_ESP32_RevA-Edge_Cuts.gm1",
    "ClimaSmart_ESP32_RevA-PTH.drl",
    "ClimaSmart_ESP32_RevA-NPTH.drl",
    "FABRICATION_NOTES_R8.txt",
}
with zipfile.ZipFile(archive_path) as archive:
    actual_members = set(archive.namelist())
    if actual_members != expected_members:
        raise SystemExit(f"Unexpected R8 ZIP members: {sorted(actual_members)}")
    if archive.testzip():
        raise SystemExit("R8 ZIP CRC verification failed")
    for name in expected_members:
        if archive.read(name) != (package_dir / name).read_bytes():
            raise SystemExit(f"ZIP member differs from release folder: {name}")
    pth = archive.read("ClimaSmart_ESP32_RevA-PTH.drl").decode("ascii")
    npth = archive.read("ClimaSmart_ESP32_RevA-NPTH.drl").decode("ascii")
    count_hits = lambda content: sum(
        1 for line in content.splitlines() if line.startswith("X") and "Y" in line
    )
    pth_hits, npth_hits = count_hits(pth), count_hits(npth)
    if pth_hits != 59 or npth_hits != 4:
        raise SystemExit(f"Unexpected drill counts PTH={pth_hits}, NPTH={npth_hits}")
    if "FileFunction,Plated" not in pth or "FileFunction,NonPlated" not in npth:
        raise SystemExit("Drill plating attributes are missing or inconsistent")

date_pattern = re.compile(rb"20\d\d-\d\d-\d\d(?:T| )[0-9:.+Z-]+")
fresh_pairs = [
    ("ClimaSmart_ESP32_RevA-F_Cu.gtl", "ClimaSmart_ESP32_RevA-F_Cu.gtl"),
    ("ClimaSmart_ESP32_RevA-B_Cu.gbl", "ClimaSmart_ESP32_RevA-B_Cu.gbl"),
    ("ClimaSmart_ESP32_RevA-F_Mask.gts", "ClimaSmart_ESP32_RevA-F_Mask.gts"),
    ("ClimaSmart_ESP32_RevA-B_Mask.gbs", "ClimaSmart_ESP32_RevA-B_Mask.gbs"),
    ("ClimaSmart_ESP32_RevA-F_Silkscreen.gto", "ClimaSmart_ESP32_RevA-F_Silkscreen.gto"),
    ("ClimaSmart_ESP32_RevA-B_Silkscreen.gbo", "ClimaSmart_ESP32_RevA-B_Silkscreen.gbo"),
    ("ClimaSmart_ESP32_RevA-Edge_Cuts.gm1", "ClimaSmart_ESP32_RevA-Edge_Cuts.gm1"),
    ("ClimaSmart_ESP32_RevA-PTH.drl", "ClimaSmart_ESP32_RevA-PTH.drl"),
    ("ClimaSmart_ESP32_RevA-NPTH.drl", "ClimaSmart_ESP32_RevA-NPTH.drl"),
]
parity_lines = []
with zipfile.ZipFile(archive_path) as archive:
    for release_name, fresh_name in fresh_pairs:
        released = archive.read(release_name)
        fresh = (fresh_dir / fresh_name).read_bytes()
        equal = date_pattern.sub(b"TIMESTAMP", released) == date_pattern.sub(
            b"TIMESTAMP", fresh
        )
        parity_lines.append(f"{'PASS' if equal else 'FAIL'} fresh export: {release_name}")
        if not equal:
            raise SystemExit(f"Fresh export differs: {release_name}")

zip_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest().upper()
member_lines = []
with zipfile.ZipFile(archive_path) as archive:
    for name in sorted(expected_members):
        info = archive.getinfo(name)
        member_lines.append(
            f"{name} | {info.file_size} bytes | CRC32 {info.CRC:08X} | SHA256 {hashlib.sha256(archive.read(name)).hexdigest().upper()}"
        )

report = [
    "R8 fabrication package verification",
    *parity_lines,
    "PASS ZIP CRC and exact ten-member allowlist",
    "PASS all ZIP members match print_package byte-for-byte",
    f"PASS drill split: {pth_hits} PTH, {npth_hits} NPTH",
    "PASS Gerber set includes F/B copper, F/B mask, F/B silkscreen, and Edge.Cuts",
    f"R8 ZIP SHA256: {zip_hash}",
]
(project / "documentation" / "export_parity_r8.txt").write_text(
    "\n".join(report) + "\n", encoding="utf-8"
)
manifest = [
    "ClimaSmart ESP32 Rev A - R8 double-layer PTH fabrication manifest",
    f"Archive: {archive_path.name}",
    f"Archive SHA256: {zip_hash}",
    "Archive CRC: PASS",
    "Members:",
    *member_lines,
]
(project / "documentation" / "fabrication_manifest_r8.txt").write_text(
    "\n".join(manifest) + "\n", encoding="utf-8"
)
print("\n".join(report))
