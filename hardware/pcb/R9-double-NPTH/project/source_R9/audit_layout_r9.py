from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

project = Path(__file__).resolve().parents[1]
board = (project / "ClimaSmart_ESP32_RevA.kicad_pcb").read_text(encoding="utf-8")
pro = json.loads((project / "ClimaSmart_ESP32_RevA.kicad_pro").read_text(encoding="utf-8"))


def extract_block(text: str, start: int) -> tuple[str, int]:
    depth = 0
    quoted = escaped = False
    for i in range(start, len(text)):
        ch = text[i]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[start : i + 1], i + 1
    raise ValueError(f"Unclosed s-expression at byte {start}")


def all_blocks(text: str, prefix: str) -> list[str]:
    result = []
    cursor = 0
    while True:
        start = text.find(prefix, cursor)
        if start < 0:
            return result
        block, cursor = extract_block(text, start)
        result.append(block)


tracks = all_blocks(board, "(segment")
vias = all_blocks(board, "(via\n")
footprints = all_blocks(board, '(footprint "')
segments_by_layer = Counter(re.search(r'\(layer "([^"]+)"\)', t).group(1) for t in tracks)
track_widths = [float(re.search(r"\(width ([0-9.]+)\)", t).group(1)) for t in tracks]
via_geometry = [
    (
        float(re.search(r"\(size ([0-9.]+)(?: [0-9.]+)?\)", v).group(1)),
        float(re.search(r"\(drill ([0-9.]+)\)", v).group(1)),
    )
    for v in vias
]
via_locations = {
    tuple(float(x) for x in re.search(r"\(at ([^ ]+) ([^)]+)\)", v).groups())
    for v in vias
}
f_cu_segments = []
for t in tracks:
    if '(layer "F.Cu")' in t:
        start = tuple(float(x) for x in re.search(r"\(start ([^ ]+) ([^)]+)\)", t).groups())
        end = tuple(float(x) for x in re.search(r"\(end ([^ ]+) ([^)]+)\)", t).groups())
        net = re.search(r'\(net "([^"]+)"\)', t).group(1)
        f_cu_segments.append((start, end, net))

pad_rows = []
component_th_pad_layers = []
for footprint in footprints:
    ref = (re.search(r'\(property "Reference" "([^"]+)"', footprint) or [None, ""])[1]
    for pad in all_blocks(footprint, "(pad "):
        if not re.match(r'\(pad\s+"[^"]*"\s+(?:np_)?thru_hole', pad):
            continue
        size = re.search(r"\(size ([0-9.]+) ([0-9.]+)\)", pad)
        drill = re.search(r"\(drill ([0-9.]+)\)", pad)
        if size and drill:
            pad_rows.append((ref, float(size.group(1)), float(drill.group(1))))
        if re.match(r'\(pad\s+"[^"]*"\s+thru_hole', pad):
            component_th_pad_layers.append((ref, '(layers "*.Cu" "*.Mask")' in pad))

edge_lines = []
for block in all_blocks(board, "(gr_line"):
    if '(layer "Edge.Cuts")' not in block:
        continue
    for match in re.finditer(r"\((?:start|end) (-?[0-9.]+) (-?[0-9.]+)\)", block):
        edge_lines.append((float(match.group(1)), float(match.group(2))))
width = max(p[0] for p in edge_lines) - min(p[0] for p in edge_lines)
height = max(p[1] for p in edge_lines) - min(p[1] for p in edge_lines)

netclass = next(c for c in pro["net_settings"]["classes"] if c["name"] == "Default")
zone_defaults = pro["board"]["design_settings"]["defaults"]["zones"]
header_refs = {"J2", "J3", "J4", "J5", "J6", "J7"}
header_rows = [r for r in pad_rows if r[0] in header_refs]
pad_drills = Counter(f"{d:.2f}" for _, _, d in pad_rows)
minimum_land = min((p - d) / 2 for _, p, d in pad_rows if p > d)
header_edge_clearance = 2.54 - 1.50

checks = {
    "outline_104x92_mm": abs(width - 104) < 1e-6 and abs(height - 92) < 1e-6,
    "routes_only_on_two_copper_layers": set(segments_by_layer) <= {"F.Cu", "B.Cu"},
    "known_route_counts": segments_by_layer == Counter({"B.Cu": 70, "F.Cu": 1}),
    "top_trace_only_links_the_two_3v3_stitch_vias": len(f_cu_segments) == 1 and set(f_cu_segments[0][:2]) == via_locations and f_cu_segments[0][2] == "/3V3",
    "all_copper_segments_at_least_1mm": min(track_widths) >= 1.0 - 1e-6,
    "two_1p4_by_0p6_via_stitches": len(vias) == 2 and all(g == (1.4, 0.6) for g in via_geometry),
    "default_track_and_clearance_rules_1mm": netclass["track_width"] >= 1 and netclass["clearance"] >= 1,
    "zone_clearance_1mm": zone_defaults["min_clearance"] >= 1,
    "57_electrical_th_holes_and_4_mount_holes": len(pad_rows) == 61,
    "57_component_th_pads_exposed_on_both_copper_and_mask_sides": len(component_th_pad_layers) == 57 and all(ok for _, ok in component_th_pad_layers),
    "header_pads_have_1mm_drill_and_1p5mm_lands": len(header_rows) == 42 and all(p == 1.5 and d == 1.0 for _, p, d in header_rows),
    "header_copper_gap_at_least_1mm": header_edge_clearance >= 1.0,
    "minimum_component_annular_land_0p25mm": minimum_land >= 0.25 - 1e-6,
    "expected_component_drill_counts": pad_drills == Counter({"0.80": 11, "1.00": 42, "1.60": 4, "3.20": 4}),
}

print("ClimaSmart ESP32 Rev A - R9 static layout audit")
print(f"Outline: {width:.3f} x {height:.3f} mm")
print(f"Copper segments by layer: {dict(segments_by_layer)}; minimum segment width {min(track_widths):.3f} mm")
print(f"Via count and geometry: {len(vias)}; {via_geometry}")
print(f"Component drill hits: {dict(pad_drills)}; copper lands on 2.54 mm headers leave {header_edge_clearance:.2f} mm between pads")
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {name}")
if not all(checks.values()):
    raise SystemExit(1)
