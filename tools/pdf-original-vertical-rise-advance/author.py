#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Original deterministic geometry. No renderer output informs these coordinates.
from author_support import *
font=(P/'original-font.ttf').read_bytes()
width,height=576,224
ys=[160,112,64,32];base=[152,112,72,32]
cells=[dict(name='subject',x=0,ys=ys),dict(name='explicit-horizontal',x=144,ys=ys),dict(name='flat',x=288,ys=ys),dict(name='zero-rise',x=432,ys=base)]
content=f'1 g 0 0 {width} {height} re f 0 g\n'
for cell in cells:
 content+=f'q 1 0 0 1 {cell["x"]} 0 cm\n'
 if cell['name']=='subject':content+='BT /FV 40 Tf 100 Tz 0 Tc 0 Tw 1 0 0 1 72 184 Tm 8 Ts <0001> Tj 0 Ts <0001> Tj -8 Ts <0001> Tj 0 Ts <0001> Tj ET\n'
 elif cell['name']=='zero-rise':content+='BT /FV 40 Tf 100 Tz 0 Tc 0 Tw 0 Ts 1 0 0 1 72 184 Tm <0001000100010001> Tj ET\n'
 elif cell['name']=='flat':content+=''.join(f'60 {y} 8 12 re f\n' for y in cell['ys'])
 else:content+='BT /FH 40 Tf 100 Tz 0 Tc 0 Tw 0 Ts '+''.join(f'1 0 0 1 60 {y} Tm <0001> Tj ' for y in cell['ys'])+'ET\n'
 content+='Q\n'
content+='0 g 560 208 6 6 re f\n'
regions=[]
def add(name,rect,black=False,dx=0):
 x,y,w,h=rect;regions.append(dict(id=name,rect=[x+dx,y,w,h],rgb=[0 if black else 255]*3))
for cell in cells:
 for i,y in enumerate(cell['ys']):
  for name,r,b in [('core',[62,y+4,4,4],True),('above',[62,y+14,4,2],False),('below',[62,y-4,4,2],False),('left',[54,y+2,4,8],False),('right',[70,y+2,4,8],False)]:add(f'{cell["name"]}/glyph-{i}/{name}',r,b,cell['x'])
 for name,r in [('left-paper',[24,16,8,180]),('right-paper',[96,16,8,180]),('above-paper',[56,192,24,8]),('below-paper',[56,4,24,8])]:add(cell['name']+'/'+name,r,dx=cell['x'])
for name,r in [('top',[8,208,544,8]),('bottom',[8,4,544,8]),('left',[2,16,4,188]),('right',[570,16,4,188])]:add('page/'+name,r)
add('page/marker',[561,209,4,4],True)
oracle=dict(id='ISO-VERTICAL-RISE-ADVANCE-01',width=width,height=height,coordinate_system='PDF bottom-left x,y,width,height; exact opaque black/white interiors, minimum 2pt from glyph outline',contract='In vertical writing Ts changes painted y in text space and does not alter text-matrix advance; normal Tz100, zero Tc/Tw, no TJ.',math=dict(font_size=40,units_per_em=1000,vertical_advance=-40,position_vector_shift=[-12,-32],text_matrix_origins_y=[184,144,104,64],rise=[8,0,-8,0],paint_x=60,paint_y=ys,paint_size=[8,12]),cells=cells,regions=regions)
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /Font << /FV 5 0 R /FH 6 0 R >> >> /Contents 4 0 R >>',stream(content),'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-V /DescendantFonts [7 0 R] >>','<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [7 0 R] >>','<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 8 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] /DW2 [800 -1000] >>','<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 9 0 R >>',stream(font,f'/Length1 {len(font)}')]
rect=lambda xx,yy:[[x,y,8,12] for x,y in zip(xx,yy)]
models={'literal-correct':rect([60]*4,ys),'ignore-rise':rect([60]*4,base),'reverse-rise':rect([60]*4,[144,112,80,32]),'rise-leaks-into-advance':rect([60]*4,[160,120,72,32]),'rise-on-x':rect([68,60,52,60],base)}
finish(dict(title='vertical rise without advance change',id='vertical-rise-advance',**{'class':'VerticalRiseAdvanceTests'},method='VerticalRiseDoesNotChangeTextAdvance',comment='9.3.7/9.4.4: vertical text rise changes paint, not advance.',section='9.3.7'),objs,oracle,models)
