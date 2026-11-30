# PCB project files

This package adds the ClimaSmart ESP32 board designs and handoff documents to the existing AC Smart Control app repository. The native KiCad files, custom footprints, schematics, fabrication archives, parts sheets, and review reports are grouped by revision.

## Revision index

| Revision | Contents | Status |
|---|---|---|
| R10 double-layer PTH | Original Gerber/drill ZIP received 2026-11-30, checksum, and review notes | Latest received manufacturing archive. It contains 86 PTH and 4 NPTH holes. Its copper Gerbers include 0.25 mm traces and the job rules allow 0.2 mm clearance, below the engineer's 1 mm requirements. Native KiCad sources and DRC evidence were not included. Review only; do not send to fabrication against the 1 mm requirement. |
| R9 double-layer NPTH | Native KiCad project, custom libraries, design notes, DRC/ERC and drill evidence, assembly/BOM documents, Gerbers/drill, and ZIP archives | Earlier double-layer candidate. Its CAD reports are not a physical prototype. Every hole is specified non-plated; assembly requires soldering component leads from the bottom and two manual copper-wire stitches. Confirm factory acceptance, actual modules, outline size, and app/firmware integration before ordering. |
| R7 single-layer | Native KiCad project, BOM, notes, reports, true-scale trace PDF, parts PDFs, Gerbers/drill, and fabrication ZIP | Separate one-copper-side candidate with no solder mask. The engineer objected to its 104 x 92 mm size; do not treat it as approved for fabrication. |
| R7 compact review | Provisional 99 x 82 mm copy and DRC report | Review only, explicitly not for fabrication. This size has not been approved by the engineer and has not been checked against the exact physical component models. |
| R8 double-layer PTH | Historical source, assembly files, and previous manufacturing ZIP | Archived alternative. Do not send this to a factory that does not support plated through holes. |

## App and PCB integration warning

The app repository already contains the Flutter app and ESP32 firmware. The currently published firmware pin definitions are not aligned with R9:

- Firmware: DHT22 GPIO4, water ADC GPIO34, relay output GPIO2; it also defines current inputs GPIO35, GPIO32, and GPIO33.
- R9 PCB: DHT22 GPIO5, water ADC GPIO34, and relay command GPIO18 through a transistor driver. The R9 board does not expose the three current-sensor inputs used by the firmware.

Do not connect or commission the app/firmware with this PCB until the firmware pin mapping and unsupported current-monitor channels are reconciled. The relay input polarity is mediated by the R9 transistor driver and the selected active-low relay module; preserve that circuit behavior when adapting firmware.

All board dimensions and electrical checks here are CAD evidence only. No physical board has been assembled or powered. Never connect mains AC to this low-voltage PCB.
