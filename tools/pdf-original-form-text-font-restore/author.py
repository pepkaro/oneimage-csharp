#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Original deterministic font state/geometry, independent of renderer results.
from author_support import *
font=(P/'original-font.ttf').read_bytes()
width,height=432,144
preview=[32,64,8,12];bar=[32,96,64,16];following=[32,32,8,12]
content=f'1 g 0 0 {width} {height} re f 0 g\n'
content+='q\nBT /FA 40 Tf 100 Tz 0 Tc 0 Tw 0 Ts 1 0 0 1 32 64 Tm <0001> Tj ET\n/F Do\nBT 1 0 0 1 32 32 Tm <0001> Tj ET\nQ\n'
content+='q 1 0 0 1 144 0 cm\nBT /FA 40 Tf 100 Tz 0 Tc 0 Tw 0 Ts 1 0 0 1 32 64 Tm <0001> Tj ET\nBT /FB 80 Tf 1 0 0 1 32 96 Tm <01> Tj ET\nBT /FA 40 Tf 1 0 0 1 32 32 Tm <0001> Tj ET\nQ\n'
content+='q 1 0 0 1 288 0 cm\n'+''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in [preview,bar,following])+'Q\n0 g 416 128 6 6 re f\n'
regions=[]
def add(name,r,black=False,dx=0):
 x,y,w,h=r;regions.append(dict(id=name,rect=[x+dx,y,w,h],rgb=[0 if black else 255]*3))
probes=[('following/core',[34,36,4,4],True),('following/upper',[34,48,4,4],False),('following/right',[44,34,8,4],False),('following/far-right',[72,36,8,4],False),('following/left',[24,34,4,8],False),('following/below',[34,24,4,4],False),('preview/core',[34,68,4,4],True),('preview/upper',[34,80,4,4],False),('preview/right',[44,66,8,4],False),('form-bar/core',[40,100,48,8],True),('form-bar/left',[24,100,4,8],False),('form-bar/right',[100,100,4,8],False),('form-bar/top',[40,116,48,4],False),('form-bar/bottom',[40,88,48,4],False),('left-paper',[8,16,8,108],False),('right-paper',[120,16,8,108],False)]
cells=[dict(name='subject',x=0),dict(name='explicit-selection',x=144),dict(name='flat',x=288)]
for c in cells:
 for name,r,b in probes:add(c['name']+'/'+name,r,b,c['x'])
for name,r in [('top',[8,128,400,8]),('bottom',[8,4,400,8]),('left',[2,16,4,108]),('right',[426,16,4,108])]:add('page/'+name,r)
add('page/marker',[417,129,4,4],True)
oracle=dict(id='ISO-FORM-TEXT-FONT-RESTORE-01',width=width,height=height,coordinate_system='PDF bottom-left x,y,width,height; exact opaque black/white interiors, minimum 2pt from glyph edges',contract='Ordinary Form invocation automatically saves/restores caller graphics state, including selected font and size. No caller q/Q between Form Do and following text. Both fonts have complete own resources.',math=dict(caller_font_size=40,caller_font_glyph_bbox=[0,0,200,300],form_font_size=80,form_font_glyph_bbox=[0,0,800,200],units_per_em=1000,preview=preview,form_bar=bar,following=following),cells=cells,regions=regions)
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /Font << /FA 5 0 R /FB 9 0 R >> /XObject << /F 12 0 R >> >> /Contents 4 0 R >>',stream(content),'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [6 0 R] >>','<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 7 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] >>','<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 8 0 R >>',stream(font,f'/Length1 {len(font)}'),'<< /Type /Font /Subtype /Type3 /FontBBox [0 0 800 200] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /bar 10 0 R /empty 11 0 R >> /Encoding << /Type /Encoding /Differences [0 /empty /bar] >> /FirstChar 0 /LastChar 1 /Widths [0 800] /Resources << >> >>',stream('800 0 0 0 800 200 d1 0 0 800 200 re f\n'),stream('0 0 0 0 0 0 d1\n'),stream('BT /Inner 80 Tf 1 0 0 1 32 96 Tm <01> Tj ET\n','/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 128 128] /Resources << /Font << /Inner 9 0 R >> >>')]
models={'literal-correct':[preview,bar,following],'font-leaks-only':[preview,bar,[32,32,32,8]],'size-leaks-only':[preview,bar,[32,32,16,24]],'font-and-size-leak':[preview,bar,[32,32,64,16]],'missing-restored-font':[preview,bar]}
finish(dict(title='Form font and size restoration',id='form-text-font-restore',**{'class':'FormTextFontRestoreTests'},method='FormFontSelectionRestoresCallerFontAndSize',comment='8.10.1/9.3.1: implicit Form graphics state restores caller font and size.',section='8.10.1'),objs,oracle,models)
