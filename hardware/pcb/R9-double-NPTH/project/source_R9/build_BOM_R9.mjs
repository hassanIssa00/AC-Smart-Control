import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const assetDir = path.join(root, 'outputs', 'R9_Final_Review', 'assets');
const outDir = path.join(root, 'outputs', 'R9_Final_Review_2026-11-19');
const docsDir = path.join(root, 'documentation_R9');
const xlsxPath = path.join(outDir, 'ClimaSmart_R9_BOM_And_Connections_2026-11-19.xlsx');

const links = {
  esp32: 'https://www.ram-e-shop.com/shop/kit-esp32-esp32s-30pin-esp-32s-30pin-development-board-wifi-bluetooth-with-new-cp2102-chip-7433',
  female: 'https://www.ram-e-shop.com/shop/ph2-1x40-female-ph2-pin-header-female-1x40-straight-2-54mm-5833',
  male: 'https://www.ram-e-shop.com/shop/ph1-1x40-male-ph1-pin-header-male-1x40-straight-2-54mm-5808',
  terminal: 'https://www.sameskydevices.com/product/resource/tb007-508.pdf',
  buck: 'https://v2.fares-pcb.com/shop/power-management/5v-3a-dc-dc-buck-converter-module-lm2596/',
  diode: 'https://electronicsegypt.com/p/1n5822-schottky-diode-3a-40v',
  electrolytic25: 'https://www.ram-e-shop.com/shop/c-220u25v-capacitor-220uf-25v-6067',
  electrolyticSearch: 'https://www.ram-e-shop.com/shop?search=220uF',
  disc: 'https://www.ram-e-shop.com/shop/c-pf-104-ceramic-capacitor-pf104-100nf-25v-6240',
  smdCaps: 'https://www.ram-e-shop.com/shop/category/smd-resistors-capacitors-183',
  resistors: 'https://www.ram-e-shop.com/shop/smd-resistor-0-25w-size-1206-price-per-1-resistor-8886',
  transistor: 'https://www.ram-e-shop.com/shop/2n3904-transistor-2n3904-6212',
  led: 'https://www.ram-e-shop.com/shop/3mm-led-gg-led-3mm-green-color-6194',
  dht: 'https://www.ram-e-shop.com/shop/sen-dht22-sen-dht-22-am2302-precision-temperature-humidity-sensor-asair-r-original-brand-7092?category=165',
  water: 'https://www.ram-e-shop.com/shop/kit-c43-water-sensor-c43-water-level-sensor-liquid-water-droplet-depth-detection-7157',
  relay: 'https://www.ram-e-shop.com/shop/kit-m2-1relay-1-output-relay-module-works-on-5v-signal-sku-kit-m2-7077',
  adapter: 'https://www.ram-e-shop.com/shop/adapter-fixed-12v-2a-wall-power-adapter-12vdc-2a-high-quality-adapter-5572',
  metanoia: 'https://metanoia-eg.com/capabilities/',
  kicad: 'https://docs.kicad.org/10.0/ast/pcbnew/pcbnew.pdf',
  espDatasheet: 'https://documentation.espressif.com/esp32_datasheet_en.html',
  espDevkit: 'https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html',
  relayDatasheet: 'https://www.ram-e-shop.com/shop/kit-m2-1relay-1-output-relay-module-works-on-5v-signal-sku-kit-m2-7077',
  diodeDatasheet: 'https://www.st.com/resource/en/datasheet/1n5822.pdf',
  forum: 'https://forum.kicad.info/t/any-thoughts-on-how-to-ensure-i-didnt-make-some-rookie-mistake-before-sending-it-to-a-board-house/16253',
  community: 'https://www.reddit.com/r/KiCad/comments/1rqsb4j/what_checks_do_you_normally_do_before_sending_a/',
};

