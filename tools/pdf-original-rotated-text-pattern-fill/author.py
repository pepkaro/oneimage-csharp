# SPDX-License-Identifier: MIT
"""Original embedded-glyph fill-pattern transform witness; only owned MIT font input."""
from pathlib import Path
from io import BytesIO
import json,hashlib,base64
from fontTools.ttLib import TTFont
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
font=(P/'original-font.ttf').read_bytes();assert len(font)==840 and H(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
f=TTFont(BytesIO(font));assert f['head'].unitsPerEm==1000
assert f.getGlyphOrder()==['.notdef','upright','wide']
for n,box,w in [('upright',(0,0,200,300),600),('wide',(0,0,300,150),800)]:
 g=f['glyf'][n];assert (g.xMin,g.yMin,g.xMax,g.yMax)==box and f['hmtx'][n][0]==w
W,HT=672,256
# Independent literal page-space rectangles from (u,v)->(96-v,32+u), Tf200.
shapes=[(36,32,60,40),(66,152,30,60)]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,232,24,8)):return 0
 panel=int(x//224);u=x-panel*224
 if not 0<=panel<3:return 255
 if not any(inside(u,y,s) for s in shapes):return 255
 if panel==0:
  if mode=='missing':return 255
  if mode=='solid':return 0
  if mode=='rotated-pattern':return 0 if (y-32)%16<8 else 255
  if mode=='glyph-local-phase':
   s=next(s for s in shapes if inside(u,y,s));return 0 if (u-s[0])%16<8 else 255
 return 0 if x%16<8 else 255
regions=[]
def guard(n,r):
 x,y,w,h=r;values={pixel(a+.5,b+.5) for b in range(y,y+h) for a in range(x,x+w)};assert len(values)==1,(n,values);v=values.pop();regions.append(dict(name=n,rect=list(r),rgb=[v]*3))
for panel,label in enumerate(['rotated-text-fill','page-path-fill','flat-stripe-control']):
 for gi,(x,y,w,h) in enumerate(shapes):
  cuts=sorted({x,x+w}|{i for i in range(0,225,8) if x<i<x+w})
  for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
   if b-a>=4:guard(f'{label}/g{gi}/stripe{j}',(panel*224+a+1,y+2,b-a-2,h-4))
  for side,r in [('left',(x-8,y+4,4,h-8)),('right',(x+w+4,y+4,4,h-8)),('below',(x,y-8,w,4)),('above',(x,y+h+4,w,4))]:guard(f'{label}/g{gi}/{side}',(panel*224+r[0],r[1],r[2],r[3]))
 guard(label+'/empty-right',(panel*224+120,16,88,208))
guard('orientation-marker',(18,234,20,4));guard('marker-paper',(44,234,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['missing','solid','rotated-pattern','glyph-local-phase']:
 wrong=sum(sum(pixel(x+.5,y+.5,mode)!=r['rgb'][0] for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2])) for r in regions);assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-ROTATED-TEXT-PATTERN-FILL-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards; contours and tile boundaries excluded',regions=regions))
content='/Pattern cs /Tile scn 0 G\nBT /F 200 Tf 0 Tr 0 1 -1 0 96 32 Tm <00010002> Tj ET\n'
for x,y,w,h in shapes:content+=f'{x+224} {y} {w} {h} re f\n'
content+='0 g\n'
for x,y,w,h in shapes:
 for a in range(0,224,16):
  lo=max(x,a);hi=min(x+w,a+8)
  if hi>lo:content+=f'{lo+448} {y} {hi-lo} {h} re f\n'
content+='16 232 24 8 re f\n'
def stream(b,entries=''):return f'<< {entries} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
cell=b'1 g 0 0 16 16 re f 0 g 0 0 8 16 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 672 256] /CropBox [0 0 672 256] /Resources << /Font << /F 5 0 R >> /Pattern << /Tile 9 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [6 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 7 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 8 0 R >>',stream(font,f'/Length1 {len(font)}'),stream(cell,'/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 16 16] /XStep 16 /YStep 16 /Resources << >>')]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 10\n0000000000 65535 f \n'+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'RotatedPatternFillTextTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='rotated-text-pattern-fill',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),840,len(cell)],literal_page_shapes=shapes,text_matrix=[0,1,-1,0,96,32],font_size=200,pattern='page x modulo16 <8 black, otherwise white',new_font_design_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
