# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""One legal text object across three Contents pieces, with literal position controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255]
literal=[(24,88),(60,88),(36,48),(72,48)]
# Independently enumerated flat geometry; no renderer or parsed text supplies the oracle.
def ink(origins):
 return [dict(rect=[x,y,24,8],rgb=black) for x,y in origins]+[dict(rect=[x,y+8,8,24],rgb=black) for x,y in origins]
all_model=[];regions=[]
for name,dx in [('subject',0),('unsplit-control',176),('explicit-position-control',352),('flat-control',528)]:
 positions=[(x+dx,y) for x,y in literal];all_model.extend(ink(positions))
 for i,(x,y) in enumerate(positions):
  for n,rect,rgb in [('foot',[x+10,y+2,12,4],black),('stem',[x+2,y+12,4,16],black),('gap',[x+12,y+12,8,16],white),('above',[x+2,y+36,20,4],white),('left',[x-6,y+4,4,24],white)]:
   regions.append(dict(id=f'{name}/glyph{i+1}/{n}',rect=rect,rgb=rgb))
 regions.append(dict(id=name+'/right-unused',rect=[dx+112,50,48,24],rgb=white))
all_model.append(dict(rect=[752,128,8,8],rgb=black))
for n,rect,rgb in [('orientation',[754,130,4,4],black),('upper-paper',[8,132,720,4],white),('lower-paper',[8,8,720,8],white),('left-paper',[2,40,4,80],white)]:
 regions.append(dict(id='page/'+n,rect=rect,rgb=rgb))
subject=['0 g BT /F0 32 Tf 4 Tc 1 0 0 1 24 88 Tm (A) Tj','(A) Tj 12 -40 Td (A) Tj','(A) Tj ET']
single='0 g BT /F0 32 Tf 4 Tc 1 0 0 1 200 88 Tm (A) Tj (A) Tj 12 -40 Td (A) Tj (A) Tj ET'
positioned=['0 g BT /F0 32 Tf 0 Tc']+[f'1 0 0 1 {x+352} {y} Tm (A) Tj' for x,y in literal]+['ET']
flat=[]
for x,y in [(x+528,y) for x,y in literal]:flat.append(f'0 g {x} {y} 24 8 re f {x} {y+8} 8 24 re f')
controls='\n'.join([single]+positioned+flat+['0 g 752 128 8 8 re f'])
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /CropBox [0 0 {C["width"]} {C["height"]}] /Resources << /Font << /F0 8 0 R >> >> /Contents [4 0 R 5 0 R 6 0 R 7 0 R] >>']+[stream(s+'\n') for s in subject+[controls]]+['<< /Type /Font /Subtype /Type3 /Name /OriginalL /FontBBox [0 0 750 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /A 9 0 R >> /Encoding << /Type /Encoding /Differences [65 /A] >> /FirstChar 65 /LastChar 65 /Widths [1000] /Resources << >> >>',stream('1000 0 0 0 750 1000 d1 0 0 750 250 re f 0 250 250 750 re f\n')]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='7.7.3.3/Table30 and9.4: open text object, text matrix and line matrix span Contents streams.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),{'literal-correct':ink(literal),'reset-current-matrix-at-stream-boundary':ink([(24,88),(0,0),(36,48),(0,0)]),'reset-line-matrix-at-stream-boundary':ink([(24,88),(60,88),(12,-40),(48,-40)]),'discard-open-text-object-at-boundary':ink([(24,88)]),'Td-from-advanced-text-matrix':ink([(24,88),(60,88),(108,48),(144,48)])})
assert literal[1][0]==24+32+4 and literal[2]==(24+12,88-40) and literal[3][0]==36+32+4
dump(C['proof'],dict(license='MIT',clauses=['7.7.3.3/Table30 Contents','9.4.1','9.4.2','9.4.3','9.4.4','9.6.5'],Contents=[4,5,6,7],subject_stream_objects=[4,5,6],control_stream_object=7,subject_content=subject,split_rule='After complete Tj operator plus LF; one BT in object4 and its matching ET in object6; no split lexical token/string/array',font=dict(kind='independently authored geometric Type3',external_assets=0,glyph='A',width=1000,size=32,FontMatrix=[.001,0,0,.001,0,0],Tc=4,advance=36,foot=[0,0,24,8],upper_stem=[0,8,8,24]),literal_origins=literal,control_offsets=[176,352,528],minimum_probe_margin_points=2,scope='One text/line-matrix continuity integration assertion across legal stream boundaries. General Contents concatenation, basic Tj/Td, Type3 shape and decoder rules receive no added credit.'))
