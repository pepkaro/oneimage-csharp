# SPDX-License-Identifier: MIT
"""Original bounded conforming PDF with independently specified flat guards."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255]
def inside(x,y,r):
 a,b,w,h=r
 return a<=x<a+w and b<=y<b+h
def stream(meta,b):
 if isinstance(b,str):b=b.encode()
 return ('<< '+meta+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def build(objects):
 pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
 for i,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 start=len(pdf);size=len(objects)+1
 pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
 return pdf,offsets,start

from io import BytesIO
import math,fontTools
assert fontTools.__version__=="4.61.1"
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
ID='ISO-TEXT-OUTLINE-JOIN-SELECTION-01';SLUG='text-outline-join-selection';TEST='TextOutlineJoinSelectionTests.cs';W,HT=480,176
RED=[255,0,0]
fb=FontBuilder(1000,isTTF=True);order=['.notdef','Atriangle'];fb.setupGlyphOrder(order)
glyphs={}
for name,points in [('.notdef',[(0,0),(0,800),(800,800),(800,0)]),('Atriangle',[(0,0),(400,800),(800,0)])]:
 pen=TTGlyphPen(None);pen.moveTo(points[0])
 for point in points[1:]:pen.lineTo(point)
 pen.closePath();glyphs[name]=pen.glyph()
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics({n:(1000,0) for n in order})
fb.setupHorizontalHeader(ascent=800,descent=0)
fb.setupCharacterMap({65:'Atriangle'})
fb.setupNameTable(dict(familyName='OriginalJoinTriangle',styleName='Regular',uniqueFontIdentifier='OriginalJoinTriangle1.0',fullName='OriginalJoinTriangle',psName='OriginalJoinTriangle',version='Version 1.0',copyright='Original MIT geometric font 2026',licenseDescription='MIT License'))
fb.setupOS2(sTypoAscender=800,sTypoDescender=0,sTypoLineGap=0,usWinAscent=800,usWinDescent=0,fsType=0)
fb.setupPost();fb.setupMaxp();fb.font['head'].created=2082844800;fb.font['head'].modified=2082844800;fb.font.recalcTimestamp=False
buf=BytesIO();fb.font.save(buf);font=buf.getvalue()
f=TTFont(BytesIO(font),checkChecksums=2);assert f['head'].unitsPerEm==1000 and f['OS/2'].fsType==0 and f['hmtx']['Atriangle']==(1000,0)
assert f.getGlyphID('Atriangle')==1 and f.getBestCmap()[65]=='Atriangle'
assert list(f['glyf']['Atriangle'].coordinates)==[(0,0),(400,800),(800,0)] and f['glyf']['Atriangle'].numberOfContours==1
fp=P/'original-font.ttf'
if fp.exists():assert fp.read_bytes()==font
else:fp.write_bytes(font)
V=[(40.,80.),(60.,120.),(80.,80.)]
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def mul(a,k):return (a[0]*k,a[1]*k)
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
directions=[sub(V[(i+1)%3],V[i]) for i in range(3)]
normals=[(-v[1]/math.hypot(*v),v[0]/math.hypot(*v)) for v in directions]
def intersection(p,d,q,e):return add(p,mul(d,cross(sub(q,p),e)/cross(d,e)))
def offset(h):
 lines=[add(v,mul(n,h)) for v,n in zip(V,normals)]
 return [intersection(lines[(i-1)%3],directions[(i-1)%3],lines[i],directions[i]) for i in range(3)]
OUTER=offset(6);INNER=offset(-6)
BEVEL=[add(v,mul(normals[j],6)) for i,v in enumerate(V) for j in [(i-1)%3,i]]
assert abs(OUTER[1][1]-(120+6*math.sqrt(5)))<1e-10
def contains(x,y,p):
 values=[cross(sub(p[(i+1)%len(p)],a),sub((x,y),a)) for i,a in enumerate(p)]
 return all(v<=0 for v in values) or all(v>=0 for v in values)
def pixel(x,y,mode='correct'):
 if inside(x,y,(10,164,20,4)):return BLACK
 panel=int(x//120);u=x-panel*120;style=0 if panel in [0,2] else 2
 if panel<2:
  if mode=='missing-glyph-stroke':return WHITE
  if mode=='all-miter':style=0
  if mode=='all-bevel':style=2
  if mode=='fill-instead-of-stroke':return RED if contains(u,y,V) else WHITE
 return BLACK if contains(u,y,OUTER if style==0 else BEVEL) and not contains(u,y,INNER) else WHITE
models=['all-miter','all-bevel','fill-instead-of-stroke','missing-glyph-stroke']
def makeguards():
 for p,label in enumerate(['glyph-miter','glyph-bevel','path-miter','path-bevel']):
  for n,r in [('left-stroke',(48,98,4,4)),('right-stroke',(68,98,4,4)),('base-stroke',(52,78,16,4)),('join-core',(59,120,2,2)),('miter-only-tip',(59,128,2,3)),('hollow-interior',(58,96,4,4)),('above-tip',(58,136,4,8)),('outside',(20,96,8,32)),('panel-gap',(100,80,8,64))]:guard(label+'/'+n,(p*120+r[0],r[1],r[2],r[3]))
 guard('orientation',(12,165,16,2));guard('paper',(36,165,24,2))
content='0 G 1 0 0 rg 12 w 0 J 10 M [] 0 d\n'
for p,j in [(0,0),(1,2)]:content+=f'{j} j BT /F1 50 Tf 1 Tr 1 0 0 1 {p*120+40} 80 Tm (A) Tj ET\n'
for p,j in [(2,0),(3,2)]:content+=f'{j} j {p*120+40} 80 m {p*120+60} 120 l {p*120+80} 80 l h S\n'
content+='0 g 10 164 20 4 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 480 176] /CropBox [0 0 480 176] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalJoinTriangle /FirstChar 65 /LastChar 65 /Widths [1000] /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>',b'<< /Type /FontDescriptor /FontName /OriginalJoinTriangle /Flags 32 /FontBBox [0 0 800 800] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 800 /StemV 80 /FontFile2 7 0 R >>',stream('/Length1 '+str(len(font)),font)]
stream_lengths=[len(content.encode()),len(font)]

regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 for scale in [2]:
  assert {tuple(pixel((a+.5)/scale,(b+.5)/scale)) for b in range(y*scale,(y+h)*scale) for a in range(x*scale,(x+w)*scale)}==values,(name,'144DPIguard')
 regions.append(dict(name=name,rect=list(r),rgb=list(values.pop())))
makeguards()
visits=sum(v['rect'][2]*v['rect'][3] for v in regions);proof={}
for mode in models:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
 assert wrong>0,mode
 proof[mode]=dict(wrong72=wrong,wrong144=wrong*4)
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards inset from all edges',regions=regions))
pdf,offsets,start=build(objects)
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(oracle).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(oracle),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=proof,xref_offsets=offsets,startxref=start,streams=stream_lengths,ordinary_conforming=True,new_decoder_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=proof),indent=2))
