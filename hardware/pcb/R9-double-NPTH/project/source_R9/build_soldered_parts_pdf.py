from __future__ import annotations

import base64
import html
import os
from pathlib import Path
import subprocess
import time


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "outputs" / "R9_Final_Review" / "assets"
OUT_DIR = ROOT / "outputs" / "R9_Final_Review_2026-11-19"
TMP_DIR = ROOT.parent / "tmp" / "pdfs"
OUT_PDF = OUT_DIR / "ClimaSmart_R9_Soldered_Components_2026-11-20.pdf"
HTML_PATH = TMP_DIR / "ClimaSmart_R9_Soldered_Components_2026-11-20.html"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


RAM = {
    "j1": "https://www.ram-e-shop.com/shop/rc2-2pin-connected-rc2-2-pin-pluggable-terminal-block-pitch-5-08mm-5855",
    "female": "https://www.ram-e-shop.com/shop/ph2-1x40-female-ph2-pin-header-female-1x40-straight-2-54mm-5833",
    "male": "https://www.ram-e-shop.com/shop/ph1-1x40-male-ph1-pin-header-male-1x40-straight-2-54mm-5808",
    "diode_search": "https://www.ram-e-shop.com/shop?search=1N5822",
    "diode_alt": "https://electronicsegypt.com/p/1n5822-schottky-diode-3a-40v",
    "c1": "https://www.ram-e-shop.com/shop/c-220u25v-capacitor-220uf-25v-6067",
    "c2": "https://www.ram-e-shop.com/shop/c-pf-104-ceramic-capacitor-pf104-100nf-25v-6240",
    "c3": "https://www.ram-e-shop.com/shop?search=220uF",
    "c4": "https://www.ram-e-shop.com/shop/category/smd-resistors-capacitors-183",
    "resistor": "https://www.ram-e-shop.com/shop/smd-resistor-0-25w-size-1206-price-per-1-resistor-8886",
    "q1": "https://www.ram-e-shop.com/shop/2n3904-transistor-2n3904-6212",
    "led": "https://www.ram-e-shop.com/shop/3mm-led-gg-led-3mm-green-color-6194",
}


def file_data_uri(path: Path) -> str:
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


J1_DRAWING = """<svg xmlns='http://www.w3.org/2000/svg' width='420' height='250' viewBox='0 0 420 250'>
<rect width='420' height='250' rx='20' fill='#f3f6f8'/>
<path d='M65 66 Q65 43 89 43 H331 Q355 43 355 66 V181 H65Z' fill='#168c52' stroke='#0c6139' stroke-width='8'/>
<rect x='112' y='57' width='64' height='27' rx='12' fill='#d9e3e6' stroke='#63747a' stroke-width='5'/>
<rect x='244' y='57' width='64' height='27' rx='12' fill='#d9e3e6' stroke='#63747a' stroke-width='5'/>
<path d='M144 65v18 M276 65v18' stroke='#77858a' stroke-width='8'/>
<rect x='93' y='121' width='84' height='43' rx='5' fill='#d8e0d9'/><rect x='243' y='121' width='84' height='43' rx='5' fill='#d8e0d9'/>
<path d='M135 181v44 M285 181v44' stroke='#c1a44e' stroke-width='12'/>
<text x='210' y='237' text-anchor='middle' font-family='Arial' font-size='20' fill='#52606a'>2 position • 5.08 mm (reference drawing)</text>
</svg>"""


