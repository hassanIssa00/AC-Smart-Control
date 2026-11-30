from __future__ import annotations

import csv
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from PIL import Image as PILImage

PROJECT = Path(__file__).resolve().parents[1]
DOCS = PROJECT / "documentation_R9"
ASSETS = PROJECT / "outputs" / "R9_Final_Review" / "assets"
OUTDIR = PROJECT / "outputs" / "R9_Final_Review_2026-11-19"
OUT = OUTDIR / "ClimaSmart_R9_BOM_And_Connections_2026-11-19.xlsx"

PHOTO_SEQUENCE = [
    "cui_terminal_series.jpg", "esp32.jpg", "female.jpg", "male.jpg", "buckIllustrative.jpg",
    "diode.jpg", "cap.jpg", "disc.jpg", "cap.jpg", "cap_1206_illustration.png",
    "resistor.jpg", "resistor.jpg", "resistor.jpg", "resistor.jpg", "resistor.jpg",
    "transistor.jpg", "led.jpg", "dht22.jpg", "water.jpg", "relay.jpg", "supply.jpg",
    "stitch_wire_illustration.png", "male.jpg", "disc.jpg",
]

SOURCES = [
    ("Metanoia - قدرات التصنيع", "https://metanoia-eg.com/capabilities/", "الدبل لاير بدون PTH، حدود المقاس والفتحات والمسارات والخلوص المنشورة.", "المصنع لم يؤكد كتابةً قبول عملية اللحام اليدوي أو الحلقة الشعاعية 0.25 مم."),
    ("KiCad 10 - PCB Editor/Fabrication Outputs", "https://docs.kicad.org/10.0/ast/pcbnew/pcbnew.pdf", "تصدير Gerber وExcellon وفصل أنواع الحفر ومراجعة طبقات الإنتاج.", "استخدم ZIP R9 فقط؛ لا ترفع ملف الحفر الخام من مشروع KiCad."),
    ("Espressif - ESP32 Datasheet", "https://documentation.espressif.com/esp32_datasheet_en.html", "GPIO34 مدخل فقط وADC1_CH6؛ GPIO18 وGPIO5 GPIOs.", "نوع لوحة DevKit وترتيب الأرجل يجب مطابقتهما ماديًا."),
    ("Espressif - ESP32-DevKitC Pinout", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html", "تنبيه اختلاف ترتيب الأرجل بين لوحات DevKit/clone.", "R9 محددة للوحة RAM ESP-32S 30-pin المعروضة في ورقة الشراء."),
    ("RAM - ESP32S 30pin", "https://www.ram-e-shop.com/shop/kit-esp32-esp32s-30pin-esp-32s-30pin-development-board-wifi-bluetooth-with-new-cp2102-chip-7433", "الموديل المقترح، 30 pin وESP-WROOM-32/CP2102.", "السعر والمخزون قابلان للتغيير؛ افحص اتجاه USB وكتابة البنات."),
    ("Same Sky/CUI TB007-508", "https://www.sameskydevices.com/product/resource/tb007-508.pdf", "بلوك طرفي 2-position أفقي، pitch 5.08mm.", "الصورة في BOM من نفس السلسلة لكنها 3-position؛ المطلوب قطعتان."),
    ("FARES FB-0077 5V Buck", "https://v2.fares-pcb.com/shop/power-management/5v-3a-dc-dc-buck-converter-module-lm2596/", "خرج ثابت 5V، دخل 7–40V، حتى 3A وترتيب IN/GND/OUT مثل 7805.", "صفحة المنتج تذكر 23×15mm؛ طابق حجم الجسم والأرجل مع البصمة قبل اللحام."),
    ("RAM - DHT22", "https://www.ram-e-shop.com/shop/sen-dht22-sen-dht-22-am2302-precision-temperature-humidity-sensor-asair-r-original-brand-7092?category=165", "حساس AM2302 المقترح.", "توافر المخزون يتغير؛ pin3 NC للحساس العاري يترك بلا توصيل."),
    ("RAM - C43 Water Sensor", "https://www.ram-e-shop.com/shop/kit-c43-water-sensor-c43-water-level-sensor-liquid-water-droplet-depth-detection-7157", "جهد تشغيل 3–5V وخرج تماثلي.", "تغذية 3.3V لحماية ESP32 ADC."),
    ("RAM - KIT.M2 Relay", "https://www.ram-e-shop.com/shop/kit-m2-1relay-1-output-relay-module-works-on-5v-signal-sku-kit-m2-7077", "موديول 5V مع اختيار HIGH/LOW؛ اضبطه على LOW.", "لا توصل AC إلى لوحة R9."),
    ("ST - 1N5822 Datasheet", "https://www.st.com/resource/en/datasheet/1n5822.pdf", "دايود شوتكي 3A/40V وحزمة DO-201AD.", "اتبع شريط الكاثود إلى VIN_PROT."),
    ("KiCad forum - مراجعة قبل الإرسال", "https://forum.kicad.info/t/any-thoughts-on-how-to-ensure-i-didnt-make-some-rookie-mistake-before-sending-it-to-a-board-house/16253", "نصائح مشاركين: مراجعة ملفات Gerber والحفر وثقوب القطع ومحاذاة الماسك.", "تجارب فردية؛ ليست مواصفة رسمية."),
    ("r/KiCad - فحوص قبل التصنيع", "https://www.reddit.com/r/KiCad/comments/1rqsb4j/what_checks_do_you_normally_do_before_sending_a/", "تجارب مستخدمين عن إغفال طبقات أو خطأ اتجاه Gerber/Drill ومراجعة الماسك.", "تجارب فردية؛ راجع شروط مصنعك مباشرة."),
]

def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))

