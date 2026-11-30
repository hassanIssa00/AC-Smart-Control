from __future__ import annotations

import html
import sys
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


PROJECT = Path(__file__).resolve().parents[1]
OUTDIR = PROJECT / "outputs" / "R9_Final_Review_2026-11-19"
XLSX = OUTDIR / "ClimaSmart_R9_BOM_And_Connections_2026-11-19.xlsx"
PDF = OUTDIR / "ClimaSmart_R9_BOM_And_Connections_2026-11-19.pdf"
ASSETS = PROJECT / "outputs" / "R9_Final_Review" / "assets"
FONT = ASSETS / "NotoNaskhArabic-Variable.ttf"
DEPS = PROJECT.parents[0] / ".tools" / "pdfdeps"
sys.path.insert(0, str(DEPS))

import arabic_reshaper  # noqa: E402
from bidi.algorithm import get_display  # noqa: E402


PHOTO_SEQUENCE = [
    "cui_terminal_series.jpg", "esp32.jpg", "female.jpg", "male.jpg", "buckIllustrative.jpg",
    "diode.jpg", "cap.jpg", "disc.jpg", "cap.jpg", "cap_1206_illustration.png",
    "resistor.jpg", "resistor.jpg", "resistor.jpg", "resistor.jpg", "resistor.jpg",
    "transistor.jpg", "led.jpg", "dht22.jpg", "water.jpg", "relay.jpg", "supply.jpg",
    "stitch_wire_illustration.png", "male.jpg", "disc.jpg",
]

NAVY = colors.HexColor("#14283F")
BLUE = colors.HexColor("#1E4264")
TEAL = colors.HexColor("#127C8A")
INK = colors.HexColor("#152536")
MUTED = colors.HexColor("#56677A")
PALE = colors.HexColor("#F3F7FA")
PALE_BLUE = colors.HexColor("#EAF1F7")
AMBER = colors.HexColor("#FFF0D5")
AMBER_INK = colors.HexColor("#704600")
GREEN = colors.HexColor("#DFF3E4")
WHITE = colors.white


def rtl(value) -> str:
    text = "" if value is None else str(value)
    if any("\u0600" <= char <= "\u06ff" for char in text):
        return get_display(arabic_reshaper.reshape(text), base_dir="R")
    return text


def para(value, style, allow_markup=False):
    value = "" if value is None else str(value)
    if allow_markup:
        return Paragraph(value, style)
    visual = html.escape(rtl(value)).replace("\n", "<br/>")
    return Paragraph(visual, style)


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "R9Title", parent=base["Title"], fontName="R9Arabic", fontSize=23,
            leading=31, textColor=WHITE, alignment=TA_RIGHT, spaceAfter=5,
        ),
        "subtitle": ParagraphStyle(
            "R9Sub", parent=base["Normal"], fontName="R9Arabic", fontSize=11,
            leading=16, textColor=colors.HexColor("#D9E5F0"), alignment=TA_RIGHT,
        ),
        "h1": ParagraphStyle(
            "R9H1", parent=base["Heading1"], fontName="R9Arabic", fontSize=16,
            leading=21, textColor=NAVY, alignment=TA_RIGHT, spaceBefore=2, spaceAfter=7,
        ),
        "h2": ParagraphStyle(
            "R9H2", parent=base["Heading2"], fontName="R9Arabic", fontSize=11,
            leading=15, textColor=BLUE, alignment=TA_RIGHT, spaceBefore=4, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "R9Body", parent=base["BodyText"], fontName="R9Arabic", fontSize=9.2,
            leading=13.2, textColor=INK, alignment=TA_RIGHT, spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "R9Small", parent=base["BodyText"], fontName="R9Arabic", fontSize=7.7,
            leading=10.3, textColor=INK, alignment=TA_RIGHT,
        ),
        "cell": ParagraphStyle(
            "R9Cell", parent=base["BodyText"], fontName="R9Arabic", fontSize=7.2,
            leading=9.3, textColor=INK, alignment=TA_RIGHT,
        ),
        "cellsmall": ParagraphStyle(
            "R9CellSmall", parent=base["BodyText"], fontName="R9Arabic", fontSize=6.8,
            leading=8.5, textColor=INK, alignment=TA_RIGHT,
        ),
        "header": ParagraphStyle(
            "R9Header", parent=base["BodyText"], fontName="R9Arabic", fontSize=8.1,
            leading=10, textColor=WHITE, alignment=TA_CENTER,
        ),
        "covermetric": ParagraphStyle(
            "R9Metric", parent=base["BodyText"], fontName="R9Arabic", fontSize=14,
            leading=18, textColor=NAVY, alignment=TA_CENTER,
        ),
        "coverlabel": ParagraphStyle(
            "R9MetricLabel", parent=base["BodyText"], fontName="R9Arabic", fontSize=8,
            leading=11, textColor=MUTED, alignment=TA_CENTER,
        ),
        "link": ParagraphStyle(
            "R9Link", parent=base["BodyText"], fontName="R9Arabic", fontSize=7,
            leading=9, textColor=TEAL, alignment=TA_RIGHT,
        ),
    }


