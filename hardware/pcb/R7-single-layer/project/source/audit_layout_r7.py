from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

import pcbnew


project = Path(__file__).resolve().parents[1]
board_path = project / "ClimaSmart_ESP32_RevA.kicad_pcb"
board = pcbnew.LoadBoard(str(board_path))
tracks = list(board.GetTracks())
vias = [item for item in tracks if isinstance(item, pcbnew.PCB_VIA)]
segments = [item for item in tracks if not isinstance(item, pcbnew.PCB_VIA)]
zones = list(board.Zones())
pads = [pad for footprint in board.GetFootprints() for pad in footprint.Pads()]
drilled_pads = [pad for pad in pads if pad.GetDrillSize().x or pad.GetDrillSize().y]
settings = board.GetDesignSettings()
project_settings = json.loads(
    (project / "ClimaSmart_ESP32_RevA.kicad_pro").read_text(encoding="utf-8")
)
default_netclass = next(
    item
    for item in project_settings["net_settings"]["classes"]
    if item["name"] == "Default"
)
zone_defaults = project_settings["board"]["design_settings"]["defaults"]["zones"]

layers = Counter(board.GetLayerName(item.GetLayer()) for item in segments)
widths = [pcbnew.ToMM(item.GetWidth()) for item in segments]
zone_layers = Counter(
    board.GetLayerName(layer)
    for zone in zones
    for layer in range(pcbnew.PCB_LAYER_ID_COUNT)
    if zone.GetLayerSet().Contains(layer)
)
outline = [item for item in board.GetDrawings() if item.GetLayer() == pcbnew.Edge_Cuts]
outline_points = []
for item in outline:
    if hasattr(item, "GetStart") and hasattr(item, "GetEnd"):
        outline_points.extend((item.GetStart(), item.GetEnd()))
if not outline_points:
    raise SystemExit("No linear Edge.Cuts outline found for dimensional audit")
xs = [pcbnew.ToMM(point.x) for point in outline_points]
ys = [pcbnew.ToMM(point.y) for point in outline_points]
outline_width = max(xs) - min(xs)
outline_height = max(ys) - min(ys)

min_width = min(widths, default=0.0)
min_clearance = pcbnew.ToMM(settings.m_MinClearance)
min_track_rule = pcbnew.ToMM(settings.m_TrackMinWidth)
fcu_zones = sum(
    1 for zone in zones if zone.GetLayerSet().Contains(pcbnew.F_Cu)
)
smd_front_pads = [
    f"{footprint.GetReference()}.{pad.GetNumber()}"
    for footprint in board.GetFootprints()
    for pad in footprint.Pads()
    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
    and pad.GetLayerSet().Contains(pcbnew.F_Cu)
]

checks = {
    "all_track_segments_on_B_Cu": layers == Counter({"B.Cu": len(segments)}),
    "no_vias": len(vias) == 0,
    "all_tracks_at_least_1mm": min_width >= 1.0 - 1e-6,
    "board_clearance_rule_at_least_1mm": min_clearance >= 1.0 - 1e-6,
    "board_track_rule_at_least_1mm": min_track_rule >= 1.0 - 1e-6,
    "default_netclass_clearance_at_least_1mm": default_netclass["clearance"] >= 1.0,
    "default_netclass_track_width_at_least_1mm": default_netclass["track_width"] >= 1.0,
    "default_zone_clearance_at_least_1mm": zone_defaults["min_clearance"] >= 1.0,
    "default_via_dimensions_at_least_1_4_and_0_6mm": default_netclass["via_diameter"] >= 1.4
    and default_netclass["via_drill"] >= 0.6,
    "no_F_Cu_zones": fcu_zones == 0,
    "all_SMD_pads_on_B_Cu": not smd_front_pads,
    "outline_104x92mm": abs(outline_width - 104.0) < 1e-6
    and abs(outline_height - 92.0) < 1e-6,
    "61_mechanical_holes": len(drilled_pads) == 61,
}

print("ClimaSmart ESP32 Rev A - R7 single-copper layout audit")
print(f"Board: {outline_width:.3f} x {outline_height:.3f} mm")
print(f"Tracks: {len(segments)}; copper layer counts: {dict(layers)}")
print(f"Minimum track width: {min_width:.3f} mm")
print(f"Board minimum clearance rule: {min_clearance:.3f} mm")
print(f"Board minimum track rule: {min_track_rule:.3f} mm")
print(f"Default netclass clearance/track: {default_netclass['clearance']:.3f}/{default_netclass['track_width']:.3f} mm")
print(f"Default zone clearance: {zone_defaults['min_clearance']:.3f} mm")
print(f"Default via diameter/drill: {default_netclass['via_diameter']:.3f}/{default_netclass['via_drill']:.3f} mm")
print(f"Vias: {len(vias)}; zones: {len(zones)}; zone copper layers: {dict(zone_layers)}")
print(f"Drilled pads: {len(drilled_pads)}; pad attributes: {dict(Counter(pad.GetAttribute() for pad in drilled_pads))}")
print("Note: the 57 electrical through-hole pads retain copper lands in the KiCad model; the manufacturing notes require every drilled hole to remain unplated.")
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {name}")
if not all(checks.values()):
    raise SystemExit(1)