const items = [
  ['J1', 1, 'بلوك طرفي 2 نقطة', 'CUI TB007-508-02؛ pitch 5.08mm؛ ثقب 1.6mm؛ قاعدة أفقية 2 position', 'مدخل 12V DC: pin1 موجب / pin2 أرضي', 'cui_terminal_series.jpg', links.terminal, 'سعر/توافر محلي غير مؤكد؛ الصورة من نفس السلسلة لكنها عينة 3 نقاط. اشترِ بالضبط 2-position وراجع الاتجاه والأبعاد.'],
  ['U1', 1, 'لوحة ESP32 DevKit 30-pin', 'ESP-32S 30-pin من RAM؛ صفان ×15؛ 2.54mm؛ تباعد الصفين 25.4mm؛ نفس pin order الموضح بالصورة', 'المتحكم الرئيسي؛ USB في اتجاه الحافة السفلية كما هو موضح باللوحة', 'esp32.jpg', links.esp32, 'السعر المعروض 280ج. لا تستبدلها بـ38-pin أو ESP32-C3/S3 أو DevKitC مختلف. افحص ترتيب البنات قبل الشراء.'],
  ['J6,J7', 1, 'سوكت أنثى 1×40، يُقص', 'قص 15+15 رجل للـESP32، و3 أرجل لسوكت J5؛ 2.54mm مستقيم', 'تركيب ESP32 قابل للفك، وسوكت للـBuck', 'female.jpg', links.female, 'الصفحة تعرض 5ج للقطعة؛ تأكد من طول السوكت وسمك البنات، واقصه إلى 33 رجل إجمالًا.'],
  ['J2,J3,J4', 1, 'هيدر ذكر 1×40، يُقص', 'اقص 3 قطع ×3 أرجل؛ 2.54mm مستقيم', 'مخارج الريلاي وDHT22 وحساس الماء', 'male.jpg', links.male, 'الصفحة تعرض 2ج للقطعة. المطلوب 9 أرجل إجمالًا.'],
  ['J5', 1, 'Buck module ثابت 5V', 'FARES FB-0077؛ خرج ثابت 5V؛ IN/GND/OUT؛ صف 3 أرجل متوافق 7805؛ 7–40V input', 'ينزل 12V إلى 5V للـESP32 والريلاي', 'buckIllustrative.jpg', links.buck, 'الموقع يعرض 50ج ومخزونًا وقت البحث. الصورة استرشادية وليست صورة مطابقة للموديول. طابق الأرجل والجسم 23×15mm مع البصمة قبل التلحيم، وقس الخرج 5V.'],
  ['D0', 1, 'دايود شوتكي 1N5822', 'DO-201AD؛ 3A/40V؛ راعِ اتجاه الشريط', 'حماية عكس القطبية بين مدخل 12V والـBuck', 'diode.jpg', links.diode, 'الشريط ناحية VIN_PROT / دخل الـBuck؛ الأنود ناحية VIN_RAW / موجب J1.'],
  ['C1', 1, 'مكثف إلكتروليتي 220µF', '25V أو أعلى؛ Radial؛ pitch 2.5mm مطابق للبصمة', 'ترشيح دخل 12V بعد الدايود', 'cap.jpg', links.electrolytic25, 'صفحة 220µF/25V عرضت نفاد مخزون. 220µF/35V بديل كهربائيًا إذا تطابق pitch وقطر الجسم. التزم بالقطبية.'],
  ['C2', 1, 'مكثف سيراميك 100nF', 'PF104 / 100nF؛ 25V أو أعلى؛ قرص؛ lead pitch 2.5mm', 'ترشيح دخل التغذية', 'disc.jpg', links.disc, 'السعر المعروض 0.75ج. تأكد من pitch قبل التركيب.'],
  ['C3', 1, 'مكثف إلكتروليتي 220µF', '10V أو أعلى؛ Radial؛ pitch 2.5mm مطابق للبصمة', 'ترشيح خط 5V', 'cap.jpg', links.electrolyticSearch, '220µF/25V أو 35V ينفع كهربائيًا؛ راجع pitch/الارتفاع والقطبية.'],
  ['C4', 1, 'مكثف سيراميك SMD', '100nF؛ 1206 / 3216 metric', 'فلترة مدخل ADC لحساس الماء', 'cap_1206_illustration.png', links.smdCaps, 'الصورة توضيحية لحجم 1206؛ اختَر 100nF 1206. يركب على الوجه السفلي.'],
  ['R3', 1, 'مقاومة SMD 4.7kΩ', '1206؛ 1% مفضّل؛ 0.25W مناسب', 'Pull-up لخط DHT_DATA إلى 3V3', 'resistor.jpg', links.resistors, 'السعر يعرض للمقاومة الواحدة؛ اختر القيمة 4.7kΩ.'],
  ['R4', 1, 'مقاومة SMD 1kΩ', '1206؛ 1% مفضّل', 'مقاومة سلسلة بين حساس الماء ومدخل ADC', 'resistor.jpg', links.resistors, 'اختر 1kΩ.'],
  ['R5,R7', 2, 'مقاومة SMD 100kΩ', '1206؛ 1% مفضّل', 'R5 يسحب ADC إلى GND؛ R7 يسحب قاعدة Q1 إلى GND', 'resistor.jpg', links.resistors, 'قطعتان بنفس القيمة 100kΩ.'],
  ['R6', 1, 'مقاومة SMD 2.2kΩ', '1206؛ 1% مفضّل', 'تحديد تيار قاعدة ترانزستور الريلاي', 'resistor.jpg', links.resistors, 'اختر 2.2kΩ.'],
  ['R8', 1, 'مقاومة SMD 1kΩ', '1206؛ 1% مفضّل', 'تحديد تيار LED الحالة', 'resistor.jpg', links.resistors, 'اختر 1kΩ.'],
  ['Q1', 1, 'ترانزستور NPN 2N3904', 'TO-92؛ طابق ترتيب E-B-C مع القطعة الفعلية والبصمة', 'سحب دخل الريلاي إلى الأرضي بأمر GPIO18', 'transistor.jpg', links.transistor, 'صفحة RAM تعرض 0.75ج لكن المخزون متغير. لا تستبدل بترانزستور مختلف قبل مراجعة ترتيب الأرجل.'],
  ['LED1', 1, 'LED أخضر 3mm', 'Through-hole؛ ثقب 0.8mm؛ راجع القطبية وطول الأرجل', 'يضيء مع أمر GPIO18 فقط؛ لا يؤكد عمل التكييف', 'led.jpg', 'https://www.ram-e-shop.com/shop/3mm-led-gg-led-3mm-green-color-6194', 'ركّب الأنود ناحية R8 والكاثود ناحية GND.'],
  ['J3', 1, 'حساس حرارة ورطوبة DHT22', 'AM2302 أصلي، الحساس العاري 4 أرجل؛ ليس شرطًا تركيبه على اللوحة', 'خارج البورد ويتصل بثلاثة أسلاك: DATA/GND/3V3', 'dht22.jpg', links.dht, 'السعر الذي ظهر 275ج؛ المخزون يتغير. الصورة إرشادية. رجل NC في الحساس العاري تظل بدون توصيل.'],
  ['J4', 1, 'حساس ماء C43 تماثلي', 'جهد تشغيل 3–5V؛ خرج Analog؛ اختر S/−/+', 'خارج البورد ويتصل بثلاثة أسلاك: SIG/GND/3V3', 'water.jpg', links.water, 'السعر المعروض 25ج. غذِّه من 3V3 لحماية ADC.'],
  ['J2', 1, 'موديول ريلاي 1 قناة 5V KIT.M2', '5V؛ optocoupler؛ Jumper اختيار HIGH/LOW؛ اختَر LOW', 'خارج البورد؛ DC+ إلى 5V، DC− إلى GND، IN إلى J2-1', 'relay.jpg', links.relay, 'السعر المعروض 40ج؛ المخزون متغير. اتبع أسماء أطراف الموديول لا ترتيبها في الصورة. لا توصل AC إلى لوحة R9.'],
  ['J1', 1, 'محوّل 12V DC / 2A', 'منظم ومغلق؛ خرج 12V DC؛ موجب/أرضي معروفان', 'التغذية الخارجية للوحة', 'supply.jpg', links.adapter, 'تحقق من القطبية والخرج بالملتيميتر. وصل إلى J1 فقط.'],
  ['VIA stitch', 2, 'سلك نحاس صلب مقصدر', 'قطر 0.25–0.35mm؛ طول تقريبي 10–12mm لكل وصلة', 'جسر يدوي بين B.Cu وF.Cu عند الثقبين المحددين', 'stitch_wire_illustration.png', 'شراء من محل إلكترونيات محلي', 'ضروري: مرّر سلكًا في كل ثقب 0.6mm والحم الطرفين على الوجهين. لا تترك أيًا منهما فارغًا.'],
  ['J2/J3/J4', 3, 'أسلاك توصيل 3 نواقل', 'سلك مرن معزول مناسب للمسافة؛ سمِّ الأطراف قبل التوصيل', 'وصل الحساسات/الريلاي الخارجي بمخارج اللوحة', 'male.jpg', 'شراء من محل إلكترونيات محلي', 'لا تعكس 3V3 وGND. حساس الماء يعمل تماثليًا على 3V3.'],
  ['TP1,TP3', 2, 'نقطتا اختبار مطبوعتان', 'Pads موجودة على PCB: +5V وGND؛ لا تحتاج شراء قطعة', 'فحص 5V والأرضي أثناء التجميع', 'disc.jpg', 'لا يلزم شراء', 'مكانا قياس على البورد فقط.'],
];

