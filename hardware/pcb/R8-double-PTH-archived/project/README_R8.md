# ClimaSmart ESP32 Rev A — R8 double-layer PTH release

R8 is the package to send to a factory that confirms **two copper layers, plated-through holes, solder mask, and a solderable surface finish**. It is based on the existing R6 circuit layout, but the two 3V3 interlayer points are treated as plated vias in the manufacturing drill output. No hand-installed wire stitches are required.

## Fabrication definition

- Board outline: 104 × 92 mm.
- Copper: F.Cu and B.Cu.
- Solder mask: F.Mask and B.Mask.
- Silkscreen: F.Silkscreen and B.Silkscreen.
- All 73 route objects are 70 B.Cu track segments, one F.Cu track segment, and two plated through vias. Routed tracks are at least 1.00 mm wide.
- Board, netclass, and copper-zone minimum clearance settings: 1.00 mm. Default track width: 1.00 mm.
- Via geometry: 1.40 mm copper diameter, 0.60 mm drill.
- Drill split: 59 PTH hits (57 component leads plus 2 vias) and 4 NPTH mounting holes.
- No manual wire stitches are specified.

The ZIP includes two copper Gerbers, two solder-mask Gerbers, two silkscreen Gerbers, the closed board outline, separate PTH and NPTH Excellon files, and fabrication notes. Upload the ZIP, not the single-sided R7 ZIP.

## Assembly orientation

Through-hole components and ESP32 socket rows are on the front side and solder from the back. The 1206 SMD passives are on the B.Cu side. The optional PCBA files are in `documentation/ASSEMBLY_NOTES_R8.txt`, `documentation/BOM_R8.csv`, and `documentation/pick_place_R8.csv`. Confirm the actual ESP32 DevKit clone, buck module, connector and transistor lead order against the parts before assembly.

## Verification and limits

- KiCad 10.0.8 PCB DRC with all severities and schematic parity: 0 violations, 0 unconnected items, 0 parity issues.
- KiCad 10.0.8 schematic ERC: 0 errors and 0 warnings.
- Layout audit and archive checks are saved under `documentation/`.
- These CAD checks do not test actual component fit, manufacturing CAM, solder quality, or powered operation. Inspect and bench-test one assembled prototype before ordering a production quantity.
