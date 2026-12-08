# SPDX-License-Identifier: MIT
"""Original ordinary page-only ExtGState D replacement witness."""
from pathlib import Path
import json
from author_support import stream,finish,dump
P=Path(__file__).resolve().parent;c=json.loads((P/'config.json').read_text())
ys=[104,68,32];length=61
phase3=[[0,7],[13,23],[29,39],[45,55]];solid=[[0,61]];old=[[0,18],[24,42],[48,61]];phase0=[[0,10],[16,26],[32,42],[48,58]]
correct=[phase3,solid,phase3];retained=[old,old,old];black=[0,0,0];white=[255,255,255]
content=['0 G 0 g 0 J 2 w [18 6] 0 d /Dash gs /Width gs','16 104 m 77 104 l S','/Solid gs 16 68 m 77 68 l S','/Dash gs 16 32 m 77 32 l S']
# Each direct control starts a new ordinary stroke with explicit d operands.
for y,d in zip(ys,['[10 6] 3','[] 0','[10 6] 3']):content.append(f'8 w {d} d 144 {y} m 205 {y} l S')
# Independent filled rectangles have no dash or stroke operations.
for y,runs in zip(ys,correct):
 for a,b in runs:content.append(f'{272+a} {y-4} {b-a} 8 re f')
# Valid negative control deliberately keeps the old positive dash pattern.
for y in ys:content.append(f'8 w [18 6] 0 d 400 {y} m 461 {y} l S')
models=[];regions=[]
for name,x,rows in [('subject',16,correct),('direct-d-control',144,correct),('flat-control',272,correct),('retained-old-pattern-negative',400,retained)]:
 for i,(y,runs) in enumerate(zip(ys,rows)):
  for a,b in runs:models.append(dict(rect=[x+a,y-4,b-a,8],rgb=black))
  edges=sorted(set([0,length]+[v for pair in runs for v in pair]))
  for a,b in zip(edges,edges[1:]):
   if b-a<5:continue
   rgb=black if any(l<=(a+b)/2<r for l,r in runs) else white
   regions.append(dict(id=f'{name}/row{i}/interval-{a}-{b}',rect=[x+a+2,y-2,b-a-4,4],rgb=rgb))
  regions.append(dict(id=f'{name}/row{i}/above-stroke',rect=[x+2,y+7,48,3],rgb=white))
  regions.append(dict(id=f'{name}/row{i}/right-exterior',rect=[x+length+3,y-2,4,4],rgb=white))
def subject(rows):return [dict(rect=[16+a,y-4,b-a,8],rgb=black) for y,runs in zip(ys,rows) for a,b in runs]
proof=dict(clauses=['8.4.5 Table58 D and cumulative gs','8.4.3.6','8.4.3.3 butt caps'],initial_d=dict(array=[18,6],phase=0),dash_dictionary=dict(D=[[10,6],3]),width_only_dictionary=dict(LW=8),solid_dictionary=dict(D=[[],0]),operations=['initial d','Dash gs','Width gs omits D','stroke','Solid gs replaces D with empty array/zero','stroke','Dash gs reapplies both D elements','stroke'],literal_correct_intervals=correct,valid_old_pattern_negative=retained,wrong_phase_only_intervals=[phase0,solid,phase0],wrong_empty_array_ignored_intervals=[phase3,phase3,phase3],minimum_interval_probe_distance_points=2,flat_controls='Independently filled8-point-high rectangles; separate direct d controls',scope='Page-only ExtGState.D replacement, empty-array reset and preservation under unrelated LW. Basic dash, subpath reset, Form-resource lookup and generic sparse-state rules receive no duplicate credit.',upstream_equivalence=False)
dump(c['proof'],proof)
res='/ExtGState << /Dash << /D [[10 6] 3] >> /Solid << /D [[] 0] >> /Width << /LW 8 >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /Resources << {res} >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n')]
cfg=dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],section=c['section'],comment='8.4.5/Table58 D: gs replaces dash array/phase, empty array restores solid, omitted D preserves it.',all_probe_model=models)
finish(cfg,objects,dict(width=c['width'],height=c['height'],regions=regions),{'literal-correct':subject(correct),'ignore-D-dictionary':subject(retained),'replace-array-but-ignore-phase':subject([phase0,solid,phase0]),'ignore-empty-D-array':subject([phase3,phase3,phase3])})