def add_title(ws, title, subtitle, end_col):
    ws.sheet_view.rightToLeft = True
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=end_col)
    ws.cell(1, 1, title)
    ws.cell(1, 1).fill = PatternFill("solid", fgColor="14283F")
    ws.cell(1, 1).font = Font(name="Aptos Display", size=17, bold=True, color="FFFFFF")
    ws.cell(1, 1).alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[1].height = 34
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=end_col)
    ws.cell(2, 1, subtitle)
    ws.cell(2, 1).fill = PatternFill("solid", fgColor="EAF1F7")
    ws.cell(2, 1).font = Font(name="Aptos", size=10, italic=True, color="152536")
    ws.cell(2, 1).alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 32

def style_header(ws, row, start_col, end_col):
    fill = PatternFill("solid", fgColor="1E4264")
    side = Side(style="thin", color="A8B8C8")
    for col in range(start_col, end_col + 1):
        c = ws.cell(row, col)
        c.fill = fill
        c.font = Font(name="Aptos", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(left=side, right=side, top=side, bottom=side)

def style_body(ws, min_row, max_row, min_col, max_col, heights=None):
    side = Side(style="thin", color="D5DEE7")
    for row in range(min_row, max_row + 1):
        ws.row_dimensions[row].height = heights or 72
        for col in range(min_col, max_col + 1):
            c = ws.cell(row, col)
            c.font = Font(name="Aptos", size=10, color="152536")
            c.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
            c.border = Border(left=side, right=side, top=side, bottom=side)
            if row % 2 == 0:
                c.fill = PatternFill("solid", fgColor="F5F8FB")

def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    bom_rows = read_csv(DOCS / "BOM_R9.csv")
    wiring_rows = read_csv(DOCS / "WIRING_R9.csv")
    wb = Workbook()
    bom = wb.active
    bom.title = "المكونات والشراء"
    wire = wb.create_sheet("التوصيلات والتجميع")
    refs = wb.create_sheet("المراجع والفحص")

    add_title(bom, "ClimaSmart ESP32 Rev A | قائمة القطع والشراء في مصر", "إصدار R9 • 19 نوفمبر 2026 • الأسعار والمخزون لقطة وقت الفحص فقط. كل الثقوب NPTH.", 8)
    bom.merge_cells("A3:H3")
    bom["A3"] = "مهم قبل التصنيع: اشترط موافقة المصنع على تجميع مكونات THT من أسفل وجسرَي السلك يدويًا على الوجهين، واقبل الحلقة الشعاعية 0.25 مم كتابةً."
    bom["A3"].fill = PatternFill("solid", fgColor="FFF0D5")
    bom["A3"].font = Font(name="Aptos", size=10, bold=True, color="7A4A00")
    bom["A3"].alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
    bom.row_dimensions[3].height = 32
    headers = ["الصورة", "المرجع/الكمية", "القطعة", "المقاس/المواصفة المطابقة للبصمة", "دورها", "رابط الشراء أو الداتا شيت", "سعر/حالة صفحة المتجر", "ملاحظة مطابقة مهمة"]
    for col, value in enumerate(headers, 1):
        bom.cell(5, col, value)
    style_header(bom, 5, 1, 8)
    bom.row_dimensions[5].height = 42
    img_paths = []
    for idx, row in enumerate(bom_rows[1:], 6):
        ref, qty, component, spec, role, link, note = row
        values = ["", f"{ref} • {qty}", component, spec, role, link, "", note]
        for col, value in enumerate(values, 1):
            bom.cell(idx, col, value)
        if link.startswith("http"):
            bom.cell(idx, 6).hyperlink = link
            bom.cell(idx, 6).font = Font(name="Aptos", size=9, color="0563C1", underline="single")
        photo_path = ASSETS / PHOTO_SEQUENCE[idx - 6]
        img = PILImage.open(photo_path)
        img.thumbnail((68, 64), PILImage.Resampling.LANCZOS)
        # Keep actual workbook photos embedded at the source dimensions; Excel scales them in-cell.
        xl_img = XLImage(str(photo_path))
        xl_img.width = min(68, xl_img.width)
        xl_img.height = min(64, xl_img.height)
        xl_img.anchor = f"A{idx}"
        bom.add_image(xl_img)
        img_paths.append(photo_path)
    first, last = 6, 5 + len(bom_rows) - 1
    style_body(bom, first, last, 1, 8, heights=70)
    for row in range(first, last + 1):
        bom.cell(row, 2).fill = PatternFill("solid", fgColor="EAF1F7")
        bom.cell(row, 2).font = Font(name="Aptos", size=10, bold=True, color="14283F")
        bom.cell(row, 1).alignment = Alignment(horizontal="center", vertical="center")
        # Insert current price/availability snapshot from the reviewed Egyptian listings.
        ref = str(bom.cell(row, 2).value).split(" • ")[0]
        price = {
            "J1": "لا يوجد سعر محلي مؤكد للقطعة المطابقة؛ اطلب CUI TB007-508-02 أو بديلًا مطابقًا بعد فحص الأبعاد.",
            "U1": "280ج ظاهر بصفحة RAM؛ راجع المخزون عند الشراء.",
            "J6,J7": "5ج ظاهر بصفحة RAM للقطعة 1×40.",
            "J2,J3,J4": "2ج ظاهر بصفحة RAM للقطعة 1×40.",
            "J5": "50ج ظاهر بصفحة FARES والمخزون مذكور؛ يتغير.",
            "D0": "3–5ج بسوق مصر حسب صفحة مقارنة؛ تحقق من السعر والقطعة الأصلية.",
            "C1": "1.25ج؛ صفحة 220µF/25V أظهرت نفاد مخزون.",
            "C2": "0.75ج ظاهر بصفحة RAM.",
            "C3": "220µF/35V ظهر بنحو 1.50ج؛ تحقق من pitch والجسم.",
            "C4": "السعر والتوافر غير محددين لقطعة 100nF 1206.",
            "R3": "0.25ج لكل مقاومة 1206؛ اختر 4.7kΩ.",
            "R4": "0.25ج لكل مقاومة 1206؛ اختر 1kΩ.",
            "R5,R7": "0.25ج لكل مقاومة؛ المطلوب قطعتان 100kΩ.",
            "R6": "0.25ج لكل مقاومة 1206؛ اختر 2.2kΩ.",
            "R8": "0.25ج لكل مقاومة 1206؛ اختر 1kΩ.",
            "Q1": "0.75ج ظاهر؛ حالة المخزون متغيرة بين صفحات RAM.",
            "LED1": "السعر الحالي غير مؤكد؛ اختر أخضر 3mm.",
            "J3": "275ج ظهر لقطعة DHT22 أصلية؛ توافر المخزون غير محسوم.",
            "J4": "25ج ظاهر بصفحة RAM.",
            "J2": "40ج ظاهر بصفحة RAM؛ بعض نتائج الموقع أشارت لنفاد المخزون.",
            "VIA stitch": "سلك نحاس صلب من محل إلكترونيات؛ السعر حسب القطر والطول.",
            "J2/J3/J4": "السعر حسب طول ونوع السلك.",
            "TP1,TP3": "لا يلزم شراء؛ pads مطبوعة على اللوحة.",
        }
        if ref == "J1" and "محوّل" in str(bom.cell(row, 3).value):
            bom.cell(row, 7, "راجع سعر محول 12V/2A وحالة التوافر مع المتجر.")
        else:
            bom.cell(row, 7, price.get(ref, "السعر والمخزون يتغيران؛ راجع المتجر قبل الشراء."))
    bom.column_dimensions["A"].width = 13
    bom.column_dimensions["B"].width = 16
    bom.column_dimensions["C"].width = 31
    bom.column_dimensions["D"].width = 48
    bom.column_dimensions["E"].width = 48
    bom.column_dimensions["F"].width = 62
    bom.column_dimensions["G"].width = 35
    bom.column_dimensions["H"].width = 67
    bom.freeze_panes = "C6"
    bom.auto_filter.ref = f"A5:H{last}"
    bom.sheet_properties.pageSetUpPr.fitToPage = True
    bom.page_setup.orientation = "landscape"
    bom.page_setup.fitToWidth = 1
    bom.page_setup.fitToHeight = 0

    add_title(wire, "خريطة التوصيلات والتجميع", "اتبع أسماء الأرجل على اللوحة والموديولات. R9 دبل نحاس لكن من غير ترسيب داخل أي ثقب.", 5)
    for col, value in enumerate(wiring_rows[0], 1):
        wire.cell(5, col, value)
    style_header(wire, 5, 1, 5)
    wire.row_dimensions[5].height = 38
    for r_idx, row in enumerate(wiring_rows[1:], 6):
        for c_idx, value in enumerate(row, 1):
            wire.cell(r_idx, c_idx, value)
    wire_last = 5 + len(wiring_rows) - 1
    style_body(wire, 6, wire_last, 1, 5, heights=68)
    wire.column_dimensions["A"].width = 22
    wire.column_dimensions["B"].width = 34
    wire.column_dimensions["C"].width = 68
    wire.column_dimensions["D"].width = 67
    wire.column_dimensions["E"].width = 58
    wire.freeze_panes = "A6"
    wire.auto_filter.ref = f"A5:E{wire_last}"
    for row in range(6, wire_last + 1):
        if "NPTH" in str(wire.cell(row, 1).value) or "جسر الطبقتين" in str(wire.cell(row, 1).value):
            for cell in wire[row]:
                cell.fill = PatternFill("solid", fgColor="FFF0D5")
        if "إشارات ESP32" in str(wire.cell(row, 1).value):
            for cell in wire[row]:
                cell.fill = PatternFill("solid", fgColor="DFF3E4")

    add_title(refs, "المراجع، حدود التحقق، وقرار التصنيع", "تم تحديث صفحات الموردين وملفات التصنيع بتاريخ 19 نوفمبر 2026؛ لا تمثل لقطة السعر ضمان توافر.", 4)
    headers = ["المصدر", "الرابط", "إيه اللي اتراجع منه", "ملاحظة/حدود"]
    for col, value in enumerate(headers, 1):
        refs.cell(5, col, value)
    style_header(refs, 5, 1, 4)
    refs.row_dimensions[5].height = 35
    for r_idx, row in enumerate(SOURCES, 6):
        for c_idx, value in enumerate(row, 1):
            refs.cell(r_idx, c_idx, value)
        refs.cell(r_idx, 2).hyperlink = row[1]
        refs.cell(r_idx, 2).font = Font(name="Aptos", size=9, color="0563C1", underline="single")
    refs_last = 5 + len(SOURCES)
    style_body(refs, 6, refs_last, 1, 4, heights=62)
    refs.column_dimensions["A"].width = 38
    refs.column_dimensions["B"].width = 76
    refs.column_dimensions["C"].width = 70
    refs.column_dimensions["D"].width = 72
    refs.freeze_panes = "A6"
    qa_start = refs_last + 3
    refs.merge_cells(start_row=qa_start, start_column=1, end_row=qa_start, end_column=4)
    refs.cell(qa_start, 1, "فحوص CAD والتصنيع")
    refs.cell(qa_start, 1).fill = PatternFill("solid", fgColor="14283F")
    refs.cell(qa_start, 1).font = Font(name="Aptos", size=12, bold=True, color="FFFFFF")
    checks = [
        ("KiCad DRC", "0 مخالفات / 0 pads غير متصلة / 0 أخطاء footprints", "فحص CAD فقط."),
        ("KiCad ERC", "0 أخطاء / 0 تحذيرات", "فحص التوصيل المنطقي فقط."),
        ("عرض/خلوص المسارات", "كل مسارات النحاس ≥1.00mm؛ DRC بخلوص ≥1.00mm", "طبقًا لطلب المهندس."),
        ("طبقات النحاس", "70 segment على B.Cu ومسار F.Cu واحد بين stitch vias لشبكة 3V3", "الوصلتان السلكيتان مطلوبتان لتكتمل الدائرة."),
        ("الحفر/الماسك", "63 حفرة NPTH؛ 59 مركز ثقب كهربائي مكشوف في F.Mask وB.Mask", "فحص ملفات Gerber/Drill المصدرة حديثًا."),
        ("التحقق الفيزيائي", "لا توجد عينة مصنعة أو اختبار تشغيل فعلي حتى الآن", "يلزم تأكيد المصنع ثم تركيب وتجربة عينة."),
        ("موافقة المصنع", "ما زال مطلوبًا قبول لحام الأرجل من أسفل، سلكَي الجسر من الوجهين، وannulus 0.25mm", "Metanoia لم تؤكد القبول كتابةً وقت إعداد الملفات."),
    ]
    for row_idx, (a, b, c) in enumerate(checks, qa_start + 1):
        refs.cell(row_idx, 1, a)
        refs.cell(row_idx, 2, b)
        refs.merge_cells(start_row=row_idx, start_column=2, end_row=row_idx, end_column=3)
        refs.cell(row_idx, 4, c)
        for cell in refs[row_idx][:4]:
            cell.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
            cell.border = Border(bottom=Side(style="thin", color="D5DEE7"))
            cell.font = Font(name="Aptos", size=10, color="152536")
        refs.row_dimensions[row_idx].height = 42
        if "لم تؤكد" in c or "لا توجد" in b:
            for cell in refs[row_idx][:4]:
                cell.fill = PatternFill("solid", fgColor="FFF0D5")

    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.save(OUT)

    # Re-open and verify all required content, links, and embedded photos survive export.
    check = load_workbook(OUT, data_only=False)
    assert check.sheetnames == ["المكونات والشراء", "التوصيلات والتجميع", "المراجع والفحص"]
    assert len(check["المكونات والشراء"]._images) == len(PHOTO_SEQUENCE)
    assert check["المكونات والشراء"]["B6"].value.startswith("J1")
    assert "GPIO34=J6.4" in " ".join(str(check["التوصيلات والتجميع"].cell(r, c).value or "") for r in range(6, wire_last + 1) for c in range(1, 6))
    assert check["المكونات والشراء"]["F6"].hyperlink is not None
    print(f"Created and verified {OUT}")
    print(f"Sheets={check.sheetnames}; embedded product images={len(check['المكونات والشراء']._images)}; BOM rows={len(bom_rows)-1}")

if __name__ == "__main__":
    main()
