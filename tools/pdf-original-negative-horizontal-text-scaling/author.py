# SPDX-License-Identifier: MIT
"""New asymmetric Type3 L glyph; signed horizontal scaling and literal flat controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;content=[];regions=[];model=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(origin,negative=True):
 return [shape([origin-6,48,6,24]),shape([origin-24,48,24,4])] if negative else [shape([origin,48,6,24]),shape([origin,48,24,4])]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
for panel,label in enumerate(['subject','positive-control','matrix-control','flat']):
 x=panel*160;negative=panel!=1;origins=[128,98] if negative else [32,62]
 if label=='flat':
  for a in origins:
   for r in glyph(x+a):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  tm=f'1 0 0 1 {x+128 if label=="subject" else x+32 if label=="positive-control" else x+128} 48 Tm'
  if label=='matrix-control':tm=f'-1 0 0 1 {x+128} 48 Tm'
  content.append(f'0 g BT /F0 32 Tf 4 Tc 0 Tw {-150 if label=="subject" else 150} Tz 0 Ts {tm} (AA) Tj ET')
 for i,a in enumerate(origins):
  model.extend(glyph(x+a,negative))
  probes=[('stem',[a-5 if negative else a+1,56,4,12],black),('foot',[a-20 if negative else a+10,49,10,2],black),('counter',[a-20 if negative else a+10,58,10,10],white)]
  for n,(xx,y,w,h),rgb in probes:add(label+f'/glyph-{i}/'+n,[x+xx,y,w,h],rgb)
 gap=[x+100,54,2,14] if negative else [x+57,54,3,14];add(label+'/inter-glyph-gap',gap,white)
 for n,r in [('left-paper',[x+12,44,8,32]),('right-paper',[x+140,44,8,32]),('above',[x+24,80,112,8]),('below',[x+24,32,112,8])]:add(label+'/'+n,r,white)
content.append('0 g 624 112 8 8 re f');model.append(shape([624,112,8,8]));add('page/orientation',[626,114,4,4],black)
font='<< /Type /Font /Subtype /Type3 /Name /OriginalAsymmetricL /FontBBox [0 0 500 750] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /OriginalL 6 0 R /.notdef 7 0 R >> /Encoding << /Type /Encoding /Differences [65 /OriginalL] >> /FirstChar 65 /LastChar 65 /Widths [500] /Resources << >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 128] /Resources << /Font << /F0 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font,stream('500 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('500 0 0 0 0 0 d1\n')]
correct=glyph(128)+glyph(98)
models={'literal-correct':correct,'take-absolute-Tz':glyph(128,False)+glyph(158,False),'reverse-advance-without-mirroring-glyph':glyph(128,False)+glyph(98,False),'mirror-glyph-with-positive-advance':glyph(128)+glyph(158),'leave-character-spacing-positive-and-unscaled':glyph(128)+glyph(108)}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.3.4/9.4.4: negative horizontal scaling reflects glyphs and reverses spaced advance.',section=C['section'],all_probe_model=model),objects,dict(width=640,height=128,regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],glyph=dict(original_geometry=[[0,0,125,750],[0,0,500,125]],bbox=[0,0,500,750],width=500,font_matrix=[.001,0,0,.001,0,0],size=32,character_spacing=4),scaling=dict(negative_Tz=-150,Th=-1.5,glyph_width_before_scaling=16,advance='(0.5*32+4)*(-1.5)=-30',origins=[128,98],stem_width=6,foot_width=24,height=24),positive_control=dict(Tz=150,origins=[32,62],advance=30),matrix_control='Positive Tz150 with text matrix[-1 0 0 1 448 48] gives the same reflected shape and negative displacement; its original coordinates are calculated independently.',flat_control='Independent filled rectangle unions at device origins608 and578, each stem[origin-6,48,6,24] and foot[origin-24,48,24,4].',legality='Table105 sets Th=scale/100, with scale a number. 9.4.4 gives signed Trm horizontal entry Tfs*Th and tx=(w0*Tfs+Tc+Tw)*Th. Type3 in this ordinary non-Tagged PDF needs no FontDescriptor; all required entries and explicit Resources are supplied. d1 is first in each CharProc and widths/BBox match original glyph.',scope='Signed horizontal glyph geometry and first-to-second spaced displacement only; no additional positive scaling, generic reflection, font-resource, extraction, vertical-scale or historical-hold credit.'))
