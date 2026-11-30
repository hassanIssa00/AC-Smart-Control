from __future__ import annotations

import base64
import html
from pathlib import Path
import re
import subprocess
import time


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "outputs" / "R9_Final_Review" / "assets"
WORK = ROOT.parent / "tmp" / "pdfs"
PCB_SVG = WORK / "pcb_svg"
SCH_SVG = WORK / "sch_svg"
OUT_DIR = ROOT / "outputs" / "R9_Final_Review_2026-11-19"
THREE_D_RENDER = OUT_DIR / "ClimaSmart_ESP32_R9_Final_3D_View_Eng_Hassan_Issa.png"
OUT_PDF = OUT_DIR / "ClimaSmart_ESP32_R9_Engineering_Design_Manufacturing_Handoff_EN_2026-11-20.pdf"
HTML_PATH = WORK / "ClimaSmart_ESP32_R9_Engineering_Design_Manufacturing_Handoff_EN_2026-11-20.html"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
KICAD = ROOT.parent / ".tools" / "KiCad" / "bin" / "kicad-cli.exe"
PCB = ROOT / "ClimaSmart_ESP32_RevA.kicad_pcb"
SCH = ROOT / "ClimaSmart_ESP32_RevA.kicad_sch"
PAGE_COUNT = 15


