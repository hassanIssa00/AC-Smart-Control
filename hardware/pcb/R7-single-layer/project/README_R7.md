# ClimaSmart ESP32 Rev A — R7 single-copper manufacturing candidate

R7 is a separate manufacturing revision prepared for the factory's stated process: **one copper side only, with no solder-mask layers**. The fabrication ZIP contains only the B.Cu copper Gerber, the Edge.Cuts outline, one Excellon file containing all 61 drill hits, and a fabrication note. It contains no F.Cu, solder-mask, silkscreen, paste, or Gerber job file.

## Release state

- Board outline: 104 × 92 mm.
- Fabricated copper: one side, B.Cu only.
- All 69 routed track segments are on B.Cu and are at least 1.00 mm wide.
- Board rules, default netclass and copper-zone clearance are all 1.00 mm; default track width is 1.00 mm; default via size/drill are 1.40/0.60 mm. KiCad DRC reports no violations.
- There are no vias and no manual wire stitches in R7.
- SMD passives are placed on the B.Cu side. Through-hole components are placed on the F.Cu side and must be soldered from the B.Cu side.
- Drill file: 61 total holes: 57 component-lead holes plus 4 mounting holes. The 57 electrical pads are represented as through-hole pads in the native KiCad file to retain their B.Cu annular copper; the factory must fabricate **all 61 holes without barrel plating**.
- No solder-mask Gerbers are supplied, as requested by the factory. The factory must confirm its copper surface finish and assembly process for exposed copper before starting.

The KiCad source retains its standard two-layer CAD stackup, but its manufacturing output is intentionally one-sided: the board has no F.Cu tracks or zones, no vias, and the R7 archive contains only B.Cu copper. KiCad DRC, schematic parity, and ERC are recorded under `documentation/`.

## Before fabrication

Ask the factory to confirm all three points in `documentation/FABRICATION_NOTES_R7.txt`: B.Cu is accepted as the sole copper face, all 61 holes will be drilled without plating, and the chosen exposed-copper finish is suitable for soldering/assembly without solder mask. If any point is not supported, hold the order and revise the package to the factory's actual process.

The CAD checks do not verify the physical ESP32 clone, buck module, parts, solder joints, factory CAM interpretation, or powered operation. A first assembled prototype still needs inspection and bench testing.