PAGES = [
    {
        "title": "القطع الملحومة على البوردة — موصلات ومكثفات",
        "subtitle": "موصلات التغذية والمخارج، الدايود، والمكثفات | لوحة ClimaSmart ESP32 R9",
        "rows": [
            ("J1", "بلوك طرفي 2 نقطة", "الكمية: 1 قطعة. المطلوب حسب التصميم: CUI TB007-508-02، أفقي، 5.08 مم.", "رسم مرجعي 2 نقطة؛ ليس صورة منتج", "j1", "رابط RAM لقطعة RC2 مشابهة 5.08 مم — طابق شكل الأرجل والبصمة قبل الشراء"),
            ("J5 / J6 / J7", "سوكت أنثى مستقيم 1×40", "الكمية: شريط واحد. قص 15+15 رجل للـESP32 و3 أرجل لـJ5؛ pitch 2.54 مم.", "صورة سوكت أنثى", "female.jpg", "شراء من RAM — اختَر شريط 1×40 مستقيم 2.54 مم"),
            ("J2 / J3 / J4", "هيدر ذكر مستقيم 1×40", "الكمية: شريط واحد. قص 3 موصلات × 3 أرجل؛ إجمالي 9 أرجل، pitch 2.54 مم.", "صورة هيدر ذكر", "male.jpg", "شراء من RAM — اختَر شريط 1×40 مستقيم 2.54 مم"),
            ("D0", "دايود شوتكي 1N5822", "الكمية: 1. تصنيف 3A / 40V، جسم DO-201AD. شريط الكاثود ناحية دخل الـBuck.", "صورة دايود", "diode.jpg", "بحث RAM عن 1N5822؛ لم يظهر منتج مطابق. رابط بديل مطابق من Electronics Egypt"),
            ("C1", "مكثف إلكتروليتي 220µF", "الكمية: 1. جهد 25V أو أعلى، radial، تباعد الأرجل 2.5 مم. راعِ القطبية.", "صورة مكثف إلكتروليتي", "cap.jpg", "شراء من RAM — تأكد من تباعد الأرجل والقطر والقطبية"),
            ("C2", "مكثف سيراميك 100nF", "الكمية: 1. نوع قرصي PF104، 25V أو أعلى، تباعد الأرجل 2.5 مم.", "صورة مكثف قرصي", "disc.jpg", "شراء من RAM — PF104 / 100nF"),
            ("C3", "مكثف إلكتروليتي 220µF", "الكمية: 1. جهد 10V أو أعلى، radial، تباعد الأرجل 2.5 مم. راعِ القطبية.", "صورة توضيحية للمكثف", "cap.jpg", "بحث RAM عن 220µF — راجع الجهد والتباعد قبل الشراء"),
            ("C4", "مكثف SMD 100nF", "الكمية: 1. مقاس 1206 / 3216 metric؛ بلا قطبية؛ يركب على الوجه السفلي.", "رسم توضيحي لمقاس 1206", "cap_1206_illustration.png", "شراء من RAM — صفحة القطع SMD؛ اختر 100nF مقاس 1206"),
        ],
    },
    {
        "title": "القطع الملحومة على البوردة — مقاومات وتوصيلات",
        "subtitle": "المقاومات، ترانزستور قيادة الريلاي، لمبة الحالة، ووصلتا الربط اليدويتان",
        "rows": [
            ("R3", "مقاومة SMD 4.7kΩ", "الكمية: 1. مقاس 1206؛ يفضّل 1%، قدرة 0.25W مناسبة.", "صورة توضيحية لمقاومة 1206", "resistor.jpg", "شراء من RAM — صفحة عامة؛ اختَر 4.7kΩ مقاس 1206"),
            ("R4", "مقاومة SMD 1kΩ", "الكمية: 1. مقاس 1206؛ يفضّل 1%.", "صورة توضيحية لمقاومة 1206", "resistor.jpg", "شراء من RAM — اختَر 1kΩ مقاس 1206"),
            ("R5 / R7", "مقاومة SMD 100kΩ", "الكمية: 2. نفس القيمة للقطعتين، مقاس 1206؛ يفضّل 1%.", "صورة توضيحية لمقاومة 1206", "resistor.jpg", "شراء من RAM — اختَر 100kΩ مقاس 1206، عدد 2"),
            ("R6", "مقاومة SMD 2.2kΩ", "الكمية: 1. مقاس 1206؛ يفضّل 1%.", "صورة توضيحية لمقاومة 1206", "resistor.jpg", "شراء من RAM — اختَر 2.2kΩ مقاس 1206"),
            ("R8", "مقاومة SMD 1kΩ", "الكمية: 1. مقاس 1206؛ يفضّل 1%.", "صورة توضيحية لمقاومة 1206.", "resistor.jpg", "شراء من RAM — اختَر 1kΩ مقاس 1206"),
            ("Q1", "ترانزستور NPN 2N3904", "الكمية: 1. حزمة TO-92؛ راجع ترتيب E-B-C للقطعة الفعلية قبل اللحام.", "صورة ترانزستور TO-92", "transistor.jpg", "شراء من RAM — 2N3904؛ لا تستبدله بموديل مختلف دون مراجعة ترتيب الأرجل"),
            ("LED1", "LED أخضر 3mm", "الكمية: 1. Through-hole. الأنود ناحية R8، والكاثود ناحية GND.", "صورة LED أخضر 3mm", "led.jpg", "شراء من RAM — LED أخضر 3mm"),
            ("WB1 / WB2", "سلكا ربط نحاس مقصدر", "الكمية: 2. سلك صلب 0.25–0.35 مم، طول تقريبي 10–12 مم لكل واحد؛ لحام من الناحيتين.", "رسم توضيحي لسلك الربط", "stitch_wire_illustration.png", "شراء من محل إلكترونيات محلي؛ لا يوجد رابط RAM مؤكد"),
        ],
    },
]