def header_page(canvas, doc):
    canvas.saveState()
    page_w, page_h = landscape(A4)
    canvas.setFillColor(NAVY)
    canvas.rect(0, page_h - 5 * mm, page_w, 5 * mm, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor("#D5DEE7"))
    canvas.setLineWidth(0.55)
    canvas.line(16 * mm, 14 * mm, page_w - 16 * mm, 14 * mm)
    canvas.setFont("R9Arabic", 7.6)
    canvas.setFillColor(MUTED)
    canvas.drawString(16 * mm, 9.2 * mm, "ClimaSmart ESP32 Rev A | R9")
    canvas.drawRightString(page_w - 16 * mm, 9.2 * mm, rtl(f"صفحة {doc.page}"))
    canvas.restoreState()


def table_style(header=True, row_count=1):
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CCD6E0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("TOPPADDING", (0, 0), (-1, 0), 6),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ]
        for row in range(1, row_count):
            commands.append(("BACKGROUND", (0, row), (-1, row), WHITE if row % 2 else PALE))
    return TableStyle(commands)


def link_para(label: str, url: str, style) -> Paragraph:
    safe_url = html.escape(url, quote=True)
    return para(f'<link href="{safe_url}" color="#127C8A">{rtl(label)}</link>', style, allow_markup=True)


def load_data():
    wb = load_workbook(XLSX, data_only=False)
    bom_ws, wire_ws, refs_ws = wb.worksheets
    bom = []
    for row_idx in range(6, bom_ws.max_row + 1):
        ref = bom_ws.cell(row_idx, 2).value
        if not ref:
            continue
        row = [bom_ws.cell(row_idx, col).value for col in range(1, 9)]
        row[5] = bom_ws.cell(row_idx, 6).hyperlink.target if bom_ws.cell(row_idx, 6).hyperlink else row[5]
        bom.append(row)

    wire = []
    for row_idx in range(6, wire_ws.max_row + 1):
        row = [wire_ws.cell(row_idx, col).value for col in range(1, 6)]
        if any(value is not None for value in row):
            wire.append(row)

    refs = []
    for row_idx in range(6, refs_ws.max_row + 1):
        title = refs_ws.cell(row_idx, 1).value
        if title and "فحوص CAD" in str(title):
            break
        if not title:
            continue
        url = refs_ws.cell(row_idx, 2).hyperlink.target if refs_ws.cell(row_idx, 2).hyperlink else refs_ws.cell(row_idx, 2).value
        checked = refs_ws.cell(row_idx, 3).value
        note = refs_ws.cell(row_idx, 4).value
        refs.append((title, url, checked, note))

    checks_header = None
    checks = []
    for row_idx in range(1, refs_ws.max_row + 1):
        first = str(refs_ws.cell(row_idx, 1).value or "")
        if "فحوص CAD" in first:
            checks_header = row_idx + 1
            break
    if checks_header:
        for row_idx in range(checks_header, refs_ws.max_row + 1):
            vals = [refs_ws.cell(row_idx, col).value for col in range(1, 5)]
            if vals[0]:
                checks.append(vals)
    return bom, wire, refs, checks


