# R7 release preflight

## Source design

- KiCad 10.0.8 native board, schematic and project remain editable.
- PCB DRC with all severities, all track errors and schematic parity: 0 violations, 0 unconnected items, 0 parity issues (`native_drc_r7.txt`).
- Schematic ERC: 0 violations (`native_erc_r7.txt`).
- Layout audit: 69 track segments, all B.Cu, all at least 1.00 mm; zero vias; B.Cu zones only; no F.Cu SMD pads; 104 × 92 mm outline (`layout_audit_r7.txt`).
- Project defaults: netclass clearance and track width 1.00 mm, zone clearance 1.00 mm, via defaults 1.40/0.60 mm.
- Drill audit: 61 holes total (57 component holes + 4 mounting holes); all to be fabricated non-plated. See `drill_report.txt` and factory note.

## Manufacturing archive

- One copper Gerber: B.Cu only.
- One closed Edge.Cuts Gerber.
- One unified Excellon file, renamed NPTH because the factory process must leave every hole unplated.
- No F.Cu, solder-mask, silkscreen, paste or job-file member.
- ZIP CRC and member list verified after creation.

## Factory confirmation still required

1. They accept B.Cu as the sole copper side.
2. They will drill all 61 holes without plating, including the 57 component-lead holes.
3. They can supply a solderable exposed-copper finish and assemble the board without solder mask.

No physical board has been fabricated or powered. Exact module fit, assembly quality, and live operation require a prototype.