def links_for(ref: str) -> list[tuple[str, str]]:
    if ref == "J1":
        return [("مرشح RAM: RC2، 2-pin / 5.08mm", RAM["j1"])]
    if ref == "J5 / J6 / J7":
        return [("شراء من RAM", RAM["female"])]
    if ref == "J2 / J3 / J4":
        return [("شراء من RAM", RAM["male"])]
    if ref == "D0":
        return [("بحث RAM عن 1N5822", RAM["diode_search"]), ("بديل مطابق: Electronics Egypt", RAM["diode_alt"])]
    if ref == "C1":
        return [("شراء من RAM: 220µF / 25V", RAM["c1"])]
    if ref == "C2":
        return [("شراء من RAM: PF104 / 100nF", RAM["c2"])]
    if ref == "C3":
        return [("بحث RAM عن 220µF", RAM["c3"])]
    if ref == "C4":
        return [("شراء من RAM: قسم SMD", RAM["c4"])]
    if ref.startswith("R"):
        return [("شراء من RAM — اختَر القيمة الموضحة", RAM["resistor"])]
    if ref == "Q1":
        return [("شراء من RAM: 2N3904", RAM["q1"])]
    if ref == "LED1":
        return [("شراء من RAM: LED أخضر 3mm", RAM["led"])]
    return []


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def j1_data_uri() -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(J1_DRAWING.encode()).decode("ascii")


def row_html(row: tuple[str, str, str, str, str, str]) -> str:
    ref, part, spec, caption, image_name, link_label = row
    img = j1_data_uri() if image_name == "j1" else file_data_uri(ASSETS / image_name)
    links = links_for(ref)
    link_html = "<br>".join(
        f'<a href="{esc(url)}">{esc(label)}</a>' for label, url in links
    ) or "<span class='muted'>لا يوجد رابط شراء مؤكد</span>"
    caution = ""
    if ref == "J1":
        caution = "<div class='caution'>الرابط لقطعة مشابهة في التباعد فقط. لا تشتريها قبل مطابقة شكل الأرجل والجسم مع footprint J1 في ملفات التصنيع؛ المطلوب الأصلي TB007-508-02.</div>"
    elif ref == "D0":
        caution = "<div class='caution'>لم يظهر 1N5822 مطابق في RAM. لا تستبدله بـ1N5817؛ تصنيفها أقل من المطلوب.</div>"
    elif ref in {"C1", "C3"}:
        caution = "<div class='muted'>تأكد من تباعد الأرجل والقطبية قبل الدفع.</div>"
    elif ref.startswith("R"):
        caution = "<div class='muted'>الصفحة عامة للمقاومات؛ لا تختَر قيمة مختلفة.</div>"
    return f"""
    <tr>
      <td class="photo"><img src="{img}" alt="{esc(part)}"><div class="caption">{esc(caption)}</div></td>
      <td class="ref"><b>{esc(ref)}</b><div>{esc(part)}</div></td>
      <td class="spec">{esc(spec)}{caution}</td>
      <td class="buy">{link_html}</td>
    </tr>"""


