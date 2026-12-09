# SPDX-License-Identifier: MIT
"""Owned glyph transformed by uniform Tm; stroke width stays in user space."""
from pathlib import Path
from io import BytesIO
import json,hashlib,base64
from fontTools.ttLib import TTFont
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
font=(P/'original-font.ttf').read_bytes();assert len(font)==840 and H(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
f=TTFont(BytesIO(font));g=f['glyf']['upright'];assert f['head'].unitsPerEm==1000 and (g.xMin,g.yMin,g.xMax,g.yMax)==(0,0,200,300)
W,HT=384,144
pieces=[(28,36,48,8),(28,96,48,8),(28,44,8,52),(68,44,8,52)]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,128,24,8)):return 0
 panel=int(x//128);u=x-panel*128
 if panel==0:
  if mode=='missing':return 255
  if mode=='scaled-stroke':return 0 if inside(u,y,(24,32,56,76)) and not inside(u,y,(40,48,24,44)) else 255
  if mode=='unscaled-glyph':return 0 if inside(u,y,(28,36,28,38)) and not inside(u,y,(36,44,12,22)) else 255
 return 0 if any(inside(u,y,r) for r in pieces) else 255
regions=[]
def guard(n,r):
 x,y,w,h=r;v={pixel(a+.5,b+.5) for b in range(y,y+h) for a in range(x,x+w)};assert len(v)==1,(n,v);v=v.pop();regions.append(dict(name=n,rect=list(r),rgb=[v]*3))
for panel,label in enumerate(['Tm2-Tf100','Tm1-Tf200','flat-control']):
 for n,r in [('left-stroke',(30,50,4,40)),('right-stroke',(70,50,4,40)),('bottom-stroke',(42,38,20,4)),('top-stroke',(42,98,20,4)),('left-outer-width',(24,50,2,40)),('right-outer-width',(78,50,2,40)),('left-inner-width',(38,50,2,40)),('right-inner-width',(64,50,2,40)),('bottom-outer-width',(42,32,20,2)),('top-outer-width',(42,106,20,2)),('hollow',(42,52,20,32)),('corner',(30,38,4,4)),('exterior',(88,32,24,76))]:guard(label+'/'+n,(128*panel+r[0],r[1],r[2],r[3]))
guard('orientation-marker',(18,130,20,4));guard('marker-paper',(44,130,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['missing','scaled-stroke','unscaled-glyph']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'][0] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]));assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-TEXT-MATRIX-STROKE-WIDTH-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer interior guards; contour edges excluded',regions=regions))
content='0 G 1 g 8 w 0 J 0 j 10 M [] 0 d\nBT /F 100 Tf 1 Tr 2 0 0 2 32 40 Tm <0001> Tj ET\nBT /F 200 Tf 1 Tr 1 0 0 1 160 40 Tm <0001> Tj ET\n0 g\n'
for x,y,w,h in pieces:content+=f'{x+256} {y} {w} {h} re f\n'
content+='16 128 24 8 re f\n'
def stream(b,entries=''):return f'<< {entries} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 144] /CropBox [0 0 384 144] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [6 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 7 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 8 0 R >>',stream(font,f'/Length1 {len(font)}')]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);size=len(objects)+1;pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'TextMatrixStrokeWidthTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='text-matrix-stroke-width',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),840],flat_rectangles=pieces,glyph_mappings=['Tf100,Tm2 ->40x60','Tf200,Tm1 ->40x60'],stroke_width_user_space=8,new_font_design_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
