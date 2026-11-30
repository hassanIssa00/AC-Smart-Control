# R8 release preflight

## CAD checks

- PCB DRC: all severities, all track errors, zone refill and schematic parity enabled; 0 violations, 0 unconnected items and 0 parity issues (`native_drc_r8.txt`).
- Schematic ERC: 0 errors and 0 warnings (`native_erc_r8.txt`).
- Project defaults: 1.00 mm netclass clearance/track width, 1.00 mm copper-zone clearance, 1.40/0.60 mm via diameter/drill.
- Board: 104 × 92 mm; 70 B.Cu segments, 1 F.Cu segment, 2 plated vias; no wire-stitch requirement.
- Drill: 59 PTH (57 component-lead holes + 2 vias) and 4 NPTH mounting holes.

## Manufacturing ZIP

- Two copper, two mask, two silkscreen and one Edge.Cuts Gerber.
- Separate PTH and NPTH Excellon files.
- Fabrication notes included.
- Archive member list and CRC validated; each archive member matches the release folder.
- Fresh KiCad Gerber and drill exports match the archived fabrication files, excluding generated timestamps.

## Factory confirmation

Confirm two copper layers, PTH plating, solder mask on both faces, suitable surface finish, accepted drill sizes, and minimum 1.00 mm copper width/clearance.

No physical PCB has been fabricated or powered. Inspect and test one prototype before quantity production.