def data_uri(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(suffix)
    if not mime:
        raise ValueError(f"Unsupported image: {path}")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def svg_uri(text: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(text.encode("utf-8")).decode("ascii")


def svg_image(text: str, alt: str, cls: str = "") -> str:
    return f'<img class="{cls}" src="{svg_uri(text)}" alt="{e(alt)}">'


def e(text: str) -> str:
    return html.escape(text, quote=True)


def img(path: Path, alt: str = "", cls: str = "") -> str:
    return f'<img class="{cls}" src="{data_uri(path)}" alt="{e(alt)}">'


def svg_card(inner: str, width: int = 1000, height: int = 320) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
    <defs><style>
    .t{{font:700 24px Arial,sans-serif;fill:#17304c}} .s{{font:16px Arial,sans-serif;fill:#506176}}
    .tiny{{font:14px Arial,sans-serif;fill:#4a5a6b}} .box{{fill:#f7fafc;stroke:#bfd0df;stroke-width:2}}
    .line{{stroke:#20a77b;stroke-width:7;fill:none;stroke-linecap:round;stroke-linejoin:round}}
    .arrow{{fill:#20a77b}} .accent{{fill:#eaa444}} .dark{{fill:#17304c}} .green{{fill:#e8f6ef;stroke:#20a77b;stroke-width:3}}
    </style></defs><rect x="2" y="2" width="996" height="316" rx="20" fill="#ffffff" stroke="#d7e1ea" stroke-width="3"/>{inner}</svg>"""


ARCH = svg_card("""
<rect class="box" x="28" y="100" width="130" height="112" rx="14"/><text class="t" x="93" y="145" text-anchor="middle">12 V DC</text><text class="s" x="93" y="176" text-anchor="middle">adapter</text>
<path class="line" d="M158 156H205"/><path class="arrow" d="M205 145l18 11-18 11z"/>
<rect class="box" x="223" y="100" width="145" height="112" rx="14"/><text class="t" x="295" y="145" text-anchor="middle">J1 + D0</text><text class="s" x="295" y="176" text-anchor="middle">input / protection</text>
<path class="line" d="M368 156H414"/><path class="arrow" d="M414 145l18 11-18 11z"/>
<rect class="box" x="432" y="100" width="150" height="112" rx="14"/><text class="t" x="507" y="145" text-anchor="middle">J5 / Buck</text><text class="s" x="507" y="176" text-anchor="middle">regulated 5 V</text>
<path class="line" d="M582 156H632"/><path class="arrow" d="M632 145l18 11-18 11z"/>
<rect class="green" x="650" y="100" width="150" height="112" rx="14"/><text class="t" x="725" y="145" text-anchor="middle">ESP32</text><text class="s" x="725" y="176" text-anchor="middle">30-pin DevKit</text>
<path class="line" d="M800 156H835V76H890"/><path class="arrow" d="M890 65l18 11-18 11z"/>
<rect class="box" x="842" y="26" width="140" height="70" rx="12"/><text class="t" x="912" y="55" text-anchor="middle">5 V relay</text><text class="s" x="912" y="79" text-anchor="middle">GPIO18 / Q1</text>
<path class="line" d="M800 156H835V250H886"/><path class="arrow" d="M886 239l18 11-18 11z"/>
<rect class="box" x="842" y="216" width="140" height="78" rx="12"/><text class="t" x="912" y="248" text-anchor="middle">External</text><text class="s" x="912" y="274" text-anchor="middle">DHT22 / water</text>
<text class="tiny" x="500" y="280" text-anchor="middle">Low-voltage DC control board only • no AC mains on the PCB</text>
""", 1000, 320)

PROCESS = svg_card("""
<g>
<rect class="box" x="26" y="72" width="145" height="168" rx="15"/><circle class="accent" cx="54" cy="101" r="18"/><text class="t" x="54" y="109" text-anchor="middle">1</text><text class="t" x="98" y="142" text-anchor="middle">Requirements</text><text class="s" x="98" y="175" text-anchor="middle">I/O, power,</text><text class="s" x="98" y="199" text-anchor="middle">factory limits</text>
<rect class="box" x="190" y="72" width="145" height="168" rx="15"/><circle class="accent" cx="218" cy="101" r="18"/><text class="t" x="218" y="109" text-anchor="middle">2</text><text class="t" x="263" y="142" text-anchor="middle">Schematic</text><text class="s" x="263" y="175" text-anchor="middle">nets and</text><text class="s" x="263" y="199" text-anchor="middle">pin mapping</text>
<rect class="box" x="354" y="72" width="145" height="168" rx="15"/><circle class="accent" cx="382" cy="101" r="18"/><text class="t" x="382" y="109" text-anchor="middle">3</text><text class="t" x="428" y="142" text-anchor="middle">Footprints</text><text class="s" x="428" y="175" text-anchor="middle">mechanical</text><text class="s" x="428" y="199" text-anchor="middle">fit checks</text>
<rect class="box" x="518" y="72" width="145" height="168" rx="15"/><circle class="accent" cx="546" cy="101" r="18"/><text class="t" x="546" y="109" text-anchor="middle">4</text><text class="t" x="592" y="142" text-anchor="middle">PCB layout</text><text class="s" x="592" y="175" text-anchor="middle">routing and</text><text class="s" x="592" y="199" text-anchor="middle">clearance</text>
<rect class="box" x="682" y="72" width="145" height="168" rx="15"/><circle class="accent" cx="710" cy="101" r="18"/><text class="t" x="710" y="109" text-anchor="middle">5</text><text class="t" x="756" y="142" text-anchor="middle">Fabrication</text><text class="s" x="756" y="175" text-anchor="middle">Gerber and</text><text class="s" x="756" y="199" text-anchor="middle">NPTH drill</text>
<rect class="green" x="846" y="72" width="128" height="168" rx="15"/><circle class="accent" cx="874" cy="101" r="18"/><text class="t" x="874" y="109" text-anchor="middle">6</text><text class="t" x="916" y="142" text-anchor="middle">Assembly</text><text class="s" x="916" y="175" text-anchor="middle">inspect and</text><text class="s" x="916" y="199" text-anchor="middle">bench-test</text>
<path class="line" d="M171 156h18M335 156h18M499 156h18M663 156h18M827 156h19"/>
</g>
""", 1000, 320)

NPTH = svg_card("""
<rect x="80" y="87" width="840" height="28" fill="#dcae49"/><text class="t" x="500" y="78" text-anchor="middle">TOP COPPER + OPEN MASK</text>
<rect x="80" y="115" width="840" height="118" fill="#e9d9ba" stroke="#a18a66" stroke-width="2"/><text class="t" x="325" y="177" text-anchor="middle">FR-4 CORE</text><text class="s" x="702" y="168" text-anchor="middle">NO PLATED BARREL</text><text class="s" x="702" y="191" text-anchor="middle">through the drilled hole</text>
<rect x="80" y="233" width="840" height="28" fill="#dcae49"/><text class="t" x="500" y="292" text-anchor="middle">BOTTOM COPPER + OPEN MASK</text>
<ellipse cx="500" cy="173" rx="70" ry="58" fill="#ffffff" stroke="#6d7d8e" stroke-width="3" stroke-dasharray="9 8"/><text class="tiny" x="500" y="178" text-anchor="middle">0.6 mm NPTH</text>
<path d="M500 102V245" stroke="#bd6d23" stroke-width="16" stroke-linecap="round"/><circle cx="500" cy="102" r="14" fill="#bd6d23"/><circle cx="500" cy="245" r="14" fill="#bd6d23"/>
<text class="s" x="500" y="45" text-anchor="middle">One solid tinned wire is fitted through each stitch hole and soldered on both faces.</text>
""", 1000, 320)

TESTFLOW = svg_card("""
<rect class="box" x="35" y="93" width="185" height="125" rx="16"/><text class="t" x="128" y="137" text-anchor="middle">1 • Visual</text><text class="s" x="128" y="170" text-anchor="middle">polarity, solder,</text><text class="s" x="128" y="194" text-anchor="middle">stitch wires</text>
<path class="line" d="M220 155h42"/><path class="arrow" d="M262 144l18 11-18 11z"/>
<rect class="box" x="280" y="93" width="185" height="125" rx="16"/><text class="t" x="373" y="137" text-anchor="middle">2 • Unpowered</text><text class="s" x="373" y="170" text-anchor="middle">continuity and</text><text class="s" x="373" y="194" text-anchor="middle">short checks</text>
<path class="line" d="M465 155h42"/><path class="arrow" d="M507 144l18 11-18 11z"/>
<rect class="box" x="525" y="93" width="185" height="125" rx="16"/><text class="t" x="618" y="137" text-anchor="middle">3 • Power stage</text><text class="s" x="618" y="170" text-anchor="middle">12 V input, verify</text><text class="s" x="618" y="194" text-anchor="middle">regulated 5 V</text>
<path class="line" d="M710 155h42"/><path class="arrow" d="M752 144l18 11-18 11z"/>
<rect class="green" x="770" y="93" width="190" height="125" rx="16"/><text class="t" x="865" y="137" text-anchor="middle">4 • Function</text><text class="s" x="865" y="170" text-anchor="middle">ESP32, sensors,</text><text class="s" x="865" y="194" text-anchor="middle">relay command</text>
<text class="tiny" x="500" y="270" text-anchor="middle">Perform on one assembled sample before approving a production quantity.</text>
""", 1000, 320)

PORTS = svg_card("""
<rect class="box" x="25" y="45" width="455" height="104" rx="14"/><text class="t" x="252" y="78" text-anchor="middle">J1 • 12 V DC INPUT</text><circle cx="150" cy="115" r="22" fill="#e8f6ef" stroke="#20a77b" stroke-width="3"/><circle cx="350" cy="115" r="22" fill="#eef2f7" stroke="#718198" stroke-width="3"/><text class="s" x="150" y="121" text-anchor="middle">1 +12 V</text><text class="s" x="350" y="121" text-anchor="middle">2 GND</text>
<rect class="box" x="520" y="45" width="455" height="104" rx="14"/><text class="t" x="748" y="78" text-anchor="middle">J2 • EXTERNAL 5 V RELAY</text><text class="s" x="590" y="120">Pin 1 IN</text><text class="s" x="710" y="120">Pin 2 GND</text><text class="s" x="850" y="120">Pin 3 +5 V</text>
<rect class="box" x="25" y="175" width="455" height="104" rx="14"/><text class="t" x="252" y="210" text-anchor="middle">J3 • DHT22 (OFF-BOARD)</text><text class="s" x="90" y="250">Pin 1 DATA / GPIO5</text><text class="s" x="240" y="250">Pin 2 GND</text><text class="s" x="350" y="250">Pin 3 3V3</text>
<rect class="box" x="520" y="175" width="455" height="104" rx="14"/><text class="t" x="748" y="210" text-anchor="middle">J4 • WATER SENSOR (OFF-BOARD)</text><text class="s" x="590" y="250">Pin 1 SIG / GPIO34</text><text class="s" x="735" y="250">Pin 2 GND</text><text class="s" x="850" y="250">Pin 3 3V3</text>
""", 1000, 320)

BUCK3 = svg_card("""
<rect x="270" y="50" width="460" height="220" rx="24" fill="#25435e" stroke="#17304c" stroke-width="6"/>
<text x="500" y="105" text-anchor="middle" style="font:700 30px Arial;fill:white">5 V BUCK MODULE</text>
<circle cx="365" cy="215" r="26" fill="#e6b84c"/><circle cx="500" cy="215" r="26" fill="#e6b84c"/><circle cx="635" cy="215" r="26" fill="#e6b84c"/>
<text x="365" y="175" text-anchor="middle" class="t">IN</text><text x="500" y="175" text-anchor="middle" class="t">GND</text><text x="635" y="175" text-anchor="middle" class="t">OUT</text>
<text class="s" x="500" y="300" text-anchor="middle">Pin-order illustration only • confirm module outline and pin order before soldering</text>
""", 1000, 320)

TIMELINE = svg_card("""
<line x1="94" y1="155" x2="906" y2="155" stroke="#bfd0df" stroke-width="8"/>
<g><circle cx="110" cy="155" r="35" fill="#20a77b"/><text x="110" y="165" text-anchor="middle" style="font:700 27px Arial;fill:white">1</text><text class="t" x="110" y="225" text-anchor="middle">Design</text><text class="s" x="110" y="255" text-anchor="middle">Requirements + CAD</text>
<circle cx="305" cy="155" r="35" fill="#20a77b"/><text x="305" y="165" text-anchor="middle" style="font:700 27px Arial;fill:white">2</text><text class="t" x="305" y="225" text-anchor="middle">Fabricate</text><text class="s" x="305" y="255" text-anchor="middle">2-layer, all NPTH</text>
<circle cx="500" cy="155" r="35" fill="#eaa444"/><text x="500" y="165" text-anchor="middle" style="font:700 27px Arial;fill:white">3</text><text class="t" x="500" y="225" text-anchor="middle">Assemble</text><text class="s" x="500" y="255" text-anchor="middle">bottom-side solder</text>
<circle cx="695" cy="155" r="35" fill="#eaa444"/><text x="695" y="165" text-anchor="middle" style="font:700 27px Arial;fill:white">4</text><text class="t" x="695" y="225" text-anchor="middle">Bench test</text><text class="s" x="695" y="255" text-anchor="middle">single prototype</text>
<circle cx="890" cy="155" r="35" fill="#e16d62"/><text x="890" y="165" text-anchor="middle" style="font:700 27px Arial;fill:white">5</text><text class="t" x="890" y="225" text-anchor="middle">Release gate</text><text class="s" x="890" y="255" text-anchor="middle">factory approval</text></g>
""", 1000, 320)


def panel(title: str, body: str, cls: str = "panel") -> str:
    return f'<div class="{cls}"><h2>{title}</h2>{body}</div>'


def table(headers: list[str], rows: list[list[str]], cls: str = "data") -> str:
    return '<table class="' + cls + '"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows) + '</tbody></table>'


def card_image(path: Path, title: str, note: str, cls: str = "photo-card") -> str:
    return f'<div class="{cls}">{img(path,title)}<b>{e(title)}</b><span>{e(note)}</span></div>'


def page(n: int, title: str, kicker: str, body: str, tag: str = "ENGINEERING HANDOFF") -> str:
    return f"""<section class="page">
    <header class="pagehead"><div class="brand">CLIMASMART <span>ESP32 / REV A / R9</span></div><div class="tag">{tag}</div><h1>{title}</h1><p>{kicker}</p></header>
    <main>{body}</main>
    <footer><span>ClimaSmart ESP32 Rev A • R9 • Design and manufacturing handoff</span><span>{n:02d} / {PAGE_COUNT}</span></footer>
    </section>"""


def make_pages() -> list[str]:
    fab = PCB_SVG / "ClimaSmart_ESP32_RevA-F_Fab.svg"
    silk = PCB_SVG / "ClimaSmart_ESP32_RevA-F_Silkscreen.svg"
    bcu = PCB_SVG / "ClimaSmart_ESP32_RevA-B_Cu.svg"
    fcu = PCB_SVG / "ClimaSmart_ESP32_RevA-F_Cu.svg"
    schematic = SCH_SVG / "ClimaSmart_ESP32_RevA.svg"
    if not all(p.exists() for p in [fab, silk, bcu, fcu, schematic, THREE_D_RENDER]):
        raise FileNotFoundError("Missing KiCad-generated SVG reference images")

    cover_body = f"""
      <div class="covergrid">
        <div class="hero-board">{img(fab,'KiCad R9 top component and fabrication drawing','boardimage')}<div class="caption">KiCad-derived top fabrication view. This is a CAD drawing, not a photograph of a manufactured PCB.</div></div>
        <div class="cover-side">
          <div class="status"><b>DOCUMENT PURPOSE</b><span>Design process, PCB fabrication requirements, assembly sequence, wiring, and prototype validation plan.</span></div>
          <div class="stats"><div><b>104 × 92 mm</b><small>board outline</small></div><div><b>2 copper layers</b><small>F.Cu + B.Cu</small></div><div><b>ALL NPTH</b><small>63 drilled hits</small></div><div><b>≥ 1.00 mm</b><small>track / clearance</small></div></div>
          <div class="notice red"><b>Verification boundary</b><br>KiCad design checks are recorded. No physical board, soldering validation, or powered functional test has been completed yet.</div>
          <div class="cover-small">Controlled design snapshot: ClimaSmart_ESP32_RevA.kicad_sch / .kicad_pcb • R9 fabrication output only.</div>
        </div>
      </div>
      <div class="cover-note"><b>Manufacturer process:</b> double-sided copper with no plated through holes. All component leads require bottom-side soldering; both manual interlayer stitch wires require solder on both faces.</div>
    """

    architecture_body = f"""
      {panel('Design objectives', '<ul><li>Mount the specified RAM ESP-32S 30-pin DevKit through two female socket rows.</li><li>Provide off-board 3-wire outputs for a 5 V relay module, DHT22, and analog water sensor.</li><li>Accept 12 V DC and generate regulated 5 V for the ESP32 VIN pin and relay supply; provide 3V3 to sensors.</li><li>Use a green LED as a GPIO18 relay-command indicator.</li><li>Keep GPIO2 / D2 and GPIO3 / D3 (RX0) unconnected on the PCB.</li><li>Keep the PCB low-voltage DC only; no AC mains wiring on the board.</li></ul>')}
      <div class="diagram">{svg_image(ARCH,'System power and signal block diagram')}</div>
      <div class="two-col"><div class="notice"><b>Power path</b><br>12 V input → D0 reverse-polarity protection → fixed 5 V Buck module at J5 → ESP32 VIN/5V and relay supply. The ESP32 provides 3V3 to sensor connectors.</div><div class="notice"><b>Control path</b><br>GPIO18 drives the relay input through Q1. LED1 follows the command signal only; it does not prove that the relay contacts or air conditioner are operating.</div></div>
      <div class="diagram process">{svg_image(PROCESS,'PCB design and manufacturing process flow')}</div>
    """

    schematic_left = SCH_SVG / "ClimaSmart_ESP32_RevA-schematic_power.svg"
    schematic_right = SCH_SVG / "ClimaSmart_ESP32_RevA-schematic_io.svg"
    original_schematic = schematic.read_text(encoding="utf-8")
    crop_pattern = r'width="[^\"]+"\s+height="[^\"]+"\s+viewBox="[^\"]+"'
    schematic_left.write_text(re.sub(crop_pattern, 'width="190mm" height="270mm" viewBox="0 20 190 240"', original_schematic, count=1), encoding="utf-8")
    schematic_right.write_text(re.sub(crop_pattern, 'width="190mm" height="270mm" viewBox="230 15 190 215"', original_schematic, count=1), encoding="utf-8")

    schematic_power_body = f"""
      <div class="schematic-full">{img(schematic_left,'KiCad schematic crop showing DC input, reverse-polarity protection, decoupling, 5 V Buck interface, and ESP32 socket rows','schematicimage')}</div>
      {panel('Design step 1 • Requirements to power schematic', '<p>The 12 V DC input, reverse-polarity protection, filtering, and 5 V conversion were captured as named nets before PCB placement.</p><ul><li>J1: pin 1 = VIN_RAW / +12 V; pin 2 = GND.</li><li>D0 1N5822: anode toward VIN_RAW; banded cathode toward VIN_PROT / J5 pin 1.</li><li>J5: pin 1 = VIN_PROT / IN; pin 2 = GND; pin 3 = +5 V OUT.</li><li>J6/J7 socket rows are the fixed interface to the selected 30-pin ESP32.</li></ul>')}
      <div class="notice amber"><b>Source view:</b> this enlarged left-hand crop is taken from the R9 KiCad schematic. Use the native schematic and netlist for full-sheet inspection and exact electrical connectivity.</div>
    """

    schematic_io_body = f"""
      <div class="schematic-full">{img(schematic_right,'KiCad schematic crop showing sensor connectors, relay driver, status LED, and test points','schematicimage')}</div>
      <div class="two-col"><div>{panel('Design step 2 • I/O schematic', '<ul><li>J3 DHT22: DATA / GND / 3V3; R3 is the 4.7 kΩ pull-up.</li><li>J4 water sensor: SIG / GND / 3V3; GPIO34 is the ADC input.</li><li>J2 relay module: IN / GND / +5 V; Q1 provides the active-low interface.</li><li>LED1 indicates GPIO18 command only.</li></ul>')}</div><div>{panel('ESP32 30-pin map', table(['Function','Socket pin'], [['Water ADC / GPIO34','J6 pin 4'],['Relay command / GPIO18','J7 pin 7'],['DHT data / GPIO5','J7 pin 8'],['VIN / 5 V','J6 pin 15'],['3V3','J7 pin 15'],['GND','J6/J7 pin 14'],['D2 / GPIO2','Not connected'],['D3 / GPIO3 / RX0','Not connected']]))}</div></div>
      <div class="notice"><b>Model-specific mapping:</b> these positions apply only to the selected RAM ESP-32S 30-pin board. Match its printed pin names before installation; other 30-pin boards can use a different pin order.</div>
    """

    footprint_body = f"""
      <div class="split footprint-top"><div class="board-view">{img(fab,'KiCad R9 front fabrication footprint view','boardimage')}<div class="caption">Front fabrication layer: component outlines, reference designators, and board outline.</div></div>
      <div>{panel('Design step 3 • Footprints and fit', '<p>Footprints were assigned to board-mounted connectors and passives; ESP32 and Buck install as removable modules through sockets.</p><ul><li>Board outline: <b>104 × 92 mm</b>.</li><li>ESP32: exact RAM ESP-32S 30-pin, 15 pins per row, 2.54 mm pitch; USB toward marked lower edge.</li><li>J1: CUI TB007-508-02 two-position horizontal terminal block, 5.08 mm pitch.</li><li>J5: three-pin female socket, ordered IN / GND / OUT for FARES FB-0077.</li><li>J2/J3/J4: three-pin external interface headers, 2.54 mm pitch.</li><li>Bottom SMT: C4 and R3–R8; through-hole parts mount from top and solder to bottom copper.</li></ul>')}
      <div class="photo-grid three">{card_image(ASSETS/'esp32.jpg','RAM ESP-32S 30-pin','Exact family / pin order must match.')}{card_image(ASSETS/'female.jpg','Female socket strip','Cut for J5 and ESP32 rows.')}{card_image(ASSETS/'male.jpg','Male header strip','Cut into three 3-pin connectors.')}</div>
      <div class="notice amber"><b>Mechanical fit check is still required:</b> compare the purchased part body, lead spacing, pin order, and height with the KiCad footprints before soldering. The two-position J1 drawing and product photo are references; the specified part is TB007-508-02.</div></div></div>
    """

    layout_body = f"""
      <div class="two-col layout-images">
        <div class="board-panel"><div class="layer-label bottom">B.Cu • Bottom copper</div>{img(bcu,'KiCad-generated bottom copper route view','layerimage')}<p>The primary routing layer. Recorded audit: 70 copper segments; minimum segment width 1.00 mm.</p></div>
        <div class="board-panel"><div class="layer-label top">F.Cu • Top copper</div>{img(fcu,'KiCad-generated top copper route view','layerimage')}<p>The only top-side route is the short 3V3 segment between the two designated stitch holes.</p></div>
      </div>
      <div class="three-col"><div class="notice"><b>Design step 4 • Placement</b><br>Place power input/protection, regulator socket, ESP32 sockets, and external I/O for clear wiring access.</div><div class="notice"><b>Design step 5 • Routing</b><br>Route component nets mainly on B.Cu to accommodate the no-PTH manufacturing process.</div><div class="notice"><b>Rule target</b><br>Minimum track width ≥ 1.00 mm and copper clearance ≥ 1.00 mm; recorded static audit passed these requirements.</div></div>
      <div class="caption">Layer views exported directly from the R9 KiCad PCB source. F.Cu and B.Cu are separate layers, not a single-layer image.</div>
    """

    fab_body = f"""
      <div class="split fab-layout"><div>
      <div class="diagram">{svg_image(NPTH,'Cross section of an NPTH hole with manual copper-wire stitch')}</div>
        {panel('What NPTH means for this board', '<p>All 63 drilled hits are non-plated through holes. Copper annuli may appear on both faces, but there is no conductive copper barrel through the FR-4. A top annulus is not automatically connected to a bottom annulus.</p><p>Component leads are inserted from the top and soldered to the bottom copper pads. The only F.Cu signal route is bridged to B.Cu by the two dedicated solid-wire stitches.</p>')}
      </div><div>
        {panel('R9 fabrication profile', table(['Item','Released requirement'], [['Board material / size','FR-4 • 104 × 92 mm'],['Copper stack','2 layers • F.Cu + B.Cu'],['Copper clearance','≥ 1.00 mm'],['Track width','≥ 1.00 mm'],['Via stitch geometry','2 holes • 0.60 mm drill • 1.40 mm copper land'],['Drill policy','ALL holes NPTH • one combined Excellon file'],['Drill hit count','63 total: 59 electrical + 4 mounting'],['Solder mask','F.Mask and B.Mask; copper lands exposed per Gerbers']]))}
        {panel('ALL_NPTH drill chart', table(['Drill diameter','Hits'], [['0.60 mm','2'],['0.80 mm','11'],['1.00 mm','42'],['1.60 mm','4'],['3.20 mm','4']]))}
      </div></div>
      <div class="notice red"><b>Important output distinction:</b> use the R9 release folder’s single <b>ALL_NPTH.drl</b>. Do not substitute a raw KiCad drill export that may still classify electrical holes as plated.</div>
    """

    outputs_body = f"""
      <div class="split outputs-grid"><div>
        {panel('Design step 6 • Production data', '<p>The R9 print set contains separate Gerber layers for copper, solder mask, silkscreen, and board outline, plus one combined ALL_NPTH Excellon drill file and fabrication notes.</p>')}
        {table(['Manufacturing file','Purpose'], [['F_Cu.gbr','Top copper artwork'],['B_Cu.gbr','Bottom copper artwork'],['F_Mask.gbr / B_Mask.gbr','Top and bottom solder-mask openings'],['F_Silkscreen.gbr / B_Silkscreen.gbr','Top and bottom legend'],['Edge_Cuts.gbr','Board perimeter and cutouts'],['ALL_NPTH.drl','Single combined non-plated drill file'],['R9_Fabrication_Notes.txt','Stack, routing, drill, and assembly instructions']], 'data compact')}
        <div class="notice"><b>Release control:</b> manufacturing files are under <b>release_R9/print_ready_files</b>. Keep R8, R6, and R7 exports separate; do not mix generations.</div>
      </div><div>
        <div class="board-panel">{img(fab,'KiCad R9 front fabrication and component reference view','layerimage')}<div class="caption">Front fabrication view with component outlines and reference designators.</div></div>
        {panel('Design step 7 • Export / review', '<ol><li>Export the required Gerber layers and board edge.</li><li>Export one combined drill file and classify every hole NPTH.</li><li>Open the exact release files in a Gerber viewer.</li><li>Check board outline, layer orientation, mask apertures, drill centers, and silkscreen.</li><li>Compare the release set against its SHA-256 manifest before handoff.</li></ol>')}
        <div class="notice amber"><b>Assembly data:</b> this is a bare-board fabrication package. It does not include solder paste Gerbers or a complete automated SMT assembly package.</div>
      </div></div>
    """

    assembly_body = f"""
      <div class="assembly-steps">
        <div class="step"><span>01</span><b>Incoming bare-board inspection</b><p>Check outline, drill pattern, mask openings, copper finish, and absence of plated barrels. Reject if any land is masked or any required stitch hole is missing.</p></div>
        <div class="step"><span>02</span><b>Bottom-side SMT</b><p>Install C4 (100 nF, 1206) and R3–R8 (1206). Verify values and orientation before soldering.</p></div>
        <div class="step"><span>03</span><b>Manual interlayer stitches</b><p>Install one 0.25–0.35 mm tinned solid wire in each 0.60 mm stitch hole. Solder both ends to the exposed copper lands on both faces.</p></div>
        <div class="step"><span>04</span><b>Top through-hole parts</b><p>Install J1, sockets J2–J7, D0, C1–C3, Q1, and LED1 from the top. Solder component leads to B.Cu pads from the bottom face.</p></div>
        <div class="step"><span>05</span><b>Install plug-in modules last</b><p>Fit the exact 30-pin ESP32 and 3-pin 5 V Buck only after soldering and inspection. ESP32 USB faces the marked lower edge.</p></div>
        <div class="step"><span>06</span><b>External wiring and bench check</b><p>Connect the relay, DHT22, and water sensor to J2/J3/J4 using labeled three-wire leads; follow the pin tables on page 8.</p></div>
      </div>
      <div class="photo-grid five">{card_image(ASSETS/'resistor.jpg','1206 resistors','Reference package image; check printed value.')}{card_image(ASSETS/'cap_1206_illustration.png','C4 • 100 nF / 1206','Illustrative size drawing.')}{card_image(ASSETS/'diode.jpg','D0 • 1N5822','Band toward protected Buck input.')}{card_image(ASSETS/'transistor.jpg','Q1 • 2N3904','Check physical E-B-C pin order.')}{card_image(ASSETS/'led.jpg','LED1 • green / 3 mm','Observe anode and cathode.')}</div>
      <div class="photo-grid five second">{card_image(ASSETS/'cap.jpg','C1 / C3 • 220 µF','Radial electrolytic; observe polarity.')}{card_image(ASSETS/'disc.jpg','C2 • 100 nF PF104','Disc capacitor; check lead pitch.')}{card_image(ASSETS/'stitch_wire_illustration.png','WB1 / WB2','Illustration of required manual jumper.')}{card_image(ASSETS/'cui_terminal_series.jpg','J1 reference only','Photo is 3-position; R9 requires 2-position.')}{card_image(ASSETS/'female.jpg','J5 / J6 / J7','Female sockets soldered to PCB.')}</div>
      <div class="notice red"><b>NPTH assembly rule:</b> through-hole component leads do not conduct through the hole wall. Do not rely on top copper rings for continuity. Both stitch jumpers are electrically mandatory.</div>
    """

    wiring_body = f"""
      <div class="diagram ports">{svg_image(PORTS,'Input and three-pin external connector pinout diagram')}</div>
      <div class="split wiring-split"><div>
        {table(['Connector / pin','Connection'], [['J1-1','+12 V DC input'],['J1-2','GND'],['J5-1 / 2 / 3','Buck IN / GND / fixed +5 V OUT'],['J2-1 / 2 / 3','Relay IN / GND / +5 V'],['J3-1 / 2 / 3','DHT22 DATA / GND / +3V3'],['J4-1 / 2 / 3','Water SIG / GND / +3V3']], 'data compact')}
        <div class="notice amber"><b>Relay module:</b> use the specified 5 V KIT.M2 and set its trigger jumper to LOW. Relay contact terminals (COM/NO/NC) are separate from J2 control pins.</div>
      </div><div>
        <div class="buck-fig">{svg_image(BUCK3,'Three-pin fixed five-volt Buck module pin order')}</div>
        <div class="photo-grid three">{card_image(ASSETS/'dht22.jpg','DHT22 / AM2302','Off-board sensor; bare 4th pin is NC.')}{card_image(ASSETS/'water.jpg','C43 water sensor','Off-board analog output; power at 3V3.')}{card_image(ASSETS/'relay.jpg','5 V relay module','Off-board; use LOW trigger.')}</div>
        <div class="notice"><b>Power details:</b> D0 anode faces J1 positive / VIN_RAW; banded cathode faces VIN_PROT / Buck input. Check polarity before applying power. Do not connect 220 V AC to this PCB.</div>
      </div></div>
    """

    qa_body = f"""
      <div class="statusbar"><div class="pass"><b>RECORDED CAD CHECKS</b><span>DRC: 0 violations / 0 unconnected pads / 0 footprint errors</span></div><div class="pass"><b>SCHEMATIC CHECK</b><span>ERC: 0 errors / 0 warnings in final report</span></div><div class="pass"><b>LAYOUT AUDIT</b><span>1.00 mm min routes / 1.00 mm min clearance / top route is stitch link</span></div></div>
      <div class="two-col evidence-layers"><div class="board-panel"><div class="layer-label bottom">B.Cu routing evidence</div>{img(bcu,'R9 bottom copper image from KiCad','layerimage')}<p>Gerber artwork checked against the board source.</p></div><div class="board-panel"><div class="layer-label top">F.Cu stitch-link evidence</div>{img(fcu,'R9 top copper image from KiCad','layerimage')}<p>Top-layer copper is limited to the required stitch bridge.</p></div></div>
      <div class="split"><div>
        {panel('Design verification evidence', table(['Check','Recorded result','Meaning'], [['Board outline','104 × 92 mm','Within stated maximum size'],['Copper routes','70 B.Cu segments + 1 F.Cu segment','Primary routing on bottom; one stitch-linked top segment'],['Masks','59/59 electrical drill centers open on each face','Verified from R9 release QA record'],['Drill export','63 hits, all NPTH','Use combined release drill file'],['Solder lands','1.00 mm drill / 1.50 mm land at headers; 1.04 mm gap','0.25 mm radial annulus needs supplier acceptance']], 'data compact'))}
      </div><div>
        {panel('What has not been verified physically', '<ul><li>Actual component fit, height, and pin-order match after purchasing.</li><li>Factory process acceptance for all-NPTH component assembly and bottom-side soldering.</li><li>Manual wire stitches installed and continuity confirmed on a fabricated board.</li><li>Regulator output under load, sensor readings, relay switching, and sustained ESP32 operation.</li><li>Actual board quality, solderability, and finished copper integrity.</li></ul>')}
        <div class="notice red"><b>Do not describe these as passing tests:</b> DRC/ERC and export audits are CAD checks. They do not prove that a manufactured board works. Fabricate and validate one prototype first.</div>
      </div></div>
    """

    validation_body = f"""
      <div class="diagram">{svg_image(TESTFLOW,'Bring-up test sequence')}</div>
      {panel('Prototype bench validation sequence', '<ol><li>Inspect both faces, copper lands, silkscreen orientation, four mounting holes, and two stitch holes.</li><li>With power off, check for solder bridges and shorts between +12 V, +5 V, 3V3, and GND. Record readings.</li><li>Before installing the ESP32, apply a current-limited 12 V DC source and verify the Buck output at TP1 (+5 V) and TP3 (GND) against the module specification.</li><li>Install the exact ESP32 with USB toward the marked lower edge; verify 3V3 at J7 pin 15 and GND at pin 14.</li><li>Connect DHT22 to J3 and water sensor to J4; confirm firmware reads plausible values and ADC stays within 0–3.3 V.</li><li>Connect a 5 V relay module to J2, set LOW trigger, toggle GPIO18, and confirm relay state with a safe low-voltage continuity/load check.</li><li>Verify LED1 tracks GPIO18 command. Confirm D2/GPIO2 and D3/GPIO3 are not connected.</li><li>Log supply, current, measurements, firmware version, and pass/fail per check.</li></ol>')}
      <div class="notice amber"><b>Power-up caution:</b> do not connect USB and an external 5 V source simultaneously during initial checks. Do not put AC mains on the PCB or use an AC load for first relay tests.</div>
      <div class="notice red"><b>Production gate:</b> complete these checks on one fabricated and assembled sample; do not treat the CAD reports as a substitute for the bench record.</div>
    """

    factory_body = f"""
      <div class="diagram">{svg_image(TIMELINE,'Design to manufacturing and prototype validation milestones')}</div>
      {panel('Written confirmations required from the PCB manufacturer', '<ol><li>Accept a two-copper-layer board with every drilled hole NPTH, using the supplied combined ALL_NPTH drill file.</li><li>Confirm both mask layers expose the copper lands shown in the Gerbers.</li><li>Confirm minimum copper clearance and minimum routed track width are each at least 1.00 mm.</li><li>Confirm 0.60 mm stitch drill / 1.40 mm land and 1.00 mm drill / 1.50 mm header pads are manufacturable.</li><li>Specifically accept the 0.25 mm radial annulus around the NPTH header lands.</li><li>Confirm both faces are hand-solderable and all component leads can be soldered from the bottom face.</li><li>Confirm two solid wire stitches will be installed and soldered to the lands on both faces.</li></ol>')}
      <div class="notice red"><b>Do not release for production until each item is confirmed.</b> The pad-annulus limit and the hand-assembly method are process-specific requirements for this R9 release.</div>
      <div class="notice"><b>Procurement / assembly note:</b> install the exact RAM ESP-32S 30-pin board with USB toward the marked lower edge. Check module outline, 5 V Buck pin order, and connector footprints against the actual parts before soldering.</div>
    """

    handoff_body = f"""
      {panel('Prototype test record', table(['Test item','Expected evidence','Result / notes'], [['12 V input polarity','J1-1 positive; J1-2 GND','________________'],['Buck output','Fixed 5 V within module specification','________________'],['ESP32 3V3 rail','3.3 V at J7 pin 15','________________'],['DHT22','Stable temperature / humidity readings','________________'],['C43 water sensor','Analog level changes with exposure','________________'],['Relay','J2 toggles; low-voltage contact check passes','________________'],['LED1','Follows GPIO18 command only','________________'],['D2 / D3','No PCB connection','________________']], 'data compact'))}
      {panel('Engineering handoff record', '<div class="signlines"><p>PCB manufacturer / job reference: __________________________________</p><p>Fabrication lot / board serial: _______________________________________</p><p>Assembler: ______________________________ Date: __________________</p><p>Prototype electrical test: <b>PASS / FAIL</b>  Notes: _______________________</p><p>Engineer approval for quantity: ____________________________________</p></div>')}
      {panel('Design files and evidence references', '<ul class="refs"><li><b>KiCad source:</b> ClimaSmart_ESP32_RevA.kicad_sch and .kicad_pcb.</li><li><b>R9 design notes:</b> documentation_R9/README_R9_AR.md and FABRICATION_NOTES_R9.txt.</li><li><b>Interfaces / BOM:</b> documentation_R9/WIRING_R9.csv, BOM_R9.csv, pick_place_R9.csv.</li><li><b>CAD evidence:</b> verification_R9/R9_release_QA.txt, layout_audit_R9_final.txt, netlist_connections_R9.txt.</li><li><b>Fabrication set:</b> release_R9/print_ready_files and SHA256SUMS.txt.</li></ul>')}
      <div class="ref-links"><a href="https://metanoia-eg.com/capabilities/">Metanoia fabrication capability reference</a> · <a href="https://docs.kicad.org/10.0/ast/pcbnew/pcbnew.pdf">KiCad 10 PCB Editor documentation</a> · <a href="https://documentation.espressif.com/esp32_datasheet_en.html">Espressif ESP32 datasheet</a></div>
      <div class="notice red"><b>Verification boundary:</b> this document is an engineering handoff, not a certificate of physical or functional approval. The actual fabrication, soldering, and powered prototype test remain to be completed and recorded.</div>
    """

    final_3d_body = f"""
      <div class="final3d-frame">{img(THREE_D_RENDER,'KiCad 3D Viewer rendering of the ClimaSmart ESP32 R9 PCB','final3d-image')}<div class="caption">Final isometric top view rendered directly from the R9 KiCad board file.</div></div>
      {panel('Board identity', '<p><b>ClimaSmart ESP32 Control Board • Rev A / R9</b><br>Board outline: 104 × 92 mm • Two copper layers • All drilled holes NPTH.</p>')}
      <div class="final-credit"><span>PCB DESIGN &amp; ENGINEERING DOCUMENTATION</span><strong>Eng. Hassan Issa</strong><small>ClimaSmart ESP32 • Revision A / R9</small></div>
      <div class="notice amber"><b>3D model scope:</b> the rendering shows the PCB and the 3D models available in the KiCad project. The ESP32 DevKit, Buck converter, and off-board DHT22, water-level sensor, and relay module are represented by their board interfaces or intentionally left off-board; verify their real mechanical fit during prototype assembly.</div>
    """

    return [
        page(1, 'DESIGN & MANUFACTURING HANDOFF', 'Design process • PCB fabrication • assembly • wiring • prototype verification', cover_body, 'CLIMASMART / ENGINEERING'),
        page(2, '1. REQUIREMENTS & SYSTEM ARCHITECTURE', 'The board integrates the ESP32 controller, protected DC input, 5 V conversion, external sensor ports, and relay control.', architecture_body),
        page(3, '2. SCHEMATIC DESIGN • POWER & ESP32', 'Power conditioning, protection, connector mapping, and the controller socket rows.', schematic_power_body),
        page(4, '3. SCHEMATIC DESIGN • SENSORS & RELAY', 'Off-board sensor interfaces, GPIO control, relay driver, status LED, and unconnected pins.', schematic_io_body),
        page(5, '4. FOOTPRINTS & MECHANICAL PLACEMENT', 'Physical footprints and module orientations were selected to match the specified parts and off-board wiring.', footprint_body),
        page(6, '5. PCB LAYOUT & ROUTING', 'The two copper layers respect the 1 mm routing and spacing requirement and keep component routes on B.Cu.', layout_body),
        page(7, '6. FABRICATION STRATEGY: DOUBLE LAYER / ALL NPTH', 'This manufacturing process has no plated-through-hole barrels; the assembly method is designed around that constraint.', fab_body),
        page(8, '7. FABRICATION OUTPUTS & REVIEW', 'The released Gerbers, mask layers, edge outline, and unified drill file form the manufacturing handoff package.', outputs_body),
        page(9, '8. PCB ASSEMBLY SEQUENCE', 'Populate in a controlled order so SMT access, bottom-side soldering, and manual layer stitches remain possible.', assembly_body),
        page(10, '9. CONNECTOR WIRING & SYSTEM HOOKUP', 'Off-board modules use three-wire connections. Follow connector pin numbers and signal names, not wire colors.', wiring_body),
        page(11, '10. CAD VERIFICATION & EVIDENCE', 'Recorded KiCad and static release checks are separated from physical fit, manufacturing, and powered testing.', qa_body),
        page(12, '11. PROTOTYPE BRING-UP & FUNCTIONAL TEST', 'Use this sequence on one fabricated sample; record measurements before authorizing a production quantity.', validation_body),
        page(13, '12. FACTORY ACCEPTANCE CHECKLIST', 'Obtain written confirmation of the NPTH fabrication and assembly conditions before production.', factory_body),
        page(14, '13. PROTOTYPE RECORD & ENGINEER SIGN-OFF', 'Capture measured prototype evidence and release approval here after assembly and testing.', handoff_body),
        page(15, '14. FINAL 3D BOARD VIEW', 'KiCad 3D visualization of the final R9 board, followed by the design author credit.', final_3d_body),
    ]


CSS = """
@page { size: A4 portrait; margin: 7mm 10mm 8mm; }
* { box-sizing: border-box; }
body { margin:0; color:#1b2c3f; font-family:Arial, 'Segoe UI', sans-serif; font-size:8.5pt; line-height:1.3; }
.page { height:281mm; position:relative; overflow:hidden; page-break-after:always; padding-bottom:7mm; }
.page:last-child { page-break-after:auto; }
.pagehead { height:21mm; border-bottom:1.4mm solid #18a878; position:relative; margin-bottom:3mm; }
.brand { font-size:8pt; color:#07815c; font-weight:800; letter-spacing:1.1px; direction:ltr; text-align:left; }
.brand span { color:#687b8f; font-weight:600; margin-left:7px; letter-spacing:.3px; }
.tag { position:absolute; top:0; right:0; color:#8291a3; font-size:6.6pt; font-weight:700; letter-spacing:1px; }
h1 { color:#132b46; font-size:17pt; line-height:1.05; margin:1mm 0 .7mm; }
.pagehead p { margin:0; font-size:8.2pt; color:#53657a; }
footer { position:absolute; left:0; right:0; bottom:0; height:5mm; border-top:.3mm solid #cbd5df; display:flex; justify-content:space-between; align-items:end; color:#66778a; font-size:6.5pt; }
h2 { margin:0 0 1.6mm; color:#173b5d; font-size:10.5pt; }
p { margin:0 0 1.5mm; }
ul,ol { margin:1mm 0 0; padding-left:5mm; }
li { margin:0 0 1mm; }
.panel { border: .35mm solid #d5dfe8; border-radius:2mm; background:#fff; padding:2.6mm 3mm; margin-bottom:2.3mm; }
.covergrid { display:grid; grid-template-columns:1fr; gap:2.5mm; height:auto; }
.hero-board { border: .4mm solid #d6e1ea; border-radius:3mm; background:#f8fafc; padding:2.5mm; display:flex; flex-direction:column; justify-content:center; }
.boardimage { width:100%; height:112mm; object-fit:contain; }
.caption { color:#68788a; font-size:7pt; margin-top:1mm; text-align:center; }
.cover-side { display:grid; grid-template-columns:1fr 1fr; gap:2mm; }
.status { grid-column:1 / -1; padding:2.7mm; border-radius:2.5mm; background:#17304c; color:#fff; display:flex; flex-direction:column; gap:1mm; }
.status b { color:#74d7b0; font-size:8pt; letter-spacing:.5px; }.status span { font-size:9pt; }
.stats { grid-column:1 / -1; display:grid; grid-template-columns:1fr 1fr; gap:1.5mm; }
.stats div { padding:2.5mm 2mm; background:#f0f5f8; border-radius:2mm; text-align:center; border:.3mm solid #d8e2e9; }
.stats b { display:block; color:#143653; font-size:11pt; }.stats small { color:#63748a; font-size:7pt; }
.notice { padding:2.5mm 3mm; margin:1.5mm 0; border-radius:1.8mm; background:#edf6f2; border-left:1.2mm solid #20a77b; font-size:7.9pt; }
.notice.red { background:#fff1ef; border-color:#d8675d; color:#612d2a; }.notice.amber { background:#fff7e8; border-color:#e3a442; color:#59451f; }
.cover-small { color:#66778a; font-size:7pt; align-self:center; padding:2mm; }
.cover-note { background:#fff7e8; border: .4mm solid #e4b450; border-radius:2mm; padding:2.5mm 3mm; margin-top:2mm; font-size:8pt; }
.diagram { width:100%; margin:1.7mm 0 2.3mm; text-align:center; }
.diagram img { display:block; width:100%; max-height:72mm; object-fit:contain; }
.process img { max-height:68mm; }
.two-col { display:grid; grid-template-columns:1fr 1fr; gap:2.5mm; }
.three-col { display:grid; grid-template-columns:1fr; gap:1.5mm; }
.split { display:grid; grid-template-columns:1fr; gap:2mm; }
.schematic-full { width:100%; height:155mm; display:flex; justify-content:center; align-items:center; overflow:hidden; border:.35mm solid #d5dfe8; border-radius:2mm; background:#fafbfd; }
.schematicimage { width:auto; height:100%; max-width:100%; object-fit:contain; }
.side-notes { font-size:7.5pt; }
.side-notes .panel { padding:2mm; }
.data { width:100%; border-collapse:collapse; font-size:7.8pt; table-layout:fixed; margin:1.4mm 0 2.2mm; }
.data th { background:#173b5d; color:#fff; text-align:left; padding:1.6mm 1.8mm; font-size:7.4pt; }
.data td { border-bottom:.3mm solid #d8e1e8; padding:1.5mm 1.8mm; vertical-align:top; }
.data tr:nth-child(even) { background:#f4f7fa; }
.compact { font-size:7.2pt; }.compact th,.compact td { padding:1.2mm 1.5mm; }
.footprint-top { grid-template-columns:1fr; height:auto; }
.board-view { border:.4mm solid #d6e1ea; border-radius:2mm; background:#f8fafc; padding:2mm; display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:2mm; }
.board-view .boardimage { height:115mm; }
.photo-grid { display:grid; gap:1.6mm; margin:1.5mm 0; }
.photo-grid.three { grid-template-columns:repeat(3,1fr); }
.photo-grid.five { grid-template-columns:repeat(3,1fr); }
.photo-card { border:.3mm solid #dae2ea; border-radius:1.8mm; background:#fff; padding:1.3mm; text-align:center; overflow:hidden; }
.photo-card img { width:100%; height:22mm; object-fit:contain; display:block; margin:0 auto 1mm; }
.photo-card b { display:block; color:#173b5d; font-size:7.4pt; margin-bottom:.6mm; }
.photo-card span { display:block; color:#68788a; font-size:6.6pt; line-height:1.15; }
.layout-images { height:auto; grid-template-columns:1fr 1fr; }
.evidence-layers { grid-template-columns:1fr 1fr; gap:2mm; margin:1mm 0 2mm; }
.evidence-layers .board-panel { padding:1mm; }
.evidence-layers .layerimage { height:43mm; }
.evidence-layers p { font-size:6.5pt; }
.board-panel { background:#f7fafc; border:.3mm solid #d7e1ea; border-radius:2mm; padding:2mm; text-align:center; }
.layerimage { width:100%; height:80mm; object-fit:contain; display:block; }
.layer-label { font-size:9pt; font-weight:800; margin-bottom:1mm; }.layer-label.bottom { color:#2f8d62; }.layer-label.top { color:#ba7d1b; }
.board-panel p { font-size:7pt; color:#52667b; margin:1mm 0 0; }
.layout-body .diagram { margin-top:0; }
.fab-layout { grid-template-columns:1fr; }
.fab-layout .diagram img { max-height:67mm; }
.fab-layout .data { font-size:7.4pt; }
.outputs-grid { grid-template-columns:1fr; }
.outputs-grid .board-panel { height:65mm; margin-bottom:1.5mm; }
.outputs-grid .layerimage { height:53mm; }
.outputs-grid .panel { padding:2mm 2.5mm; margin-bottom:1.5mm; }
.outputs-grid ol { font-size:7.4pt; }
.assembly-steps { display:grid; grid-template-columns:1fr 1fr; gap:1.7mm; margin-bottom:2.3mm; }
.step { position:relative; min-height:27mm; padding:2mm 2mm 1.5mm 10mm; border:.3mm solid #d7e1ea; border-radius:1.7mm; background:#f7fafc; }
.step span { position:absolute; left:2mm; top:2mm; width:6mm; height:6mm; border-radius:50%; color:#fff; background:#18a878; text-align:center; line-height:6mm; font-weight:800; font-size:7pt; }
.step b { color:#173b5d; font-size:7.7pt; }.step p { margin:1mm 0 0; color:#4f6073; font-size:7pt; }
.assembly-steps + .photo-grid .photo-card img { height:18mm; }
.photo-grid.second { margin-top:1mm; }
.ports img { max-height:55mm; }
.wiring-split { grid-template-columns:1fr; }
.wiring-split .photo-grid.three .photo-card img { height:22mm; }
.buck-fig { border:.3mm solid #d7e1ea; border-radius:1.5mm; padding:.5mm; margin-bottom:1.4mm; }
.buck-fig img { display:block; width:100%; height:45mm; object-fit:contain; }
.wiring-split .notice { font-size:7.6pt; padding:2mm 2.5mm; }
.statusbar { display:grid; grid-template-columns:repeat(3,1fr); gap:1.5mm; margin-bottom:2mm; }
.statusbar div { padding:2mm; background:#eaf7f0; border-left:1mm solid #20a77b; border-radius:1.5mm; }.statusbar b,.statusbar span { display:block; }.statusbar b { font-size:7.2pt; color:#087b58; }.statusbar span { font-size:7pt; color:#41566b; margin-top:.7mm; }
.validation { grid-template-columns:1fr; }
.validation .panel { padding:2.3mm 2.8mm; margin-bottom:2mm; }
.validation ol { font-size:7.6pt; line-height:1.28; }.validation .data { font-size:7.1pt; }.supply-card { margin-top:1mm; }.supply-card img { height:20mm; }
.signoff { grid-template-columns:1fr; }
.signoff .diagram img { max-height:65mm; }.signoff .panel { padding:2.2mm 2.8mm; margin-bottom:1.8mm; }.signoff ul { font-size:7.6pt; }.signoff .refs { font-size:7.2pt; }.ref-links { font-size:7.2pt; margin:1.4mm 0; }.ref-links a { color:#0877ad; text-decoration:none; }.signlines { font-size:7.5pt; }.signlines p { margin:1.6mm 0; }
.final3d-frame { border:.4mm solid #d5dfe8; border-radius:2.5mm; background:#f3f6fa; padding:3mm; text-align:center; margin:1mm 0 3mm; }
.final3d-image { display:block; width:100%; max-height:118mm; object-fit:contain; }
.final-credit { background:#17304c; color:#fff; border-radius:2.5mm; text-align:center; padding:5mm 3mm; margin:3mm 0; }
.final-credit span { display:block; color:#85dfba; font-size:7.5pt; font-weight:800; letter-spacing:1px; }
.final-credit strong { display:block; font-size:20pt; margin:1.5mm 0; }
.final-credit small { color:#d3e0ea; font-size:8pt; }
"""


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not KICAD.exists():
        raise FileNotFoundError(KICAD)
    pcb_layers = ["B.Cu", "F.Cu", "F.Silkscreen", "B.Silkscreen", "Edge.Cuts", "F.Fab", "B.Fab"]
    for folder in [PCB_SVG, SCH_SVG]:
        folder.mkdir(parents=True, exist_ok=True)
    cmd_pcb = [str(KICAD), "pcb", "export", "svg", "-o", str(PCB_SVG), "-l", ",".join(pcb_layers), "--page-size-mode", "2", "--fit-page-to-board", "--exclude-drawing-sheet", "--mode-multi", str(PCB)]
    subprocess.run(cmd_pcb, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    cmd_sch = [str(KICAD), "sch", "export", "svg", "-o", str(SCH_SVG), "--exclude-drawing-sheet", str(SCH)]
    subprocess.run(cmd_sch, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    body = "".join(make_pages())
    document = f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>ClimaSmart ESP32 R9 Engineering Handoff</title><style>{CSS}</style></head><body>{body}</body></html>"
    HTML_PATH.write_text(document, encoding="utf-8")
    if not CHROME.exists():
        raise FileNotFoundError(CHROME)
    profile = WORK / "chrome_engineering_handoff_profile"
    command = [str(CHROME), "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--allow-file-access-from-files", f"--user-data-dir={profile}", f"--print-to-pdf={OUT_PDF}", "--no-pdf-header-footer", HTML_PATH.as_uri()]
    subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    deadline = time.time() + 15
    while time.time() < deadline and (not OUT_PDF.exists() or OUT_PDF.stat().st_size < 100_000):
        time.sleep(.25)
    if not OUT_PDF.exists() or OUT_PDF.stat().st_size < 100_000:
        raise RuntimeError("PDF output missing or unexpectedly small")
    print(f"PDF: {OUT_PDF}\nBytes: {OUT_PDF.stat().st_size}\nHTML: {HTML_PATH}")


if __name__ == "__main__":
    main()
