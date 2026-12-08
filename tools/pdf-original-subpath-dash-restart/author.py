# SPDX-License-Identifier: MIT
"""Original ordinary dash-restart witness; all lengths and controls authored here."""
from pathlib import Path
import json
from author_support import stream,finish,dump
P=Path(__file__).resolve().parent;c=json.loads((P/'config.json').read_text())
# Literal intervals derived on paper for [10 6] phase 3 and lengths 23,37,41.
lengths=[23,37,41];ys=[108,72,36]
correct=[[[0,7],[13,23]],[[0,7],[13,23],[29,37]],[[0,7],[13,23],[29,39]]]
# Valid explicit phase variants simulate carrying consumed length across subpaths.
carry=[[[0,7],[13,23]],[[6,16],[22,32]],[[1,11],[17,27],[33,41]]]
ignore=[[[0,10],[16,23]],[[0,10],[16,26],[32,37]],[[0,10],[16,26],[32,41]]]
black=[0,0,0];white=[255,255,255];panels=[('subject',16,correct),('separate-strokes',112,correct),('flat-control',208,correct),('carried-phase-negative',304,carry)]
content=['0 G 0 g 8 w 0 J [10 6] 3 d']
# One painting operation with three disjoint ordinary open horizontal subpaths.
content.append(' '.join(f'16 {y} m {16+n} {y} l' for y,n in zip(ys,lengths))+' S')
# Independent per-stroke path construction: the dash phase restarts per stroke.
for y,n in zip(ys,lengths):content.append(f'112 {y} m {112+n} {y} l S')
# Independent flat path controls use no stroke and no dash operator.
for y,runs in zip(ys,correct):
 for a,b in runs:content.append(f'{208+a} {y-4} {b-a} 8 re f')
# Ordinary explicit phases 3,10,15, never hidden mutation of the subject.
for y,n,phase in zip(ys,lengths,[3,10,15]):content.append(f'[10 6] {phase} d 304 {y} m {304+n} {y} l S')
model=[];regions=[]
for name,x,rows in panels:
 for i,(y,n,runs) in enumerate(zip(ys,lengths,rows)):
  for a,b in runs:model.append(dict(rect=[x+a,y-4,b-a,8],rgb=black))
  # Probe only interval interiors, at least two points from every dash endpoint.
  edges=sorted(set([0,n]+[v for pair in runs for v in pair]))
  for a,b in zip(edges,edges[1:]):
   if b-a<5:continue
   mid=(a+b)/2;paint=any(l<=mid<r for l,r in runs)
   regions.append(dict(id=f'{name}/row{i}/interval-{a}-{b}',rect=[x+a+2,y-2,b-a-4,4],rgb=black if paint else white))
  regions.append(dict(id=f'{name}/row{i}/right-exterior',rect=[x+n+3,y-2,4,4],rgb=white))
  regions.append(dict(id=f'{name}/row{i}/above-stroke',rect=[x+2,y+7,32,3],rgb=white))
def subject_model(rows):return [dict(rect=[16+a,y-4,b-a,8],rgb=black) for y,runs in zip(ys,rows) for a,b in runs]
proof=dict(standard='ISO 32000-1:2008 8.4.3.6 last paragraph; 8.4.3.3 butt caps; 8.5.2.1 m/l; 8.5.3.1 S',dash_array=[10,6],dash_phase=3,period=16,lengths=lengths,subject_literal_intervals=correct,carried_negative_explicit_phases=[3,10,15],carried_negative_intervals=carry,ignored_phase_intervals=ignore,flat_controls='Directly filled 8-point-high rectangles, no stroke/dash semantics',minimum_probe_edge_distance_points=2,ordinary_valid_inputs=True,upstream_equivalence=False,backlog_slice='ISO-GEOMETRY-DASH-02')
dump(c['proof'],proof)
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /Resources << >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n')]
cfg=dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],section=c['section'],comment='8.4.3.6: each open subpath restarts the dash array and reapplies the original phase.',all_probe_model=model)
finish(cfg,objects,dict(width=c['width'],height=c['height'],regions=regions),{'literal-correct':subject_model(correct),'carry-phase-across-subpaths':subject_model(carry),'ignore-nonzero-phase':subject_model(ignore)})
