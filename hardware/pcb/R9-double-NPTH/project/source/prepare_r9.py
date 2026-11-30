from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def block_end(text, start):
    depth = 0
    quoted = False
    escaped = False
    for i in range(start, len(text)):
        c = text[i]
        if quoted:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == '"':
                quoted = False
            continue
        if c == '"':
            quoted = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError(f"unbalanced s-expression at {start}")

def patch_footprints(text, ref_is_led=False):
    parts = []
    cursor = 0
    changed = 0
    while True:
        start = text.find('(footprint ', cursor)
        if start < 0:
            parts.append(text[cursor:])
            break
        end = block_end(text, start)
        fp = text[start:end]
        ref = (re.search(r'\(property "Reference" "([^"]+)"', fp) or [None, ""])[1]
        if (ref_is_led and not ref_is_led) or (ref and ref != 'LED1'):
            parts.append(text[cursor:end])
            cursor = end
            continue
        i = 0
        new_parts = []
        pad_cursor = 0
        fp_changed = 0
        while True:
            pstart = fp.find('(pad ', pad_cursor)
            if pstart < 0:
                new_parts.append(fp[pad_cursor:])
                break
            pend = block_end(fp, pstart)
            pad = fp[pstart:pend]
            if 'thru_hole' in pad and re.search(r'\(drill\s+0\.9\)', pad):
                if re.search(r'\(size\s+1\.48\s+1\.48\)', pad):
                    pad = re.sub(r'\(size\s+1\.48\s+1\.48\)', '(size 1.5 1.5)', pad, count=1)
                    fp_changed += 1
            new_parts.append(fp[pad_cursor:pstart])
            new_parts.append(pad)
            pad_cursor = pend
        if fp_changed:
            fp = ''.join(new_parts)
            changed += fp_changed
        parts.append(text[cursor:start])
        parts.append(fp)
        cursor = end
    return ''.join(parts), changed

board = ROOT / 'ClimaSmart_ESP32_RevA.kicad_pcb'
text = board.read_text(encoding='utf-8')
new_text, changed = patch_footprints(text)
if changed != 2:
    raise SystemExit(f'Expected 2 LED footprint pads in board, changed {changed}')
board.write_text(new_text, encoding='utf-8')

lib = ROOT / 'ClimaSmart_BoardParts.pretty' / 'LED1.kicad_mod'
lib_text = lib.read_text(encoding='utf-8')
# Library footprint stores the reference as a variable, so patch its two through-hole pads directly.
count = 0
parts = []
cursor = 0
while True:
    start = lib_text.find('(pad ', cursor)
    if start < 0:
        parts.append(lib_text[cursor:])
        break
    end = block_end(lib_text, start)
    pad = lib_text[start:end]
    if 'thru_hole' in pad and re.search(r'\(drill\s+0\.9\)', pad) and re.search(r'\(size\s+1\.48\s+1\.48\)', pad):
        pad = re.sub(r'\(size\s+1\.48\s+1\.48\)', '(size 1.5 1.5)', pad, count=1)
        count += 1
    parts.append(lib_text[cursor:start])
    parts.append(pad)
    cursor = end
if count != 2:
    raise SystemExit(f'Expected 2 LED library pads, changed {count}')
lib.write_text(''.join(parts), encoding='utf-8')
print('PASS: LED1 through-hole pads changed from 1.48 mm to 1.50 mm; 0.90 mm drills retained.')
