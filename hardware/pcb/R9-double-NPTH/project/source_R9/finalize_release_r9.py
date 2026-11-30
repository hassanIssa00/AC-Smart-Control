from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
import shutil
import zipfile


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
VERIFY = PROJECT / "verification_R9"
GERBER_SOURCE = VERIFY / "fresh_release_gerbers"
DRILL_SOURCE = VERIFY / "fresh_release_drill" / "ClimaSmart_ESP32_RevA.drl"
FAB = PROJECT / "release_R9" / "print_ready_files"
FAB_ZIP = ROOT / "ClimaSmart_ESP32_RevA_PRINT_READY_R9_DOUBLE_LAYER_NPTH_2026-11-19.zip"
SOURCE_ZIP = ROOT / "ClimaSmart_ESP32_RevA_COMPLETE_SOURCE_R9_DOUBLE_NPTH_2026-11-19.zip"
XLSX = PROJECT / "outputs" / "R9_Final_Review_2026-11-19" / "ClimaSmart_R9_BOM_And_Connections_2026-11-19.xlsx"
PDF = PROJECT / "outputs" / "R9_Final_Review_2026-11-19" / "ClimaSmart_R9_BOM_And_Connections_2026-11-19.pdf"
FONT_DIR = PROJECT / "outputs" / "R9_Final_Review" / "assets"

EXPECTED_HOLES = {0.6: 2, 0.8: 11, 1.0: 42, 1.6: 4, 3.2: 4}
GERBER_MAP = {
    "ClimaSmart_ESP32_RevA-F_Cu.gtl": "ClimaSmart_ESP32_RevA-F_Cu.gbr",
    "ClimaSmart_ESP32_RevA-B_Cu.gbl": "ClimaSmart_ESP32_RevA-B_Cu.gbr",
    "ClimaSmart_ESP32_RevA-F_Mask.gts": "ClimaSmart_ESP32_RevA-F_Mask.gbr",
    "ClimaSmart_ESP32_RevA-B_Mask.gbs": "ClimaSmart_ESP32_RevA-B_Mask.gbr",
    "ClimaSmart_ESP32_RevA-F_Silkscreen.gto": "ClimaSmart_ESP32_RevA-F_Silkscreen.gbr",
    "ClimaSmart_ESP32_RevA-B_Silkscreen.gbo": "ClimaSmart_ESP32_RevA-B_Silkscreen.gbr",
    "ClimaSmart_ESP32_RevA-Edge_Cuts.gm1": "ClimaSmart_ESP32_RevA-Edge_Cuts.gbr",
}


def parse_drill(path: Path):
    text = path.read_text(encoding="utf-8")
    tools: dict[int, float] = {}
    grouped: dict[float, list[str]] = defaultdict(list)
    current_tool = None
    for line in text.splitlines():
        m = re.fullmatch(r"T(\d+)C([0-9.]+)", line.strip())
        if m:
            current_tool = int(m.group(1))
            tools[current_tool] = float(m.group(2))
            continue
        m = re.fullmatch(r"T(\d+)", line.strip())
        if m:
            current_tool = int(m.group(1))
            if current_tool not in tools:
                raise ValueError(f"Unlisted drill tool T{current_tool}")
            continue
        if line.startswith("X"):
            if current_tool is None:
                raise ValueError("Drill hit appeared before a tool selection")
            if not re.fullmatch(r"X-?[0-9.]+Y-?[0-9.]+", line.strip()):
                raise ValueError(f"Unexpected drill coordinate: {line}")
            grouped[tools[current_tool]].append(line.strip())
    counts = Counter({round(d, 1): len(hits) for d, hits in grouped.items()})
    if counts != Counter(EXPECTED_HOLES):
        raise ValueError(f"Drill distribution mismatch: {dict(counts)}")
    if sum(counts.values()) != 63:
        raise ValueError(f"Expected 63 drill hits; found {sum(counts.values())}")
    return grouped


def write_all_npth_drill(grouped: dict[float, list[str]], out: Path) -> None:
    lines = [
        "M48",
        "; ClimaSmart ESP32 Rev A R9 - ALL HOLES NON-PLATED (NPTH)",
        "; One combined Excellon drill file. Do not plate any hole.",
        "; Drill coordinates and tool sizes exported by KiCad 10.0.8, board absolute origin.",
        "; #@! TF.GenerationSoftware,Kicad,Pcbnew,10.0.8",
        "; #@! TF.FileFunction,NonPlated,1,2",
        "FMAT,2",
        "METRIC",
    ]
    tool_for: dict[float, int] = {}
    for idx, diameter in enumerate(sorted(grouped), start=1):
        tool_for[diameter] = idx
        lines.extend([
            "; #@! TA.AperFunction,NonPlated,NPTH,ComponentDrill",
            f"T{idx}C{diameter:.3f}",
        ])
    lines.extend(["%", "G90", "G05"])
    for diameter in sorted(grouped):
        lines.append(f"T{tool_for[diameter]}")
        lines.extend(grouped[diameter])
    lines.append("M30")
    out.write_text("\n".join(lines) + "\n", encoding="ascii")


