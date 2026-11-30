# Hardware/software integration checklist

## Confirmed from source files

| Signal | R9 board | Current firmware in this repository | Integration status |
|---|---|---|---|
| DHT22 DATA | GPIO5 | GPIO4 | Mismatch |
| Water sensor SIG | GPIO34 ADC1 | GPIO34 | Pin matches; calibrate sensor thresholds on hardware |
| Relay command | GPIO18 via Q1 to an active-low relay module input | GPIO2, active-high direct output | Pin/driver interface differs; verify polarity and boot-safe behavior |
| AC current channels | Not routed on R9 | GPIO35 / GPIO32 / GPIO33 defined in firmware | No R9 connector or board input |
| Bluetooth SPP | Application protocol depends on firmware | Firmware advertises ESP32_AC_SMART and text packets | Protocol still needs end-to-end device verification |

The R10 files currently available in this repository are a Gerber/drill archive only; no native schematic/PCB or DRC report was supplied. Its Gerbers include 0.25 mm trace strokes and the job file allows 0.2 mm clearances, so it cannot satisfy the stated 1 mm track/clearance requirement as delivered. Its drill report specifies 86 plated holes and 4 unplated mounting holes. Do not assume R9 pin mapping or fabrication assumptions apply to R10.

## Before calling the system integrated

1. Select the exact PCB revision and confirm its outline with the engineer.
2. Match the physical ESP32 30-pin board, buck module, relay module, and connector footprints.
3. Update and review the firmware mapping for the selected PCB; decide whether current-monitor UI/features are removed or their hardware is added.
4. Confirm safe relay states during boot, reset, Bluetooth loss, and water-sensor faults.
5. Obtain factory confirmation for the exact copper, mask, hole-plating, and soldering process.
6. Assemble one prototype, inspect all solder joints, measure the 5 V and 3.3 V rails, then perform low-voltage functional tests before any controlled load test.

DRC/ERC and clean repository history do not prove physical fit, electrical operation, or safe mains switching. No mains-voltage wiring is documented as part of this low-voltage PCB.
