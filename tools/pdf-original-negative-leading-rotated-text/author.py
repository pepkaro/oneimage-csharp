# SPDX-License-Identifier: MIT
"""Owned original L glyph; signed leading in a quarter-turned text frame."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(x,y):return [shape([x-24,y,24,4]),shape([x-4,y,4,16])]
for panel,label in enumerate(['subject','positive-control','explicit-position-control','flat']):
 dx=panel*256;origins=[(64,32),(104,32)] if label=='positive-control' else [(144,32),(104,32)]
 if label=='flat':
  for x,y in origins:
   for r in glyph(dx+x,y):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  leading=40 if label=='positive-control' else -40 if label=='subject' else 0;x0=origins[0][0]
  content.append(f'0 g BT /F0 32 Tf 0 Tc 0 Tw 100 Tz 0 Ts {leading} TL 0 1 -1 0 {dx+x0} 32 Tm (A) Tj')
  content.append((f'0 1 -1 0 {dx+104} 32 Tm' if label=='explicit-position-control' else 'T*')+' (A) Tj ET')
 for i,(x,y) in enumerate(origins):
  allmodel.extend(glyph(dx+x,y))
  for n,r,c in [('horizontal-arm',[dx+x-20,y+1,12,2],black),('vertical-arm',[dx+x-3,y+6,2,8],black),('counter',[dx+x-20,y+7,12,6],white)]:regions.append(dict(id=label+f'/glyph-{i}/'+n,rect=r,rgb=c))
 for n,r in [('absolute-leading-site',[dx+162,34,12,8]),('left-paper',[dx+16,24,8,40]),('right-paper',[dx+224,24,8,40]),('above',[dx+24,88,208,8]),('below',[dx+24,16,208,8])]:regions.append(dict(id=label+'/'+n,rect=r,rgb=white))
content.append('0 g 1008 112 8 8 re f');allmodel.append(shape([1008,112,8,8]));regions.append(dict(id='page/orientation',rect=[1010,114,4,4],rgb=black))
font='<< /Type /Font /Subtype /Type3 /Name /OriginalAsymmetricL /FontBBox [0 0 500 750] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /OriginalL 6 0 R /.notdef 7 0 R >> /Encoding << /Type /Encoding /Differences [65 /OriginalL] >> /FirstChar 65 /LastChar 65 /Widths [500] /Resources << >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1024 128] /Resources << /Font << /F0 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font,stream('500 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('500 0 0 0 0 0 d1\n')]
models={'literal-correct':glyph(144,32)+glyph(104,32),'take-absolute-leading':glyph(144,32)+glyph(184,32),'ignore-next-line-movement':glyph(144,32),'translate-current-text-matrix-instead-of-line-matrix':glyph(144,32)+glyph(104,48),'apply-leading-in-page-y-instead-of-text-space':glyph(144,32)+glyph(144,72)}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.3.5/9.4.2: negative leading reverses next-line movement in rotated text space.',section=C['section'],all_probe_model=allmodel),objects,dict(width=1024,height=128,regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],owned_font_reuse='Original MIT asymmetric L design from draft144; no external/system fonts and no new font-design credit.',glyph=dict(rectangles=[[0,0,125,750],[0,0,500,125]],bbox=[0,0,500,750],width=500,font_matrix=[.001,0,0,.001,0,0],size=32),subject=dict(TL=-40,text_matrix=[0,1,-1,0,144,32],first_origin=[144,32],first_Tj_advance=[0,16],next_line_text_displacement=[0,40],next_line_device_displacement=[-40,0],second_origin=[104,32]),positive_control=dict(TL=40,first_origin=[64,32],next_line_text_displacement=[0,-40],next_line_device_displacement=[40,0],second_origin=[104,32]),controls='Explicit Tm control directly positions origins144,32 and104,32 without T*. Flat control paints independently computed horizontal-arm[originX-24,originY,24,4] and vertical-arm[originX-4,originY,4,16] rectangles.',basis='Table105 defines TL as numeric leading in unscaled text space units. Table108 defines T* as0 -Tl Td. The signed displacement is transformed through the line matrix, not applied along page y. Tj advances current text matrix but not line matrix; T* returns to the new line origin.',legality='Only permitted text/color state, positioning and showing operators inside BT/ET; no q/Q/cm in text objects. Ordinary non-Tagged Type3 with exact d1 metrics and explicit resources.',scope='Only negative TL direction in an ordinary rotated text frame is new. Positive TL, generic rotated text, Tj/line-origin separation and owned font geometry receive no additional credit. All fixed cores are opaque interiors away from glyph edges.'))
