# SPDX-License-Identifier: MIT
"""Original Type3 absent-resource fallback with authored opaque gray image."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r,c):return dict(rect=r,rgb=c)
# Image stream order is top row first; geometry below is independently listed bottom row first.
cells=[(0,0,white),(1,0,black),(2,0,white),(0,1,black),(1,1,white),(2,1,black)]
for panel,label in enumerate(['subject','owned','image','flat']):
 x=panel*96
 if label in ['subject','owned']:content.append(f'BT /'+('PageFont' if label=='subject' else 'OwnedFont')+f' 40 Tf 1 0 0 1 {x+24} 48 Tm (A) Tj ET')
 elif label=='image':content.append(f'q 24 0 0 16 {x+24} 48 cm /Tile Do Q')
 else:content += [('0 g ' if color==black else '1 g ')+f'{x+24+ix*8} {48+iy*8} 8 8 re f' for ix,iy,color in cells]
 for i,(ix,iy,color) in enumerate(cells):add(f'{label}/cell{i}',[x+26+ix*8,50+iy*8,4,4],color)
 for n,r in [('left',[x+20,50,2,12]),('right',[x+50,50,4,12]),('below',[x+26,42,20,4]),('above',[x+26,66,20,4])]:add(f'{label}/outside-{n}',r,white)
content.append('0 g 368 96 8 8 re f');add('page/orientation',[370,98,4,4],black);add('page/bottom-left',[2,2,8,8],white);add('page/top-left',[2,100,8,8],white)
correct=[shape([24+ix*8,48+iy*8,8,8],color) for ix,iy,color in cells]
models={'literal-correct':correct,'absent-font-resources-treated-as-empty':[],'ignore-source-white-cells':[shape([24,48,24,16],black)],'invert-image-row-origin':[shape([24+ix*8,48+(1-iy)*8,8,8],color) for ix,iy,color in cells]}
font='/Type /Font /Subtype /Type3 /FontBBox [0 0 600 400] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /originalTileGlyph 7 0 R >> /Encoding << /Type /Encoding /Differences [65 /originalTileGlyph] >> /FirstChar 65 /LastChar 65 /Widths 9 0 R'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 112] /Resources << /Font << /PageFont 5 0 R /OwnedFont 6 0 R >> /XObject << /Tile 8 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< '+font+' >>','<< '+font+' /Resources << /XObject << /Tile 8 0 R >> >> >>',stream('800 0 d0\nq 600 0 0 400 0 0 cm /Tile Do Q'),stream(bytes([0,255,0,255,0,255]),'/Type /XObject /Subtype /Image /Width 3 /Height 2 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false'),'[800]']
finish(dict(id=C['slug'],title='Type3 page resource fallback',**{'class':C['cls']},method=C['method'],comment='9.6.5/Table112: absent font Resources resolves glyph image from page.',section=C['section']),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],subject_font_resources='omitted, as expressly allowed by Table112',page_binding=dict(category='XObject',name='Tile',object=8),charproc=dict(first_operator='800 0 d0',image_call='/Tile Do',bbox=[0,0,600,400]),widths=[800],font_matrix=[.001,0,0,.001,0,0],font_size=40,expected_image_rect=[24,48,24,16],image=dict(width=3,height=2,bpc=8,samples_top_first=[0,255,0,255,0,255],opaque=True),basis='The Resources entry is optional; absent font resources require named resources in a glyph description to be looked up on the page. A colored d0 glyph may paint this ordinary image; no d1 image restriction is used.',controls='Font-owned complete resource dictionary, direct page-image invocation, independently painted flat grid and exterior guards. Only the absent-font-resource fallback is new credit.',provenance='All glyph metrics, font dictionary, encoding, raster samples and geometry newly authored MIT; no external font/image asset or cache/reading-order claim.'))