def build():
    if not XLSX.exists():
        raise FileNotFoundError(XLSX)
    if not FONT.exists():
        raise FileNotFoundError(FONT)
    pdfmetrics.registerFont(TTFont("R9Arabic", str(FONT)))
    pdfmetrics.registerFontFamily("R9Arabic", normal="R9Arabic", bold="R9Arabic", italic="R9Arabic", boldItalic="R9Arabic")
    st = styles()
    bom, wire, refs, checks = load_data()

    doc = BaseDocTemplate(
        str(PDF), pagesize=landscape(A4), title="ClimaSmart ESP32 Rev A - R9 BOM and Wiring",
        author="ClimaSmart project", subject="R9 parts list, wiring, sources, and manufacturing checks",
        leftMargin=16 * mm, rightMargin=16 * mm, topMargin=13 * mm, bottomMargin=19 * mm,
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=header_page)])
    story = []

    # Cover and manufacturing gate.
    story.append(Spacer(1, 8 * mm))
    title_box = Table([
        [para("ClimaSmart ESP32 | مراجعة القطع والتوصيلات", st["title"])],
        [para("إصدار R9 • 19 نوفمبر 2026 • وثيقة المكونات والتجميع", st["subtitle"])],
    ], colWidths=[doc.width])
    title_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, 0), 13), ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 2), ("BOTTOMPADDING", (0, 1), (-1, 1), 13),
    ]))
    story.append(title_box)
    story.append(Spacer(1, 7 * mm))
    metric_rows = [
        [para("104 × 92 mm", st["covermetric"]), para("دبل نحاس", st["covermetric"]), para("63", st["covermetric"]), para("1.00 mm", st["covermetric"])],
        [para("أبعاد اللوحة", st["coverlabel"]), para("من دون PTH", st["coverlabel"]), para("ثقب NPTH", st["coverlabel"]), para("أقل عرض وخلوص للمسار", st["coverlabel"])],
    ]
    metrics = Table(metric_rows, colWidths=[doc.width / 4] * 4)
    metrics.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#C5D5E3")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, WHITE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 10), ("BOTTOMPADDING", (0, 0), (-1, 1), 9),
    ]))
    story.append(metrics)
    story.append(Spacer(1, 5 * mm))
    story.append(para("مهم قبل إرسال الطلب للمصنع", st["h1"]))
    warning = Table([[para(
        "Metanoia لم تؤكد كتابةً أنها ستنفذ اللحام اليدوي المطلوب. لا تطلب تصنيعًا أو تجميعًا قبل الحصول على موافقة صريحة على: عدم ترسيب أي ثقب، لحام أرجل المكونات من أسفل اللوحة، تركيب سلكَي الجسر ولحام كل طرف من الوجهين، وقبول حلقة النحاس الشعاعية 0.25 مم حول ثقوب الهيدر NPTH. إذا لم يقبلوا هذه النقاط، أوقف الطلب واطلب منهم حلًا تصنيعيًا معتمدًا.",
        ParagraphStyle("warn", parent=st["body"], fontSize=10.2, leading=15, textColor=AMBER_INK),
    )]], colWidths=[doc.width])
    warning.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER), ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#E6B65C")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(warning)
    story.append(Spacer(1, 5 * mm))
    story.append(para("ملخص اللوحة", st["h2"]))
    bullets = [
        "المداخل والمخارج: 12V DC؛ وحدة Buck ثابتة 5V؛ ESP32 DevKit RAM ESP-32S ذات 30 رجلًا؛ مخارج منفصلة ثلاثية الأسلاك للريلاي وDHT22 وحساس الماء.",
        "الخريطة مشروطة بموديل RAM ESP-32S 30-pin المحدد واتجاه USB ناحية الحافة السفلية المطبوعة: GPIO34 للماء، GPIO5 لبيانات DHT22، وGPIO18 لأمر الريلاي. GPIO2/D2 وGPIO3/RX0/D3 غير موصلين.",
        "لا توصل 220V AC بهذه اللوحة. الـLED يتبع أمر الريلاي ولا يثبت أن التكييف أو الحمل يعمل فعليًا.",
        "الاختبارات المذكورة في هذه الوثيقة فحوص CAD وملفات تصنيع فقط. لم تُصنع عينة ولم يُجرَ اختبار كهربائي أو اختبار تشغيل حقيقي.",
    ]
    for item in bullets:
        story.append(para("• " + item, st["body"]))
    story.append(Spacer(1, 2 * mm))
    story.append(para("استخدم ملف ZIP المسمى R9 للتصنيع فقط، واتبع ملف ملاحظة المصنع المرفق داخله. احتفظ بـR8 كما هي ولا تخلط ملفات إصدارات مختلفة.", st["small"]))
    story.append(PageBreak())

    # BOM, six parts per page to keep the photographs and notes legible.
    group_size = 6
    bom_headers = ["صورة", "السعر والحالة / الرابط", "ملاحظة المطابقة", "الدور", "المواصفة المطلوبة", "القطعة", "المرجع / الكمية"]
    for offset in range(0, len(bom), group_size):
        chunk = bom[offset:offset + group_size]
        page_number = offset // group_size + 1
        story.append(para(f"قائمة القطع والشراء | صفحة {page_number} من {(len(bom) + group_size - 1) // group_size}", st["h1"]))
        story.append(para("الأسعار والمخزون لقطة وقت إعداد الملف؛ راجع المتجر قبل الشراء. الصور توضيحية عند الإشارة إلى ذلك في الملاحظة.", st["small"]))
        story.append(Spacer(1, 3 * mm))
        data = [[para(h, st["header"]) for h in bom_headers]]
        for i, row in enumerate(chunk, start=offset):
            _, ref_qty, component, spec, role, url, price, note = row
            photo = Image(str(ASSETS / PHOTO_SEQUENCE[i]), width=38, height=38, kind="proportional")
            source_text = para(price, st["cellsmall"])
            link = row[5] if isinstance(row[5], str) and row[5].startswith("http") else ""
            if link:
                link_label = link_para("رابط المنتج أو الداتا شيت", link, st["link"])
                price_cell = [link_label, source_text]
            else:
                price_cell = source_text
            cells = [
                photo,
                price_cell,
                para(note, st["cellsmall"]),
                para(role, st["cell"]),
                para(spec, st["cell"]),
                para(component, st["cell"]),
                para(ref_qty, st["cell"]),
            ]
            data.append(cells)
        tbl = Table(data, colWidths=[43, 114, 137, 105, 190, 127, 75], repeatRows=1, hAlign="CENTER")
        tbl.setStyle(table_style(row_count=len(data)))
        story.append(tbl)
        if offset + group_size < len(bom):
            story.append(PageBreak())

    # Wiring table.
    story.append(PageBreak())
    story.append(para("خريطة التوصيلات والتجميع", st["h1"]))
    story.append(para("اتبع ترقيم الأرجل على اللوحة. توصيل الأسلاك الخارجية يكون حسب اسم الإشارة وGND وVCC الموضح لكل موصل.", st["small"]))
    story.append(Spacer(1, 3 * mm))
    wire_headers = ["تنبيه", "خطوة التجميع / الاتجاه", "التوصيل الصحيح", "الموصل / القطعة", "الخطوة"]
    wire_data = [[para(h, st["header"]) for h in wire_headers]]
    for row in wire:
        step, connector, correct, action, note = row
        wire_data.append([
            para(note, st["cell"]), para(action, st["cell"]), para(correct, st["cell"]),
            para(connector, st["cell"]), para(step, st["cell"]),
        ])
    wire_tbl = Table(wire_data, colWidths=[145, 180, 260, 140, 77], repeatRows=1, hAlign="CENTER")
    wire_tbl.setStyle(table_style(row_count=len(wire_data)))
    for idx, row in enumerate(wire, start=1):
        if any(token in str(row[0] or "") for token in ("NPTH", "الجسر", "الطبقتين")):
            wire_tbl.setStyle(TableStyle([("BACKGROUND", (0, idx), (-1, idx), AMBER)]))
        if "ESP32" in str(row[0] or ""):
            wire_tbl.setStyle(TableStyle([("BACKGROUND", (0, idx), (-1, idx), GREEN)]))
    story.append(wire_tbl)

    # Sources, split into two pages.
    story.append(PageBreak())
    ref_headers = ["حدود / ملاحظة", "ما تمت مراجعته", "الرابط", "المصدر"]
    for offset in (0, 7):
        if offset == 7:
            story.append(PageBreak())
        chunk = refs[offset:offset + 7]
        story.append(para(f"المراجع الأساسية وملاحظات التحقق | {offset + 1}–{offset + len(chunk)} من {len(refs)}", st["h1"]))
        story.append(Spacer(1, 3 * mm))
        data = [[para(h, st["header"]) for h in ref_headers]]
        for title, url, checked, note in chunk:
            safe_url = str(url or "")
            source_link = link_para(title or "افتح المصدر", safe_url, st["cell"]) if safe_url.startswith("http") else para(title, st["cell"])
            data.append([
                para(note, st["cellsmall"]), para(checked, st["cell"]), source_link,
                para(title, st["cell"]),
            ])
        tbl = Table(data, colWidths=[175, 300, 185, 165], repeatRows=1, hAlign="CENTER")
        tbl.setStyle(table_style(row_count=len(data)))
        story.append(tbl)

    # CAD and manufacturing gate summary.
    story.append(PageBreak())
    story.append(para("نتائج فحص R9 وحدود التحقق", st["h1"]))
    story.append(para("نتائج التصميم الرقمي لا تثبت وحدها جودة التصنيع أو التوافق المادي للقطع أو التشغيل بعد اللحام.", st["small"]))
    story.append(Spacer(1, 3 * mm))
    qa_headers = ["حدود الفحص", "النتيجة", "البند"]
    qa_data = [[para(h, st["header"]) for h in qa_headers]]
    for row in checks:
        label, result, _, limit = row
        qa_data.append([para(limit, st["cell"]), para(result, st["cell"]), para(label, st["cell"])])
    qa_tbl = Table(qa_data, colWidths=[250, 405, 175], repeatRows=1, hAlign="CENTER")
    qa_tbl.setStyle(table_style(row_count=len(qa_data)))
    for idx, row in enumerate(checks, start=1):
        joined = " ".join(str(v or "") for v in row)
        if "لم تؤكد" in joined or "لا توجد" in joined:
            qa_tbl.setStyle(TableStyle([("BACKGROUND", (0, idx), (-1, idx), AMBER)]))
    story.append(qa_tbl)
    story.append(Spacer(1, 5 * mm))
    final_box = Table([[para(
        "الخطوة قبل الطلب: أرسل ملاحظة المصنع بالعربية واطلب ردًا مكتوبًا بقبول NPTH بالكامل، لحام الأرجل من أسفل، لحام جسرَي السلك على الوجهين، وحلقة 0.25 مم. بعد موافقتهم اطلب عينة واحدة، ثم اختبر اتصال كل شبكة، خرج 5V و3.3V، قراءة الحساسات، وأمر الريلاي قبل توصيل أي حمل.",
        ParagraphStyle("finalnote", parent=st["body"], fontSize=9.2, leading=14, textColor=AMBER_INK),
    )]], colWidths=[doc.width])
    final_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER), ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#E6B65C")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(final_box)

    doc.build(story)
    print(f"Created {PDF}")
    print(f"BOM items={len(bom)}; wiring rows={len(wire)}; references={len(refs)}; QA checks={len(checks)}")


if __name__ == "__main__":
    build()