const priceStatus = [
  'لا يوجد سعر محلي مؤكد للقطعة المطابقة؛ اطلب CUI TB007-508-02 أو بديلًا مطابقًا بعد فحص الأبعاد.',
  '280ج ظاهر بصفحة RAM؛ راجع المخزون عند الشراء.',
  '5ج ظاهر بصفحة RAM للقطعة 1×40.',
  '2ج ظاهر بصفحة RAM للقطعة 1×40.',
  '50ج ظاهر بصفحة FARES والمخزون مذكور؛ يتغير.',
  '3–5ج بسوق مصر حسب صفحة مقارنة؛ تحقق من السعر والقطعة الأصلية.',
  '1.25ج؛ صفحة 220µF/25V أظهرت نفاد مخزون.',
  '0.75ج ظاهر بصفحة RAM.',
  '220µF/35V ظهر بنحو 1.50ج؛ تحقق من pitch والجسم.',
  'السعر والتوافر غير محددين لقطعة 100nF 1206.',
  '0.25ج لكل مقاومة 1206؛ اختر 4.7kΩ.',
  '0.25ج لكل مقاومة 1206؛ اختر 1kΩ.',
  '0.25ج لكل مقاومة؛ المطلوب قطعتان 100kΩ.',
  '0.25ج لكل مقاومة 1206؛ اختر 2.2kΩ.',
  '0.25ج لكل مقاومة 1206؛ اختر 1kΩ.',
  '0.75ج ظاهر؛ حالة المخزون متغيرة بين صفحات RAM.',
  'السعر الحالي غير مؤكد؛ اختر أخضر 3mm.',
  '275ج ظهر لقطعة DHT22 أصلية؛ توافر المخزون غير محسوم.',
  '25ج ظاهر بصفحة RAM.',
  '40ج ظاهر بصفحة RAM؛ بعض نتائج الموقع أشارت لنفاد المخزون.',
  'راجع سعر محول 12V/2A وحالة التوافر مع المتجر.',
  'سلك نحاس صلب متوفر بمحلات الإلكترونيات؛ السعر حسب الطول والقطر.',
  'سعر أسلاك التوصيل حسب الطول والنوع.',
  'لا يلزم شراء.',
];