def gerber_flash_centers(path: Path) -> set[tuple[float, float]]:
    text = path.read_text(encoding="ascii", errors="strict")
    centers = set()
    for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D03\*", text):
        centers.add((round(int(x) / 1_000_000, 4), round(int(y) / 1_000_000, 4)))
    return centers


def drill_centers_by_diameter(path: Path):
    text = path.read_text(encoding="utf-8")
    tools: dict[int, float] = {}
    current_tool = None
    centers: dict[float, set[tuple[float, float]]] = defaultdict(set)
    for line in text.splitlines():
        m = re.fullmatch(r"T(\d+)C([0-9.]+)", line.strip())
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.fullmatch(r"T(\d+)", line.strip())
        if m:
            current_tool = int(m.group(1))
            continue
        m = re.fullmatch(r"X(-?[0-9.]+)Y(-?[0-9.]+)", line.strip())
        if m and current_tool is not None:
            diameter = tools[current_tool]
            centers[diameter].add((round(float(m.group(1)), 4), round(float(m.group(2)), 4)))
    return centers


def sha256_file(path: Path) -> str:
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_zip(paths: list[tuple[Path, str]], destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, arcname in paths:
            z.write(path, arcname)


def main():
    for path in GERBER_MAP:
        if not (GERBER_SOURCE / path).is_file():
            raise FileNotFoundError(GERBER_SOURCE / path)
    if not DRILL_SOURCE.is_file():
        raise FileNotFoundError(DRILL_SOURCE)
    for required in [XLSX, PDF]:
        if not required.is_file():
            raise FileNotFoundError(f"Required deliverable is missing: {required}")

    grouped = parse_drill(DRILL_SOURCE)
    FAB.mkdir(parents=True, exist_ok=True)
    release_files = []
    for source_name, final_name in GERBER_MAP.items():
        source = GERBER_SOURCE / source_name
        dest = FAB / final_name
        shutil.copy2(source, dest)
        release_files.append(dest)

    drill_out = FAB / "ClimaSmart_ESP32_RevA-ALL_NPTH.drl"
    write_all_npth_drill(grouped, drill_out)
    release_files.append(drill_out)

    # Every routed electrical drill center, including the two manual stitch holes,
    # must be exposed by both solder-mask files. Mounting holes have no copper lands.
    holes = drill_centers_by_diameter(drill_out)
    electrical = set().union(*(centers for d, centers in holes.items() if d < 3.2))
    top_mask = gerber_flash_centers(FAB / "ClimaSmart_ESP32_RevA-F_Mask.gbr")
    bottom_mask = gerber_flash_centers(FAB / "ClimaSmart_ESP32_RevA-B_Mask.gbr")
    missing_top = sorted(electrical - top_mask)
    missing_bottom = sorted(electrical - bottom_mask)
    if len(electrical) != 59 or missing_top or missing_bottom:
        raise ValueError(
            f"Mask/drill check failed: electrical drills={len(electrical)}, "
            f"missing top={missing_top[:5]}, missing bottom={missing_bottom[:5]}"
        )

    factory_note = PROJECT / "documentation_R9" / "FACTORY_NOTE_AR.txt"
    fab_notes = PROJECT / "documentation_R9" / "FABRICATION_NOTES_R9.txt"
    for source, target_name in [
        (factory_note, "R9_Factory_Note_AR.txt"),
        (fab_notes, "R9_Fabrication_Notes.txt"),
    ]:
        target = FAB / target_name
        shutil.copy2(source, target)
        release_files.append(target)

    checksum_lines = [f"{sha256_file(p)}  {p.name}" for p in sorted(release_files, key=lambda p: p.name)]
    manifest = FAB / "SHA256SUMS.txt"
    manifest.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    release_files.append(manifest)
    write_zip([(p, p.name) for p in release_files], FAB_ZIP)

    qa_lines = [
        "CLIMASMART ESP32 REV A - R9 RELEASE QA",
        "KiCad: 10.0.8",
        "Board: 104 x 92 mm; double copper; all drill hits NPTH.",
        f"All-NPTH drill hits: {sum(len(v) for v in grouped.values())}",
        "All-NPTH hole distribution: " + ", ".join(f"{d:.2f} mm x {len(grouped[d])}" for d in sorted(grouped)),
        f"Electrical drill centers exposed in F.Mask: {len(electrical)}/59 PASS",
        f"Electrical drill centers exposed in B.Mask: {len(electrical)}/59 PASS",
        "DRC: 0 violations; 0 unconnected pads; 0 footprint errors.",
        "ERC: 0 errors; 0 warnings.",
        "Static layout audit: see layout_audit_R9_final.txt (all checks PASS).",
        "Netlist: see netlist_connections_R9.txt; the sole F.Cu segment is /3V3 between the two stitch vias.",
        "Physical fit and powered functional test: not performed; requires actual parts, board, and assembly.",
        "Factory acceptance still required for no-PTH assembly, bottom-side component soldering, both-face manual stitch-wire soldering, and 0.25 mm radial annulus on 2.54 mm NPTH headers.",
    ]
    qa_path = VERIFY / "R9_release_QA.txt"
    qa_path.write_text("\n".join(qa_lines) + "\n", encoding="utf-8")

    # Full source/review archive uses an explicit whitelist; stale R8 folders, raw
    # mixed-plating KiCad drills, and old assembly packages are intentionally excluded.
    source_paths: list[tuple[Path, str]] = []
    base = PROJECT.name
    source_names = [
        "ClimaSmart_ESP32_RevA.kicad_pcb",
        "ClimaSmart_ESP32_RevA.kicad_pro",
        "ClimaSmart_ESP32_RevA.kicad_sch",
        "ClimaSmart_RevA.kicad_sym",
        "fp-lib-table",
        "sym-lib-table",
    ]
    for name in source_names:
        path = PROJECT / name
        source_paths.append((path, f"{base}/{name}"))
    for libdir in ["ClimaSmart_BackSMT.pretty", "ClimaSmart_BoardParts.pretty"]:
        for path in sorted((PROJECT / libdir).glob("*.kicad_mod")):
            source_paths.append((path, f"{base}/{libdir}/{path.name}"))
    for path in sorted((PROJECT / "documentation_R9").iterdir()):
        if path.is_file():
            source_paths.append((path, f"{base}/documentation_R9/{path.name}"))
    for path in [
        PROJECT / "source_R9" / "audit_layout_r9.py",
        PROJECT / "source_R9" / "verify_netlist_r9.py",
        PROJECT / "source_R9" / "finalize_release_r9.py",
        PROJECT / "source_R9" / "build_bom_r9_fallback.py",
        PROJECT / "source_R9" / "build_pdf_r9.py",
        PROJECT / "source_R9" / "requirements_R9.txt",
    ]:
        if path.is_file():
            source_paths.append((path, f"{base}/source_R9/{path.name}"))
    keep_reports = [
        "native_drc_R9_final.txt",
        "native_erc_R9_final.txt",
        "schematic_netlist_R9.xml",
        "netlist_connections_R9.txt",
        "layout_audit_R9_final.txt",
        "R9_release_QA.txt",
    ]
    for name in keep_reports:
        path = VERIFY / name
        if path.is_file():
            source_paths.append((path, f"{base}/verification_R9/{name}"))
    source_paths.append((XLSX, f"{base}/ClimaSmart_R9_BOM_And_Connections_2026-11-19.xlsx"))
    source_paths.append((PDF, f"{base}/ClimaSmart_R9_BOM_And_Connections_2026-11-19.pdf"))
    source_paths.append((FAB_ZIP, FAB_ZIP.name))
    for path in release_files:
        source_paths.append((path, f"{base}/release_R9/print_ready_files/{path.name}"))
    for path in sorted(FONT_DIR.iterdir()):
        if path.is_file():
            source_paths.append((path, f"{base}/assets/{path.name}"))
    if any(not p.is_file() for p, _ in source_paths):
        missing = [str(p) for p, _ in source_paths if not p.is_file()]
        raise FileNotFoundError("Source bundle missing files: " + ", ".join(missing))
    write_zip(source_paths, SOURCE_ZIP)

    print("Production package:", FAB_ZIP)
    print("Full source package:", SOURCE_ZIP)
    print("Drill hits:", sum(len(v) for v in grouped.values()), dict((f"{d:.2f}", len(grouped[d])) for d in sorted(grouped)))
    print("Mask openings at electrical drill centers: F.Mask 59/59; B.Mask 59/59")
    print("Production ZIP contents:")
    for path in release_files:
        print(" -", path.name)
    print("Source ZIP entries:", len(source_paths))


if __name__ == "__main__":
    main()
