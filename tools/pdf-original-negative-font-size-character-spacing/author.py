# SPDX-License-Identifier: MIT
"""Owned original L glyph reused; negative font-size versus unscaled spacing."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;regions=[];content=[];model=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(a,negative=True):return [shape([a-4,56,4,24]),shape([a-16,76,16,4])] if negative else [shape([a,48,4,24]),shape([a,48,16,4])]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
for panel,label in enumerate(['subject','positive-control','matrix-control','flat']):
 x=panel*160;negative=panel!=1;origins=[128,108] if negative else [32,44]
 if label=='flat':
  for a in origins:
   for r in glyph(x+a):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  size=-32 if label=='subject' else 32;tc=4 if label=='matrix-control' else -4
  tm=f'1 0 0 1 {x+128 if label=="subject" else x+32} {80 if label=="subject" else 48} Tm'
  if label=='matrix-control':tm=f'-1 0 0 -1 {x+128} 80 Tm'
  content.append(f'0 g BT /F0 {size} Tf {tc} Tc 0 Tw 100 Tz 0 Ts {tm} (AA) Tj ET')
 for i,a in enumerate(origins):
  model.extend(glyph(x+a,negative))
  if negative:probes=[('stem',[a-3,60,2,10],black),('foot',[a-14,77,10,2],black),('counter',[a-14,60,8,10],white)]
  else:probes=[('stem',[a+1,56,2,10],black),('foot',[a+2,49,8,2],black),('counter',[a+6,56,4,10],white)]
  for n,(xx,y,w,h),rgb in probes:add(label+f'/glyph-{i}/'+n,[x+xx,y,w,h],rgb)
 if negative:add(label+'/inter-glyph-gap',[x+110,58,2,14],white)
 for n,r in [('left-paper',[x+12,32,8,72]),('right-paper',[x+140,32,8,72]),('above',[x+24,112,112,8]),('below',[x+24,16,112,8])]:add(label+'/'+n,r,white)
content.append('0 g 624 112 8 8 re f');model.append(shape([624,112,8,8]));add('page/orientation',[626,114,4,4],black)
font='<< /Type /Font /Subtype /Type3 /Name /OriginalAsymmetricL /FontBBox [0 0 500 750] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /OriginalL 6 0 R /.notdef 7 0 R >> /Encoding << /Type /Encoding /Differences [65 /OriginalL] >> /FirstChar 65 /LastChar 65 /Widths [500] /Resources << >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 128] /Resources << /Font << /F0 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font,stream('500 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('500 0 0 0 0 0 d1\n')]
wrong_horizontal=[shape([124,80,4,24]),shape([112,80,16,4]),shape([104,80,4,24]),shape([92,80,16,4])]
models={'literal-correct':glyph(128)+glyph(108),'take-absolute-font-size':[shape([128,80,4,24]),shape([128,80,16,4]),shape([140,80,4,24]),shape([140,80,16,4])],'substitute-whole-text-matrix-reflection':glyph(128)+glyph(116),'drop-character-spacing':glyph(128)+glyph(112),'reflect-horizontal-axis-only':wrong_horizontal}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.3.1/9.3.2/9.4.4: signed font size scales glyphs while Tc stays unscaled.',section=C['section'],all_probe_model=model),objects,dict(width=640,height=128,regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],owned_font_reuse='Same independently authored MIT asymmetric L design as draft144, no external or system font assets; no new font-design credit.',glyph=dict(rectangles=[[0,0,125,750],[0,0,500,125]],bbox=[0,0,500,750],width=500,font_matrix=[.001,0,0,.001,0,0]),subject=dict(Tfs=-32,Tc=-4,Th=1,origin=[128,80],next_origin=[108,80],advance='0.5*(-32)+(-4)=-20',stem=[124,56,4,24],foot=[112,76,16,4]),positive_control=dict(Tfs=32,Tc=-4,origins=[[32,48],[44,48]],advance='0.5*32-4=12'),matrix_control='Tf32,Tc+4 with Tm[-1 0 0 -1 448 80] matches the subject in its panel: positive width16+Tc4 gives20, then reflected Tm gives-20. Keeping Tc-4 under the reflected Tm would incorrectly produce-12 and second origin116.',flat_control='Independent device-space rectangle unions at origins608 and588, baseline80, stem[origin-4,56,4,24] and foot[origin-16,76,16,4].',legality='Table105 size shall be a number representing a scale factor, not restricted positive. 9.4.4 scales both glyph axes with Tfs but adds Tc outside the width*Tfs term. Negative Tc is ordinary signed unscaled text-space spacing. Valid ordinary non-Tagged Type3 with explicit complete resources and exact d1 metrics.',scope='Font-size sign and separately unscaled Tc only; unlike draft144, Tz remains100 and the font-size sign affects both glyph axes. Generic negative Tz/Tm reflection and existing character-spacing basics get no additional credit.'))