const wiring = [
  ['قبل التركيب', 'اتجاه لوحة ESP32', 'ركّب RAM ESP-32S 30pin فقط: USB ناحية الحافة السفلية المطبوعة على البورد؛ J6 هو الصف الأيسر وJ7 الأيمن.', 'لا تركب 38-pin أو C3/S3 أو DevKitC بترتيب مختلف.', 'مطابقة ميكانيكية وكهربائية للصفوف.'],
  ['تغذية اللوحة', 'J1', 'Pin 1 = +12V DC، Pin 2 = GND.', 'استخدم محول 12V DC منظم، وافحص القطبية بالملتيميتر.', 'لا تدخل 220V AC إلى PCB.'],
  ['حماية التغذية', 'D0 1N5822', 'الأنود إلى VIN_RAW / موجب J1؛ الطرف ذو الشريط إلى VIN_PROT / J5 pin 1.', 'اتبع الشريط المطبوع على جسم الدايود.', 'عكس الاتجاه يمنع/يضر التغذية.'],
  ['محول 5V', 'J5 / FARES FB-0077', 'Pin 1 = VIN_PROT/IN؛ Pin 2 = GND؛ Pin 3 = +5V/OUT.', 'الموديول يركب في سوكت J5 الأنثى؛ طابق IN-GND-OUT قبل التشغيل.', 'قِس الخرج 5V قبل إدخال ESP32.'],
  ['ESP32 تغذية', 'J6/J7', 'J6 pin 15 = VIN/5V؛ J6 pin 14 = GND؛ J7 pin 15 = 3V3؛ J7 pin 14 = GND.', 'تأكد من اتجاه USB للـESP32 حسب الصف الأول.', 'لا توصل USB ومصدر 5V خارجي في نفس الوقت أثناء أول اختبار.'],
  ['حساس الماء', 'J4', 'Pin 1 SIG/S → GPIO34 (ADC1)؛ Pin 2 −/GND → GND؛ Pin 3 +/VCC → 3V3.', 'حساس C43 خارج البورد؛ استخدم خرجه التماثلي، وشغله 3.3V.', 'GPIO34 مدخل فقط؛ هذا مناسب لقراءة ADC.'],
  ['حساس الحرارة والرطوبة', 'J3', 'Pin 1 DATA → GPIO5؛ Pin 2 GND → GND؛ Pin 3 VCC/+ → 3V3.', 'لـDHT22 العاري: الأرجل من الأمام pin1=VDD، pin2=DATA، pin3=NC بدون توصيل، pin4=GND.', 'المقاومة R3=4.7kΩ pull-up موجودة على البورد.'],
  ['الريلاي الخارجي', 'J2', 'Pin 1 IN → IN بالموديول؛ Pin 2 GND → DC−؛ Pin 3 +5V → DC+.', 'اضبط KIT.M2 على LOW trigger؛ الأوامر من GPIO18 عبر Q1.', 'طرفا NO/COM/NC على الموديول يخصان الحمل؛ لا توصلها بهذه الثلاثة.'],
  ['إشارات ESP32', 'صف J6/J7', 'GPIO34=J6.4؛ GPIO18=J7.7؛ GPIO5=J7.8؛ D2/GPIO2 وD3/RX0/GPIO3 غير موصلين على هذه اللوحة.', 'هذه الخريطة تخص لوحة RAM ESP-32S 30pin المصورة في ورقة المكونات، مع USB باتجاه الحافة السفلية.', 'لا تعتمد خريطة أي 30pin clone آخر دون مقارنة طباعة أسماء GPIO عليه.'],
  ['LED الحالة', 'LED1', 'يضيء عند أمر GPIO18 للريلاي؛ الكاثود إلى GND والأنود عبر R8=1kΩ.', 'إضاءة LED لا تثبت أن نقاط الريلاي/المكيف تعمل.', 'مؤشر أمر فقط.'],
  ['تركيب بدون PTH', 'كل المكونات ذات الأرجل', 'ثقوب المكونات كلها NPTH؛ ركّب المكونات من فوق، والحم الأرجل إلى pads النحاس السفلي B.Cu.', 'لا يوجد نحاس داخل جدار الثقب، ولا تعتمد على الحلقة العلوية لتوصيل الرجل.', 'المصنع يجب أن يوافق على تجميع ولحام من الأسفل.'],
  ['جسر الطبقتين يدويًا', 'ثقبَا stitch فقط', 'ضع سلكين مقصدرين صلبين 0.25–0.35mm في الثقوب 0.6mm، ولحم كل سلك على الوجهين.', 'المسار الوحيد على F.Cu هو 3V3 بين هذين الثقبين.', 'الوصلتان إلزاميتان؛ من دونهما التصميم غير مكتمل كهربائيًا.'],
];

