from __future__ import annotations

from pathlib import Path

import pcbnew


PROJECT = Path(__file__).resolve().parents[1]
BOARD_PATH = PROJECT / "ClimaSmart_ESP32_RevA.kicad_pcb"
board = pcbnew.LoadBoard(str(BOARD_PATH))
mm = pcbnew.ToMM
tol = 1e-5


def same_point(point, x_mm: float, y_mm: float) -> bool:
    return abs(mm(point.x) - x_mm) < tol and abs(mm(point.y) - y_mm) < tol


def same_segment(item, a: tuple[float, float], b: tuple[float, float]) -> bool:
    start = item.GetStart()
    end = item.GetEnd()
    return (same_point(start, *a) and same_point(end, *b)) or (
        same_point(start, *b) and same_point(end, *a)
    )


vias = [item for item in board.GetTracks() if isinstance(item, pcbnew.PCB_VIA)]
front_tracks = [
    item
    for item in board.GetTracks()
    if not isinstance(item, pcbnew.PCB_VIA) and item.GetLayer() == pcbnew.F_Cu
]

if not vias and not front_tracks:
    existing = [
        item
        for item in board.GetTracks()
        if not isinstance(item, pcbnew.PCB_VIA)
        and item.GetLayer() == pcbnew.B_Cu
        and item.GetNetname() == "/3V3"
        and same_segment(item, (63.4, 53.56), (71.0, 53.56))
    ]
    if len(existing) != 1:
        raise SystemExit("R7 already has no top copper, but the direct 3V3 route is missing")
    print("R7 single-layer conversion is already applied and verified")
    raise SystemExit(0)

if len(vias) != 2:
    raise SystemExit(f"Expected 2 R6 stitch vias, found {len(vias)}")
if any(item.GetNetname() != "/3V3" for item in vias):
    raise SystemExit("Unexpected net on stitch vias")

if len(front_tracks) != 1 or not same_segment(
    front_tracks[0], (60.8, 53.56), (69.0, 53.56)
):
    raise SystemExit("Unexpected R6 front-copper routing; inspect before conversion")

remove_tracks = [front_tracks[0], *vias]
for a, b in [((63.4, 53.56), (60.8, 53.56)), ((69.0, 53.56), (71.0, 53.56))]:
    matches = [
        item
        for item in board.GetTracks()
        if not isinstance(item, pcbnew.PCB_VIA)
        and item.GetLayer() == pcbnew.B_Cu
        and item.GetNetname() == "/3V3"
        and same_segment(item, a, b)
    ]
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one B.Cu segment {a} -> {b}, found {len(matches)}")
    remove_tracks.extend(matches)

for item in remove_tracks:
    board.Remove(item)

fp_j7 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J7")
pad15 = next(pad for pad in fp_j7.Pads() if pad.GetNumber() == "15")
if pad15.GetNetname() != "/3V3":
    raise SystemExit(f"J7 pad 15 is not on 3V3: {pad15.GetNetname()}")

new_track = pcbnew.PCB_TRACK(board)
new_track.SetStart(pad15.GetPosition())
new_track.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(71.0), pcbnew.FromMM(53.56)))
new_track.SetLayer(pcbnew.B_Cu)
new_track.SetWidth(pcbnew.FromMM(1.0))
new_track.SetNetCode(pad15.GetNetCode())
board.Add(new_track)

remaining_front = [
    item
    for item in board.GetTracks()
    if not isinstance(item, pcbnew.PCB_VIA) and item.GetLayer() == pcbnew.F_Cu
]
remaining_vias = [item for item in board.GetTracks() if isinstance(item, pcbnew.PCB_VIA)]
if remaining_front or remaining_vias:
    raise SystemExit(f"Single-layer conversion left {len(remaining_front)} F.Cu tracks and {len(remaining_vias)} vias")

if not pcbnew.SaveBoard(str(BOARD_PATH), board):
    raise SystemExit("Could not save converted R7 board")

print("Created R7 layout candidate: all tracks remain on B.Cu; no F.Cu route or vias")
print("Replaced the R6 top-layer 3V3 bridge with a direct B.Cu connection from J7.15")
