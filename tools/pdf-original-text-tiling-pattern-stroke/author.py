# SPDX-License-Identifier: MIT
"""Original conforming patterned TrueType stroke witness; no external inputs."""
from pathlib import Path
from io import BytesIO
import base64,hashlib,json,math
from fontTools.ttLib import TTFont
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
font=(P/'original-font.ttf').read_bytes()
assert len(font)==840 and H(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
f=TTFont(BytesIO(font));assert f.getGlyphOrder()==['.notdef','upright','wide']
for name,box in [('upright',(0,0,200,300)),('wide',(0,0,300,150))]:
 g=f['glyf'][name];assert (g.xMin,g.yMin,g.xMax,g.yMax)==box
assert f['head'].unitsPerEm==1000 and f['hmtx']['upright'][0]==600 and f['hmtx']['wide'][0]==800
W,HT=768,144
shapes=[(32,40,40,60),(152,40,60,30)]
def bands(shape):
 x,y,w,h=shape
 return [(x-4,y-4,w+8,8),(x-4,y+h-4,w+8,8),(x-4,y+4,8,h-8),(x+w-4,y+4,8,h-8)]
def inrect(x,y,r):
 a,b,w,h=r;return a<=x<a+w and b<=y<b+h
# Analytic closed-miter rectangle stroke is outer rectangle minus inner rectangle.
def stroke(x,y,shape):
 a,b,w,h=shape
 return inrect(x,y,(a-4,b-4,w+8,h+8)) and not inrect(x,y,(a+4,b+4,w-8,h-8))
def ink(x,y):return any(stroke(x,y,s) for s in shapes)
def pixel(x,y,mode='correct'):
 if 16<=x<40 and 128<=y<136:return 0
 panel=int(x//256);u=x-panel*256
 if not 0<=panel<3:return 255
 if panel==0 and mode=='missing':return 255
 if panel==0 and mode=='fill':return 0 if any(inrect(u,y,s) for s in shapes) and x%16<8 else 255
 if not ink(u,y):return 255
 if panel==0 and mode=='solid':return 0
 if panel==0 and mode=='glyph-local':
  s=next(s for s in shapes if stroke(u,y,s));return 0 if (u-s[0])%16<8 else 255
 return 0 if x%16<8 else 255
regions=[]
def guard(name,r):
 x,y,w,h=map(int,r)
 if w<=0 or h<=0:return
 values={pixel(xx+.5,yy+.5) for yy in range(y,y+h) for xx in range(x,x+w)}
 assert len(values)==1,(name,r,values)
 val=values.pop();regions.append(dict(name=name,rect=[x,y,w,h],rgb=[val]*3))
for panel,label in enumerate(['text-pattern','path-pattern','flat-ring-stripes']):
 off=panel*256
 for gi,s in enumerate(shapes):
  x,y,w,h=s
  for bi,(a,b,ww,hh) in enumerate(bands(s)):
   cuts=sorted({a,a+ww}|{v for v in range(0,257,8) if a<v<a+ww})
   for k,(l,r) in enumerate(zip(cuts,cuts[1:])):
    if r-l>=4:guard(f'{label}/g{gi}/band{bi}/stripe{k}',[off+l+1,b+1,r-l-2,hh-2])
  guard(f'{label}/g{gi}/hollow',[off+x+6,y+6,w-12,h-12])
  guard(f'{label}/g{gi}/outside-left',[off+x-12,y+8,4,h-16])
  guard(f'{label}/g{gi}/outside-right',[off+x+w+8,y+8,4,h-16])
 guard(label+'/paper-bottom',[off+16,8,224,12])
 guard(label+'/paper-top',[off+48,120,192,16])
guard('orientation-marker',[18,130,20,4]);guard('marker-white-neighbor',[44,130,20,4])
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
wrong={}
for m in ['solid','missing','fill','glyph-local']:
 n=sum(sum(pixel(xx+.5,yy+.5,m)!=r['rgb'][0] for yy in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for xx in range(r['rect'][0],r['rect'][0]+r['rect'][2])) for r in regions)
 assert n>0,m;wrong[m]=dict(wrong72=n,wrong144=4*n)
# Freeze literal guards before invoking any reference engine.
o=J(dict(id='ISO-TEXT-TILING-PATTERN-STROKE-01',license='MIT',width=W,height=HT,coordinates='PDF bottom-left; half-open integer guard rectangles',tolerance=0,dpis=[72,144],regions=regions))
content='8 w 0 J 0 j 10 M 1 g /Pattern CS /Tile SCN\nBT /F 200 Tf 1 Tr 1 0 0 1 32 40 Tm <00010002> Tj ET\n'
for x,y,w,h in shapes:content+=f'{x+256} {y} {w} {h} re S\n'
content+='0 g\n'
for s in shapes:
 for a,b,w,h in bands(s):
  for l in range(0,256,16):
   lo=max(a,l);hi=min(a+w,l+8)
   if hi>lo:content+=f'{lo+512} {b} {hi-lo} {h} re f\n'
content+='16 128 24 8 re f\n'
def stream(b,attrs=''):return f'<< {attrs} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
cell=b'1 g 0 0 16 16 re f 0 g 0 0 8 16 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 768 144] /CropBox [0 0 768 144] /Resources << /Font << /F 5 0 R >> /Pattern << /Tile 9 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [6 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 7 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 8 0 R >>',stream(font,f'/Length1 {len(font)}'),stream(cell,'/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 16 16] /XStep 16 /YStep 16 /Resources << >>')]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,b in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+b+b'\nendobj\n'
xref=len(pdf);pdf+=b'xref\n0 10\n0000000000 65535 f \n'+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'PatternStrokeTextTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='text-tiling-pattern-stroke',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=wrong,xref_offsets=offsets,startxref=xref,glyph_shapes=shapes,pattern='black when page x modulo16 is below8; white otherwise',stroke='closed miter rectangle outer-minus-inner at8user-unit width',controls='patterned explicit rectangle strokes and independent flat stripe/ring intersections',new_font_design_credit=0))}
for name,b in outputs.items():
 q=P/name
 if q.exists():assert q.read_bytes()==b,name
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),test_sha256=H(t.encode()),oracle_sha256=H(o),guards=len(regions),visits72=visits,wrong_models=wrong),indent=2))