const sources = [
  ['Metanoia - قدرات التصنيع', links.metanoia, 'مرجع إعداد الدبل لاير بدون PTH؛ حدود المقاس والحفر والمسارات والخلوص حسب صفحة القدرات وقت المراجعة.', 'https://metanoia-eg.com/capabilities/'],
  ['KiCad 10 - PCB Editor/Fabrication Outputs', links.kicad, 'شرح تصدير Gerber والحفر وملفات التصنيع؛ راجع الطبقات والحفر في عارض Gerber.', 'https://docs.kicad.org/10.0/ast/pcbnew/pcbnew.pdf'],
  ['Espressif - ESP32 Datasheet', links.espDatasheet, 'GPIO34 مدخل فقط وADC1_CH6؛ GPIO18 وGPIO5 إشارات GPIO.', 'https://documentation.espressif.com/esp32_datasheet_en.html'],
  ['Espressif - ESP32-DevKitC Pinout', links.espDevkit, 'مرجع رسمي للمخاطر عند استبدال لوحات DevKit؛ ترتيب الأرجل قد يختلف بين العائلات، لذا حُددت لوحة RAM ESP-32S 30pin بعينها.', 'https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html'],
  ['RAM - ESP32S 30pin', links.esp32, 'القطعة المقترحة للتجميع؛ صفحة الموقع تعرض موديل 30pin بمتحكم ESP-WROOM-32 وCP2102.', 'https://www.ram-e-shop.com/shop/kit-esp32-esp32s-30pin-esp-32s-30pin-development-board-wifi-bluetooth-with-new-cp2102-chip-7433'],
  ['Same Sky/CUI TB007-508', links.terminal, 'مرجع ميكانيكي للبلوك الطرفي الأفقي TB007-508-02، نقطتان، pitch 5.08mm.', 'https://www.sameskydevices.com/product/resource/tb007-508.pdf'],
  ['FARES FB-0077 5V Buck', links.buck, 'صفحة FARES الحالية: خرج ثابت 5V، دخل 7–40V، حتى 3A، ترتيب IN/GND/OUT مثل 7805؛ أبعاد الصفحة 23×15mm.', 'https://v2.fares-pcb.com/shop/power-management/5v-3a-dc-dc-buck-converter-module-lm2596/'],
  ['RAM - DHT22', links.dht, 'مرجع شراء مقترح لحساس AM2302؛ المخزون/السعر يتغيران.', 'https://www.ram-e-shop.com/shop/sen-dht22-sen-dht-22-am2302-precision-temperature-humidity-sensor-asair-r-original-brand-7092?category=165'],
  ['RAM - C43 water sensor', links.water, 'صفحة RAM تذكر تشغيل 3–5V وخرج تماثلي؛ استخدم 3.3V مع ESP32.', 'https://www.ram-e-shop.com/shop/kit-c43-water-sensor-c43-water-level-sensor-liquid-water-droplet-depth-detection-7157'],
  ['RAM - KIT.M2 relay', links.relay, 'موديول 5V بإعداد HIGH/LOW؛ الصفحة تشرح اختيار LOW trigger.', 'https://www.ram-e-shop.com/shop/kit-m2-1relay-1-output-relay-module-works-on-5v-signal-sku-kit-m2-7077'],
  ['ST - 1N5822 Datasheet', links.diodeDatasheet, 'مرجع دايود شوتكي 3A/40V وحزمة DO-201AD.', 'https://www.st.com/resource/en/datasheet/1n5822.pdf'],
  ['KiCad forum - مراجعة قبل الإرسال', links.forum, 'تجارب المشاركين تؤكد أهمية مراجعة ملفات Gerber والحفر ومقاس ثقوب القطع والمحاذاة، وليس الاكتفاء بصورة 3D أو DRC.', 'https://forum.kicad.info/t/any-thoughts-on-how-to-ensure-i-didnt-make-some-rookie-mistake-before-sending-it-to-a-board-house/16253'],
  ['r/KiCad - فحوص قبل التصنيع', links.community, 'تجارب مستخدمين عن أخطاء الطبقات والماسك واتجاهات Gerber وضرورة مراجعة ملفات الإنتاج؛ هذه تجارب فردية وليست مواصفة مصنع.', 'https://www.reddit.com/r/KiCad/comments/1rqsb4j/what_checks_do_you_normally_do_before_sending_a/'],
];

