from __future__ import annotations

import hashlib
import re
import zipfile
from pathlib import Path


project = Path(__file__).resolve().parents[1]
workspace = project.parent
package_dir = project / "print_package"
archive_path = workspace / "ClimaSmart_ESP32_RevA_PRINT_READY_R7_SINGLE_LAYER_NO_MASK_2026-11-19.zip"
fresh_dir = project / "verification_r7"
report_path = project / "documentation" / "export_parity_r7.txt"
manifest_path = project / "documentation" / "fabrication_manifest_r7.txt"
r6_path = workspace / "ClimaSmart_ESP32_RevA_PRINT_READY_FINAL_R6_2026-11-19.zip"

expected_members = {
    "ClimaSmart_ESP32_RevA-B_Cu.gbl",
    "ClimaSmart_ESP32_RevA-Edge_Cuts.gm1",
    "ClimaSmart_ESP32_RevA-NPTH.drl",
    "FABRICATION_NOTES_R7.txt",
}
with zipfile.ZipFile(archive_path) as archive:
    members = set(archive.namelist())
    corrupt_member = archive.testzip()
    if members != expected_members:
        raise SystemExit(f"Unexpected ZIP member list: {sorted(members)}")
    if corrupt_member:
        raise SystemExit(f"ZIP CRC failed for {corrupt_member}")
    for name in expected_members:
        packaged = archive.read(name)
        local = (package_dir / name).read_bytes()
        if packaged != local:
            raise SystemExit(f"ZIP member differs from release folder: {name}")

    drill = archive.read("ClimaSmart_ESP32_RevA-NPTH.drl").decode("ascii")
    drill_hits = sum(
        1 for line in drill.splitlines() if line.startswith("X") and "Y" in line
    )
    if drill_hits != 61:
        raise SystemExit(f"Expected 61 drill hits; found {drill_hits}")
    if "MixedPlating" in drill or "AperFunction,Plated" in drill:
        raise SystemExit("Drill file still declares mixed/plated holes")

    forbidden = ("F_Cu", "F-Cu", "F.Mask", "B.Mask", "Silk", ".gts", ".gbs")
    if any(token in name for name in members for token in forbidden):
        raise SystemExit("Unexpected top-copper, mask, or silkscreen member")

date_pattern = re.compile(rb"20\d\d-\d\d-\d\d(?:T| )[0-9:.+Z-]+")
fresh_pairs = [
    ("ClimaSmart_ESP32_RevA-B_Cu.gbl", "ClimaSmart_ESP32_RevA-B_Cu.gbl"),
    ("ClimaSmart_ESP32_RevA-Edge_Cuts.gm1", "ClimaSmart_ESP32_RevA-Edge_Cuts.gm1"),
    ("ClimaSmart_ESP32_RevA-NPTH.drl", "ClimaSmart_ESP32_RevA.drl"),
]
parity_lines = []
with zipfile.ZipFile(archive_path) as archive:
    for archived_name, fresh_name in fresh_pairs:
        archived = archive.read(archived_name)
        fresh = (fresh_dir / fresh_name).read_bytes()
        matches = date_pattern.sub(b"TIMESTAMP", archived) == date_pattern.sub(
            b"TIMESTAMP", fresh
        )
        parity_lines.append(f"{'PASS' if matches else 'FAIL'} fresh export: {archived_name}")
        if not matches:
            raise SystemExit(f"Fresh KiCad export differs: {archived_name}")

zip_sha = hashlib.sha256(archive_path.read_bytes()).hexdigest().upper()
r6_sha = hashlib.sha256(r6_path.read_bytes()).hexdigest().upper()
expected_r6_sha = "8900689E8BFDD29A5AFD01499740436300064AD4DEB71B270B58B7029197A191"
if r6_sha != expected_r6_sha:
    raise SystemExit("R6 archive hash changed from the recorded baseline")

member_lines = []
with zipfile.ZipFile(archive_path) as archive:
    for name in sorted(expected_members):
        info = archive.getinfo(name)
        member_lines.append(
            f"{name} | {info.file_size} bytes | CRC32 {info.CRC:08X} | SHA256 {hashlib.sha256(archive.read(name)).hexdigest().upper()}"
        )

report = [
    "R7 fresh-export parity report",
    "KiCad 10.0.8 exports compared to archived manufacturing files; only generated timestamps were normalized.",
    *parity_lines,
    "PASS ZIP CRC and exact four-member allowlist",
    "PASS all packaged members match print_package byte-for-byte",
    "PASS unified drill file contains 61 hits and no mixed/plated-hole attributes",
    "PASS no top-copper, solder-mask, or silkscreen Gerbers in archive",
    f"PASS R6 archive preserved; SHA256 {r6_sha}",
]
report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

manifest = [
    "ClimaSmart ESP32 Rev A - R7 fabrication archive manifest",
    f"Archive: {archive_path.name}",
    f"Archive SHA256: {zip_sha}",
    "Archive CRC: PASS",
    "Archive members:",
    *member_lines,
    "R6 unchanged archive SHA256:",
    r6_sha,
]
manifest_path.write_text("\n".join(manifest) + "\n", encoding="utf-8")
print("\n".join(report))
print(f"R7 ZIP SHA256 {zip_sha}")
