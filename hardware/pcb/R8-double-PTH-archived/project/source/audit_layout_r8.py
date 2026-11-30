from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

import pcbnew


project = Path(__file__).resolve().parents[1]
board = pcbnew.LoadBoard(str(project / "ClimaSmart_ESP32_RevA.kicad_pcb"))
tracks = list(board.GetTracks())
vias = [item for item in tracks if isinstance(item, pcbnew.PCB_VIA)]
segments = [item for item in tracks if not isinstance(item, pcbnew.PCB_VIA)]
zones = list(board.Zones())
footprints = list(board.GetFootprints())
pads = [pad for footprint in footprints for pad in footprint.Pads()]
drilled_pads = [pad for pad in pads if pad.GetDrillSize().x or pad.GetDrillSize().y]
settings = board.GetDesignSettings()
project_settings = json.loads(
    (project / "ClimaSmart_ESP32_RevA.kicad_pro").read_text(encoding="utf-8")
)
netclass = next(c for c in project_settings["net_settings"]["classes"] if c["name"] == "Default")
zone_defaults = project_settings["board"]["design_settings"]["defaults"]["zones"]

layers = Counter(board.GetLayerName(item.GetLayer()) for item in segments)
widths = [pcbnew.ToMM(item.GetWidth()) for item in segments]
outline = [item for item in board.GetDrawings() if item.GetLayer() == pcbnew.Edge_Cuts]
points = [p for item in outline for p in (item.GetStart(), item.GetEnd()) if hasattr(item, "GetStart")]
xs = [pcbnew.ToMM(point.x) for point in points]
ys = [pcbnew.ToMM(point.y) for point in points]
outline_width, outline_height = max(xs) - min(xs), max(ys) - min(ys)
pad_types = Counter(pad.GetAttribute() for pad in drilled_pads)
smd_not_bottom = [
    f"{fp.GetReference()}.{pad.GetNumber()}"
    for fp in footprints
    for pad in fp.Pads()
    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
    and not pad.GetLayerSet().Contains(pcbnew.B_Cu)
]

checks = {
    "tracks_only_on_F_and_B_copper": set(layers) <= {"F.Cu", "B.Cu"},
    "expected_route_layer_counts": layers == Counter({"B.Cu": 70, "F.Cu": 1}),
    "all_tracks_at_least_1mm": min(widths, default=0.0) >= 1.0 - 1e-6,
    "two_through_vias": len(vias) == 2
    and all(v.GetViaType() == pcbnew.VIATYPE_THROUGH for v in vias),
    "vias_1_4mm_by_0_6mm": all(
        abs(pcbnew.ToMM(v.GetFrontWidth()) - 1.4) < 1e-6
        and abs(pcbnew.ToMM(v.GetDrillValue()) - 0.6) < 1e-6
        for v in vias
    ),
    "board_clearance_and_track_rules_1mm": pcbnew.ToMM(settings.m_MinClearance) >= 1.0 - 1e-6
    and pcbnew.ToMM(settings.m_TrackMinWidth) >= 1.0 - 1e-6,
    "default_netclass_1mm_clearance_and_width": netclass["clearance"] >= 1.0
    and netclass["track_width"] >= 1.0,
    "zone_clearance_1mm": zone_defaults["min_clearance"] >= 1.0,
    "default_via_rules_1_4_by_0_6mm": netclass["via_diameter"] >= 1.4
    and netclass["via_drill"] >= 0.6,
    "all_zones_on_B_Cu": all(
        zone.GetLayerSet().Contains(pcbnew.B_Cu)
        and not zone.GetLayerSet().Contains(pcbnew.F_Cu)
        for zone in zones
    ),
    "SMD_pads_on_B_Cu": not smd_not_bottom,
    "57_PTH_and_4_NPTH_component_holes": pad_types.get(pcbnew.PAD_ATTRIB_PTH, 0) == 57
    and pad_types.get(pcbnew.PAD_ATTRIB_NPTH, 0) == 4,
    "outline_104x92mm": abs(outline_width - 104.0) < 1e-6
    and abs(outline_height - 92.0) < 1e-6,
}

print("ClimaSmart ESP32 Rev A - R8 double-layer PTH layout audit")
print(f"Board: {outline_width:.3f} x {outline_height:.3f} mm")
print(f"Copper tracks: {dict(layers)}; minimum width {min(widths):.3f} mm")
print(f"Minimum board clearance/track rule: {pcbnew.ToMM(settings.m_MinClearance):.3f}/{pcbnew.ToMM(settings.m_TrackMinWidth):.3f} mm")
print(f"Default netclass clearance/width: {netclass['clearance']:.3f}/{netclass['track_width']:.3f} mm")
print(f"Zone clearance: {zone_defaults['min_clearance']:.3f} mm")
print(f"Vias: {len(vias)}; geometry: {[f'{pcbnew.ToMM(v.GetFrontWidth()):.2f}/{pcbnew.ToMM(v.GetDrillValue()):.2f} mm' for v in vias]}")
print(f"Drilled pads by type: {dict(pad_types)}; zones: {len(zones)}")
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {name}")
if not all(checks.values()):
    raise SystemExit(1)
