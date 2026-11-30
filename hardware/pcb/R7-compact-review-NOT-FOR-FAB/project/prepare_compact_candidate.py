from pathlib import Path
import pcbnew

root = Path(__file__).resolve().parent
source = root.parent / 'ClimaSmart_ESP32_RevA_R7_SINGLE' / 'ClimaSmart_ESP32_RevA.kicad_pcb'
out = root / 'ClimaSmart_ESP32_RevA.kicad_pcb'
board = pcbnew.LoadBoard(str(source))
IU = 1_000_000
mm = pcbnew.ToMM
vec = lambda x,y: pcbnew.VECTOR2I(round(x*IU),round(y*IU))
# Provisional, engineer-review dimensions. All electrical placements and routing are preserved.
new_edges = {
 (0.0,0.0,104.0,0.0):(0.0,0.0,99.0,0.0),
 (0.0,92.0,0.0,0.0):(0.0,82.0,0.0,0.0),
 (104.0,0.0,104.0,92.0):(99.0,0.0,99.0,82.0),
 (104.0,92.0,0.0,92.0):(99.0,82.0,0.0,82.0),
}
matched=set()
for item in board.GetDrawings():
 if item.GetLayer()!=pcbnew.Edge_Cuts or not hasattr(item,'GetStart'): continue
 a,z=item.GetStart(),item.GetEnd()
 key=tuple(round(mm(v),3) for v in (a.x,a.y,z.x,z.y))
 if key in new_edges:
  c=new_edges[key]; item.SetStart(vec(c[0],c[1])); item.SetEnd(vec(c[2],c[3])); matched.add(key)
if matched!=set(new_edges): raise RuntimeError(f'Outline mismatch: matched {matched}')
holes={'H1':(4.5,4.5),'H2':(94.5,4.5),'H3':(4.5,77.5),'H4':(94.5,77.5)}
for fp in board.GetFootprints():
 if fp.GetReference() in holes: fp.SetPosition(vec(*holes[fp.GetReference()]))
for item in list(board.GetDrawings()):
 if not isinstance(item,pcbnew.PCB_TEXT): continue
 t=item.GetText()
 if t=='104 x 92 mm': item.SetText('99 x 82 mm'); item.SetPosition(vec(68,76))
 elif 'NPTH STITCHES' in t: board.Remove(item)
 elif t.startswith('J2 IN GND 5V') or t.startswith('J3 DATA GND 3V3'):
  item.SetPosition(vec(70.5,mm(item.GetPosition().y)))
 elif t.startswith('J4 SIG GND 3V3'):
  item.SetPosition(vec(70.5,50.0))
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(str(out),board)
print(f'Wrote {out}; provisional 99 x 82 mm review candidate.')
