from pathlib import Path
import re, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
net=ET.parse(root/'verification_R9'/'schematic_netlist_R9.xml').getroot()
byref={}
for n in net.findall('./nets/net'):
    code=n.get('code'); name=n.get('name')
    for node in n.findall('node'):
        byref.setdefault(node.get('ref'),[]).append((node.get('pin'),name))
lines=['R9 schematic netlist pin map (KiCad XML export)']
for ref in sorted(byref):
    pins=', '.join(f'{pin}:{name}' for pin,name in sorted(byref[ref]))
    lines.append(f'{ref}: {pins}')
board=(root/'ClimaSmart_ESP32_RevA.kicad_pcb').read_text(encoding='utf-8')
segpat=re.compile(r'\(segment\s*\n(.*?)\n\s*\)',re.S)
segments=[]
for m in segpat.finditer(board):
    b=m.group(1)
    layer=re.search(r'\(layer "([^"]+)"\)',b)
    if not layer: continue
    if layer.group(1)=='F.Cu':
        start=re.search(r'\(start ([^ ]+) ([^)]+)\)',b).groups()
        end=re.search(r'\(end ([^ ]+) ([^)]+)\)',b).groups()
        n=re.search(r'\(net "([^"]+)"\)',b)
        segments.append((start,end,n.group(1) if n else '?'))
via_pat=re.compile(r'\(via\s*\n(.*?)\n\s*\)',re.S)
vias=[]
for m in via_pat.finditer(board):
    b=m.group(1)
    at=re.search(r'\(at ([^ ]+) ([^)]+)\)',b).groups()
    n=re.search(r'\(net "([^"]+)"\)',b)
    vias.append((at,n.group(1) if n else '?'))
lines += ['', f'F.Cu track segments: {segments}', f'Via locations/nets: {vias}']
(root/'verification_R9'/'netlist_connections_R9.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('\n'.join(lines))
