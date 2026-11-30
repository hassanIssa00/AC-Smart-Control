# ClimaSmart R10 manufacturing archive

This directory preserves the R10 Gerber and drill archive received on 2026-11-30. The archive passed ZIP integrity checking and is stored unchanged. It contains 15 files: two copper layers, two solder-mask layers, paste and silkscreen files, board profile, a Gerber job file, separate PTH and NPTH Excellon drill files, drill maps, and a drill report.

## Manufacturing data read from the archive

- Board type: 2 copper layers; the Gerber job reports 104.05 x 92.05 mm. The Edge.Cuts coordinates span 104 x 92 mm.
- Drilling: 86 PTH hits (0.4, 0.6, 0.8, 1.0, and 1.6 mm tools) plus 4 NPTH mounting holes (3.2 mm).
- The Gerber copper files use 0.25 mm circular apertures for routed D01 strokes, so the actual exported traces include 0.25 mm widths. The Gerber job's embedded design rules state `MinLineWidth: 0.25 mm` and `PadToPad`, `PadToTrack`, and `TrackToTrack: 0.2 mm`.

## Review status

**Archive only; do not send this package to fabrication under the engineer's stated 1 mm minimum track-width and 1 mm minimum clearance requirements.** The exported copper traces use 0.25 mm strokes, and the job rules allow 0.2 mm clearances, both below the stated limits. A full native KiCad project and DRC report were not included, so other copper geometry and electrical connectivity have not been independently verified from source. The job file marks 86 holes PTH, so the selected factory must explicitly support plated-through holes. Confirm its drilling, mask, copper-finish, and assembly capabilities before considering this revision.

No physical prototype or powered functional test is represented by these files. Firmware-to-board pin mapping and the actual module footprints also remain unverified from this manufacturing-only archive.

## Files

- `ClimaSmart_R10_Gerber_Drill.zip` — original archive, unchanged.
- `SHA256SUMS.txt` — archive integrity digest.
