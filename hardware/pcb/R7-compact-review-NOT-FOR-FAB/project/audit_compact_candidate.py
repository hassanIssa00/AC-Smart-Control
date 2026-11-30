from pathlib import Path
import pcbnew, json
root=Path(__file__).resolve().parent
b=pcbnew.LoadBoard(str(root/'ClimaSmart_ESP32_RevA.kicad_pcb'))
mm=pcbnew.ToMM
edges=[d for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts and hasattr(d,'GetStart')]
pts=[p for d in edges for p in (d.GetStart(),d.GetEnd())]
xs=[mm(p.x) for p in pts]; ys=[mm(p.y) for p in pts]
tracks=list(b.GetTracks()); vias=[t for t in tracks if isinstance(t,pcbnew.PCB_VIA)]; seg=[t for t in tracks if not isinstance(t,pcbnew.PCB_VIA)]
widths=[mm(t.GetWidth()) for t in seg]
settings=b.GetDesignSettings()
drilled=[pad for f in b.GetFootprints() for pad in f.Pads() if pad.GetDrillSize().x or pad.GetDrillSize().y]
holes={f.GetReference():(mm(f.GetPosition().x),mm(f.GetPosition().y)) for f in b.GetFootprints() if f.GetReference() in ('H1','H2','H3','H4')}
checks={
 'outline_is_99x82':abs((max(xs)-min(xs))-99)<1e-6 and abs((max(ys)-min(ys))-82)<1e-6,
 'all_segments_on_B_Cu':all(t.GetLayer()==pcbnew.B_Cu for t in seg),
 'all_segments_at_least_1mm':min(widths)>=1-1e-6,
 'no_vias':len(vias)==0,
 'board_clearance_rule_at_least_1mm':mm(settings.m_MinClearance)>=1-1e-6,
 'mount_holes_symmetric':holes=={'H1':(4.5,4.5),'H2':(94.5,4.5),'H3':(4.5,77.5),'H4':(94.5,77.5)},
 '61_drilled_pads':len(drilled)==61,
 'false_stitch_silkscreen_removed':not any(isinstance(d,pcbnew.PCB_TEXT) and 'NPTH STITCH' in d.GetText() for d in b.GetDrawings()),
}
out=root/'candidate_layout_audit.txt'
out.write_text('Compact R7 review candidate layout audit\nBoard: %.3f x %.3f mm\nTrack segments: %d; minimum width: %.3f mm\nVias: %d\nClearance rule: %.3f mm\nDrilled pads: %d\nMount holes: %s\n'%(max(xs)-min(xs),max(ys)-min(ys),len(seg),min(widths),len(vias),mm(settings.m_MinClearance),len(drilled),holes)+'\n'.join(('PASS ' if ok else 'FAIL ')+name for name,ok in checks.items())+'\n')
print(out.read_text())
