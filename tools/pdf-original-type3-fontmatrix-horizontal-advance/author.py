# SPDX-License-Identifier: MIT
"""New original MIT Type3 font, glyph and literal horizontal-origin oracle."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r,c):return dict(rect=r,rgb=c)
origins=[24,48,72]
for panel,label in enumerate(['subject','positioned','flat']):
 x=panel*144
 if label=='subject':content.append(f'0 g BT /F 40 Tf 1 0 0 1 {x+24} 48 Tm (AAA) Tj ET')
 elif label=='positioned':content.append('0 g BT /F 40 Tf '+' '.join(f'1 0 0 1 {x+ox} 48 Tm (A) Tj' for ox in origins)+' ET')
 else:content.append('0 g '+' '.join(f'{x+ox} 48 16 8 re f' for ox in origins))
 for i,ox in enumerate(origins):
  for n,r,c in [('ink',[x+ox+2,50,12,4],black),('gap-after',[x+ox+18,50,4,4],white),('below',[x+ox+2,42,12,4],white),('above',[x+ox+2,58,12,4],white)]:add(f'{label}/glyph{i}/{n}',r,c)
  if i:add(f'{label}/glyph{i}/forbidden-diagonal-origin',[x+ox+2,50+24*i,12,4],white)
 add(f'{label}/left-paper',[x+4,48,12,12],white);add(f'{label}/right-paper',[x+112,48,16,12],white)
content.append('0 g 416 128 8 8 re f');add('page/orientation',[418,130,4,4],black);add('page/bottom-left',[2,2,8,8],white);add('page/top-left',[2,132,8,8],white)
models={'literal-correct':[shape([ox,48,16,8],black) for ox in origins],'advance-with-full-fontmatrix-vector':[shape([ox,48+24*i,16,8],black) for i,ox in enumerate(origins)],'omit-glyph-advance':[shape([24,48,16,8],black)],'use-vector-length-for-advance':[shape([24+i*(24*2**.5),48,16,8],black) for i in range(3)]}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 144] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< /Type /Font /Subtype /Type3 /FontBBox [0 -200 300 100] /FontMatrix [.001 .001 -.001 .001 0 0] /CharProcs << /originalMarker 6 0 R >> /Encoding << /Type /Encoding /Differences [65 /originalMarker] >> /FirstChar 65 /LastChar 65 /Widths 7 0 R /Resources << >> >>',stream('600 0 0 -200 300 100 d1\n0 0 m 200 -200 l 300 -100 l 100 100 l h f'),'[600]']
finish(dict(id=C['slug'],title='Type3 FontMatrix horizontal advance',**{'class':C['cls']},method=C['method'],comment='9.6.5/Table112: rotated FontMatrix uses horizontal transformed width only.',section=C['section']),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],font_matrix=[.001,.001,-.001,.001,0,0],font_size=40,widths=[600],d1_width=[600,0],font_bbox=[0,-200,300,100],glyph_points=[[0,0],[200,-200],[300,-100],[100,100]],mapped_points_at_size40=[[0,0],[16,0],[16,8],[0,8]],expected_origins=[[24,48],[48,48],[72,48]],transformed_width_vector=[24,24],used_text_advance=[24,0],basis='Table112 states only the horizontal component of a rotated FontMatrix-transformed width is used. Glyph geometry uses the whole matrix. Tm is identity, Tc/Tw0, Tz100, no rise or alternate font.',controls='Explicit separate Tm positions use the same valid font; independent axis-aligned flat rectangles and forbidden diagonal-origin guards.',provenance='All font dictionary, polygonal glyph data, encoding and width data newly authored MIT. Accurate glyph and font BBoxes; consistent Widths and d1 metrics. No external font or extraction contract.'))