def page_html(page: dict) -> str:
    rows = "\n".join(row_html(r) for r in page["rows"])
    return f"""
    <section class="page">
      <header>
        <div class="brand">CLIMASMART <span>ESP32 · R9</span></div>
        <h1>{esc(page['title'])}</h1>
        <div class="subtitle">{esc(page['subtitle'])}</div>
      </header>
      <div class="topnote"><b>هذا الملف للقطع التي تُلحَم فعليًا على الـPCB فقط.</b> الروابط والأسعار والمخزون قد تتغير؛ طابق رقم القطعة، المقاس، وعدد الأرجل قبل الشراء.</div>
      <table>
        <colgroup><col style="width:19%"><col style="width:20%"><col style="width:38%"><col style="width:23%"></colgroup>
        <thead><tr><th>الصورة</th><th>المرجع والقطعة</th><th>المواصفة والكمية</th><th>رابط الشراء</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
      {"<div class='bottomnote'><b>مهم لتجميع R9:</b> الثقوب الستة غير مطلية. ركّب WB1 وWB2 في موضعيهما المحددين والحم كل سلك من وجهي البوردة. سوكت ESP32 وBuck هما الملحومان؛ لوح ESP32 وموديول Buck نفسه لا يُلحمان مباشرة.</div>" if "مقاومات وتوصيلات" in page["title"] else "<div class='bottomnote'><b>ملاحظة الصور:</b> الصور للتعرّف على شكل القطعة؛ صور المقاومات والمكثف SMD توضيحية. مواصفة J1 الأصلية 2 نقطة CUI؛ صورة الرسم المرجعي لا تمثل منتجًا تجاريًا بعينه.</div>"}
      <footer><span>قائمة شراء وتجميع • ClimaSmart ESP32 R9 • مراجعة 20-11-2026</span><span>لا توصل 220VAC بهذه اللوحة</span></footer>
    </section>"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    font_path = ASSETS / "NotoNaskhArabic-Variable.ttf"
    font_data = base64.b64encode(font_path.read_bytes()).decode("ascii")
    content = "\n".join(page_html(p) for p in PAGES)
    doc = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>ClimaSmart R9 — القطع الملحومة</title>
    <style>
    @font-face {{ font-family: NotoArabic; src: url(data:font/ttf;base64,{font_data}) format('truetype'); font-weight:100 900; }}
    @page {{ size: A4 landscape; margin: 7mm 8mm 8mm; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; color:#1b2532; background:#fff; font-family:NotoArabic, Arial, sans-serif; direction:rtl; font-size:9pt; }}
    .page {{ width:100%; height:194mm; position:relative; page-break-after:always; overflow:hidden; }}
    .page:last-child {{ page-break-after:auto; }}
    header {{ height:20mm; border-bottom:1.5mm solid #18a878; padding:0 1mm 2mm; position:relative; }}
    .brand {{ color:#087c58; font-weight:900; font-size:9pt; letter-spacing:.6px; direction:ltr; text-align:left; }}
    .brand span {{ color:#667487; font-weight:600; margin-left:5px; }}
    h1 {{ font-size:17pt; line-height:1.1; margin:1mm 0 .5mm; color:#10233d; }}
    .subtitle {{ color:#506176; font-size:8.5pt; }}
    .topnote {{ height:10mm; margin:2mm 0 1.4mm; padding:1.3mm 2.2mm; background:#eef7f3; border-right:1.2mm solid #18a878; border-radius:2mm; color:#26384a; font-size:8pt; }}
    table {{ width:100%; border-collapse:collapse; table-layout:fixed; direction:rtl; }}
    thead th {{ height:6mm; background:#172c42; color:#fff; font-size:8pt; padding:1mm 2mm; text-align:right; }}
    tbody tr {{ height:16.4mm; border-bottom:.25mm solid #d6dee6; }}
    tbody tr:nth-child(even) {{ background:#f7f9fb; }}
    td {{ padding:1mm 1.5mm; vertical-align:middle; font-size:7.7pt; line-height:1.27; }}
    td.photo {{ text-align:center; padding:.7mm; }}
    td.photo img {{ max-width:32mm; max-height:12.4mm; object-fit:contain; display:block; margin:0 auto .3mm; }}
    .caption {{ color:#69788a; font-size:6.1pt; line-height:1.05; }}
    .ref b {{ display:block; direction:ltr; text-align:right; font-size:8.3pt; color:#087c58; margin-bottom:.5mm; }}
    .ref {{ font-weight:600; }}
    .spec {{ color:#26384a; }}
    .buy a {{ color:#006bb6; text-decoration:underline; font-weight:700; font-size:7.2pt; }}
    .buy a + br + a {{ margin-top:.4mm; }}
    .muted {{ color:#6b7787; font-size:6.8pt; }}
    .caution {{ color:#8a3e10; background:#fff3e7; padding:.5mm 1mm; border-radius:1mm; font-size:6.7pt; margin-top:.4mm; }}
    .bottomnote {{ margin-top:1.4mm; padding:1.3mm 2mm; border: .3mm solid #e3b95d; background:#fff9e9; border-radius:1.5mm; font-size:7.3pt; line-height:1.24; }}
    footer {{ position:absolute; bottom:0; left:0; right:0; display:flex; justify-content:space-between; border-top:.3mm solid #d6dee6; padding-top:1mm; color:#647386; font-size:6.8pt; }}
    </style></head><body>{content}</body></html>"""
    HTML_PATH.write_text(doc, encoding="utf-8")
    if not CHROME.exists():
        raise FileNotFoundError(f"Chrome not found: {CHROME}")
    profile = TMP_DIR / "chrome_soldered_parts_profile"
    cmd = [
        str(CHROME), "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
        "--allow-file-access-from-files", f"--user-data-dir={profile}",
        f"--print-to-pdf={OUT_PDF}", "--no-pdf-header-footer", HTML_PATH.as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
    deadline = time.time() + 10
    while time.time() < deadline and (not OUT_PDF.exists() or OUT_PDF.stat().st_size < 10000):
        time.sleep(.25)
    if not OUT_PDF.exists() or OUT_PDF.stat().st_size < 10000:
        raise RuntimeError("PDF output missing or unexpectedly small")
    print(f"PDF: {OUT_PDF}\nBytes: {OUT_PDF.stat().st_size}\nHTML: {HTML_PATH}")


if __name__ == "__main__":
    main()