function csvCell(value) {
  const text = String(value ?? '');
  return `"${text.replaceAll('"', '""')}"`;
}
function writeCsv(headers, rows) {
  return [headers, ...rows].map(row => row.map(csvCell).join(',')).join('\r\n') + '\r\n';
}

await fs.mkdir(outDir, { recursive: true });
await fs.mkdir(docsDir, { recursive: true });
await fs.writeFile(path.join(docsDir, 'BOM_R9.csv'), writeCsv(['المرجع','الكمية','المكون','المواصفات','الوظيفة','الرابط','ملاحظة'], items.map(r => [r[0],r[1],r[2],r[3],r[4],r[6],r[7]])), 'utf8');
await fs.writeFile(path.join(docsDir, 'WIRING_R9.csv'), writeCsv(['المرحلة','الموصل/القطعة','التوصيل','ملاحظة','تحذير'], wiring), 'utf8');
await fs.writeFile(path.join(docsDir, 'SOURCES_R9.txt'), sources.map(r => `${r[0]}\n${r[1]}\n${r[2]}\n`).join('\n'), 'utf8');

const wb = Workbook.create();
const bom = wb.worksheets.add('المكونات والشراء');
const wire = wb.worksheets.add('التوصيلات والتجميع');
const src = wb.worksheets.add('المراجع والفحص');

const navy = '#14283F';
const blue = '#1E4264';
const orange = '#F28C28';
const pale = '#EAF1F7';
const text = '#152536';
const green = '#DFF3E4';
const amber = '#FFF0D5';

for (const [sheet, title, subtitle, lastCol] of [
  [bom, 'ClimaSmart ESP32 Rev A | قائمة القطع والشراء في مصر', 'إصدار R9 • 19 نوفمبر 2026 • كل القطع ذات الأرجل تلحم من أسفل اللوحة؛ الحساسات والريلاي خارج البورد.', 'H'],
  [wire, 'خريطة التوصيلات والتجميع', 'اتبع أسماء البنات على اللوحة والموديولات. نسخة الدبل النحاسية كلها NPTH ولا يوجد ترسيب داخل الثقوب.', 'E'],
  [src, 'المراجع، حدود التحقق، وقرار التصنيع', 'مراجعة صفحات المصنع والقطع ومخاطر ملفات KiCad قبل الطباعة.', 'D'],
]) {
  sheet.getRange(`A1:${lastCol}1`).format = { fill: navy, font: { name: 'Aptos Display', size: 16, bold: true, color: '#FFFFFF' }, verticalAlignment: 'center', wrapText: true };
  sheet.getRange('A1').values = [[title]];
  sheet.getRange(`A2:${lastCol}2`).format = { fill: pale, font: { name: 'Aptos', size: 10, color: text, italic: true }, verticalAlignment: 'center', wrapText: true };
  sheet.getRange('A2').values = [[subtitle]];
  sheet.getRange(`A1:${lastCol}1`).format.rowHeight = 34;
  sheet.getRange(`A2:${lastCol}2`).format.rowHeight = 31;
}

