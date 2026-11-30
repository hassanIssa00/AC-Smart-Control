R7 Compact Review Candidate

STATUS: REVIEW ONLY - NOT FOR FABRICATION.

This separate copy responds to the engineer's feedback that the board is too large for its component set. It uses a provisional 99 x 82 mm outline, about 15.2% less board area than the original 104 x 92 mm outline, while retaining the existing electrical footprints and routed copper. Mounting holes are symmetric at 4.5 mm from each edge. The original H1 was offset relative to the other three holes and is corrected in this candidate. The incorrect "2 NPTH stitches" silkscreen was removed; TP1 and TP3 are 1.5 mm SMD test pads on B.Cu, not drilled NPTH stitches.

KiCad DRC on the 99 x 82 mm candidate: 0 violations, 0 unconnected items, 0 schematic parity issues. Layout audit: all 69 routed segments remain on B.Cu and are at least 1.00 mm wide; no vias; board clearance rule is 1.00 mm; 61 drilled pads remain. A 96 x 82 mm trial was rejected because existing +5 V tracks reached the proposed board edge. Therefore 99 mm is only a provisional compacting of the current routing, not an optimized minimum outline.

Still required before fabrication: engineer confirmation of the intended outline size and physical-fit check against the exact ESP32 DevKit clone, power module, and connectors. The manufacturer must accept all holes as unplated and assembly without solder mask. No physical PCB has been fabricated or powered.