// BOM and locally sourced purchase guide.
bom.getRange('A4:H4').values = [['الصورة','المرجع','القطعة','المقاس/المواصفة المطابقة للبصمة','دورها','رابط الشراء أو الداتا شيت','سعر/حالة صفحة المتجر وقت الفحص','ملاحظة مطابقة مهمة']];
bom.getRange('A4:H4').format = { fill: blue, font: { name: 'Aptos', size: 10, bold: true, color: '#FFFFFF' }, horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#A8B8C8' } };
bom.getRange('A4:H4').format.rowHeight = 42;
const bomValues = items.map(([ref, qty, name, spec, role, , link, note], index) => [null, `${ref} • ${qty}`, name, spec, role, link, priceStatus[index] ?? 'السعر والمخزون يتغيران؛ راجع المتجر قبل الشراء.', note]);
bom.getRange(`A5:H${4 + items.length}`).values = bomValues;
bom.getRange(`A5:H${4 + items.length}`).format = { font: { name: 'Aptos', size: 10, color: text }, verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#D5DEE7' } };
bom.getRange(`A5:H${4 + items.length}`).format.rowHeight = 76;
bom.getRange(`B5:B${4 + items.length}`).format = { fill: '#F2F6FA', font: { name: 'Aptos', size: 10, bold: true, color: navy }, horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true };
bom.getRange(`F5:F${4 + items.length}`).format.font = { name: 'Aptos', size: 9, color: '#0563C1', underline: 'single' };
bom.getRange('A:A').format.columnWidth = 12;
bom.getRange('B:B').format.columnWidth = 14;
bom.getRange('C:C').format.columnWidth = 29;
bom.getRange('D:D').format.columnWidth = 43;
bom.getRange('E:E').format.columnWidth = 43;
bom.getRange('F:F').format.columnWidth = 47;
bom.getRange('G:G').format.columnWidth = 25;
bom.getRange('H:H').format.columnWidth = 56;
bom.freezePanes.freezeRows(4);
bom.freezePanes.freezeColumns(2);

// Put a real product or illustrative reference image in each row.
for (let i = 0; i < items.length; i++) {
  const file = path.join(assetDir, items[i][5]);
  const ext = path.extname(file).toLowerCase();
  const mime = ext === '.png' ? 'image/png' : 'image/jpeg';
  const data = (await fs.readFile(file)).toString('base64');
  bom.images.add({ dataUrl: `data:${mime};base64,${data}`, anchor: { from: { row: 4 + i, col: 0 }, extent: { widthPx: 68, heightPx: 64 } } });
}

// Wiring, assembly and safety table.
wire.getRange('A4:E4').values = [['الخطوة','الموصل/القطعة','التوصيل الصحيح','تنفيذ/اتجاه','تنبيه']];
wire.getRange('A4:E4').format = { fill: blue, font: { name: 'Aptos', size: 11, bold: true, color: '#FFFFFF' }, horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#A8B8C8' } };
wire.getRange('A4:E4').format.rowHeight = 38;
wire.getRange(`A5:E${4 + wiring.length}`).values = wiring;
wire.getRange(`A5:E${4 + wiring.length}`).format = { font: { name: 'Aptos', size: 11, color: text }, verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#D5DEE7' } };
wire.getRange(`A5:E${4 + wiring.length}`).format.rowHeight = 68;
wire.getRange('A:A').format.columnWidth = 20;
wire.getRange('B:B').format.columnWidth = 30;
wire.getRange('C:C').format.columnWidth = 56;
wire.getRange('D:D').format.columnWidth = 61;
wire.getRange('E:E').format.columnWidth = 54;
wire.freezePanes.freezeRows(4);
wire.getRange('A15:E16').format.fill = amber;
wire.getRange('A14:E14').format.fill = green;

// Source and verification log.
src.getRange('A4:D4').values = [['المصدر','الرابط','إيه اللي اتراجع منه','ملاحظة/حدود']];
src.getRange('A4:D4').format = { fill: blue, font: { name: 'Aptos', size: 11, bold: true, color: '#FFFFFF' }, horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#A8B8C8' } };
src.getRange('A4:D4').format.rowHeight = 35;
src.getRange(`A5:D${4 + sources.length}`).values = sources;
src.getRange(`A5:D${4 + sources.length}`).format = { font: { name: 'Aptos', size: 10, color: text }, verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#D5DEE7' } };
src.getRange(`A5:D${4 + sources.length}`).format.rowHeight = 66;
src.getRange('A:A').format.columnWidth = 31;
src.getRange('B:B').format.columnWidth = 64;
src.getRange('C:C').format.columnWidth = 64;
src.getRange('D:D').format.columnWidth = 68;
src.freezePanes.freezeRows(4);
const start = sources.length + 7;
src.getRange(`A${start}:D${start}`).values = [['فحوص R9','النتيجة','','حدود عملية']];
src.getRange(`A${start}:D${start}`).format = { fill: navy, font: { name: 'Aptos', size: 12, bold: true, color: '#FFFFFF' }, verticalAlignment: 'center', wrapText: true };
const checks = [
  ['KiCad DRC', '0 مخالفات / 0 pads غير متصلة / 0 أخطاء footprints', '', 'فحص CAD فقط.'],
  ['KiCad ERC', '0 أخطاء / 0 تحذيرات', '', 'فحص التوصيل المنطقي فقط.'],
  ['تدقيق المسارات', '70 B.Cu + مسار F.Cu واحد؛ عرض المسارات ≥1.00mm؛ خلوص ≥1.00mm', '', 'التحقق من ملفات اللوحة الحالية.'],
  ['الحفر والماسك', '63 حفرة NPTH؛ 59 موضعًا كهربائيًا مكشوفًا بالماسك على F/B', '', 'اختبار محاذاة مراكز ملفات Gerber/Drill.'],
  ['التجميع', 'وصلتا سلك يدويتان إلزاميتان بين الوجهين؛ أرجل القطع تلحم من أسفل', '', 'اشترط موافقة المصنع على عملية اللحام قبل الطلب.'],
  ['اختبار الواقع', 'لم تُصنع أو تُشغّل لوحة فعلية', '', 'لا يمكن تأكيد التشغيل الفعلي أو fit للقطع قبل عينة مركبة.'],
];
src.getRange(`A${start + 1}:D${start + checks.length}`).values = checks;
src.getRange(`A${start + 1}:D${start + checks.length}`).format = { font: { name: 'Aptos', size: 10, color: text }, verticalAlignment: 'center', wrapText: true, borders: { preset: 'outside', style: 'thin', color: '#D5DEE7' } };
src.getRange(`A${start + 1}:D${start + checks.length}`).format.rowHeight = 48;
src.getRange(`A${start + 5}:D${start + 6}`).format.fill = amber;

wb.recalculate();
const checkBom = await wb.inspect({ kind: 'table', range: `المكونات والشراء!A4:H${4 + items.length}`, include: 'values', tableMaxRows: 30, tableMaxCols: 8, summary: 'BOM content check' });
const checkWire = await wb.inspect({ kind: 'table', range: `التوصيلات والتجميع!A4:E${4 + wiring.length}`, include: 'values', tableMaxRows: 20, tableMaxCols: 5, summary: 'Wiring content check' });
await fs.writeFile(path.join(outDir, 'bom_inspection.ndjson'), checkBom.ndjson, 'utf8');
await fs.writeFile(path.join(outDir, 'wiring_inspection.ndjson'), checkWire.ndjson, 'utf8');

const preview1 = await wb.render({ sheetName: 'المكونات والشراء', range: 'A1:H15', format: 'png', scale: 1.2 });
const preview2 = await wb.render({ sheetName: 'التوصيلات والتجميع', range: 'A1:E16', format: 'png', scale: 1.2 });
const preview3 = await wb.render({ sheetName: 'المراجع والفحص', range: 'A1:D26', format: 'png', scale: 0.85 });
const preview4 = await wb.render({ sheetName: 'المكونات والشراء', range: `A15:H${4 + items.length}`, format: 'png', scale: 1.0 });
await fs.writeFile(path.join(outDir, 'preview_bom.png'), new Uint8Array(await preview1.arrayBuffer()));
await fs.writeFile(path.join(outDir, 'preview_wiring.png'), new Uint8Array(await preview2.arrayBuffer()));
await fs.writeFile(path.join(outDir, 'preview_sources.png'), new Uint8Array(await preview3.arrayBuffer()));
await fs.writeFile(path.join(outDir, 'preview_bom_2.png'), new Uint8Array(await preview4.arrayBuffer()));
const xlsx = await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(xlsxPath);
nodeRepl.write(JSON.stringify({ xlsxPath, rows: items.length, sources: sources.length, wiring: wiring.length, preview1: path.join(outDir,'preview_bom.png'), preview2: path.join(outDir,'preview_wiring.png'), preview3: path.join(outDir,'preview_sources.png'), preview4: path.join(outDir,'preview_bom_2.png') }));
