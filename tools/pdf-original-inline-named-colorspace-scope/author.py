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

ID='ISO-INLINE-NAMED-COLORSPACE-SCOPE-01';SLUG='inline-named-colorspace-scope';TEST='InlineNamedColorSpaceScopeTests.cs';W,HT=600,176
BITS=[[0,1,0],[1,0,1]]
def pixel(x,y,mode='correct'):
 if inside(x,y,(10,164,20,4)):return BLACK
 panel=int(x//120);u=x-panel*120
 for base in [24,104]:
  if inside(u,y,(24,base,72,48)):
   col=int((u-24)//24);row=1-int((y-base)//24);reverse=panel in [1,3]
   if base==104:
    if mode=='missing-inline':return WHITE
    if mode=='page-palette-everywhere':reverse=False
    if mode=='first-form-palette-leak' and panel>=2:reverse=True
    if mode=='row-order-reversed':row=1-row
   bit=BITS[row][col]
   return WHITE if bit^(1 if reverse else 0) else BLACK
 return WHITE
models=['missing-inline','page-palette-everywhere','first-form-palette-leak','row-order-reversed']
def makeguards():
 for p,label in enumerate(['page-before','form-A','form-B','form-A-repeat','page-after']):
  for base,kind in [(104,'inline'),(24,'flat-control')]:
   for r in range(2):
    for c in range(3):guard(f'{label}/{kind}/r{r}c{c}',(p*120+29+c*24,base+5+(1-r)*24,14,14))
  guard(label+'/gap',(p*120+104,24,8,128))
 guard('orientation',(12,165,16,2));guard('paper',(36,165,24,2))
inline='q 72 0 0 48 0 0 cm BI /W 3 /H 2 /BPC 1 /CS /Palette /F /AHx ID 40 A0> EI Q\n'
content='q 1 0 0 1 24 104 cm\n'+inline+'Q\n'
for x,name in [(144,'A'),(264,'B'),(384,'A')]:content+=f'q 1 0 0 1 {x} 104 cm /{name} Do Q\n'
content+='q 1 0 0 1 504 104 cm\n'+inline+'Q\n'
for p in range(5):
 for row in range(2):
  for col in range(3):
   value=BITS[row][col]^(1 if p in [1,3] else 0)
   content+=f'{value} g {p*120+24+col*24} {24+(1-row)*24} 24 24 re f\n'
content+='0 g 10 164 20 4 re f\n'
palette='[/Indexed /DeviceRGB 1 <000000FFFFFF>]'
reverse='[/Indexed /DeviceRGB 1 <FFFFFF000000>]'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {HT}] /CropBox [0 0 {W} {HT}] /Resources << /ColorSpace << /Palette {palette} >> /XObject << /A 5 0 R /B 6 0 R >> >> /Contents 4 0 R >>'.encode(),stream('',content),stream('/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 72 48] /Resources << /ColorSpace << /Palette '+reverse+' >> >>',inline),stream('/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 72 48] /Resources << /ColorSpace << /Palette '+palette+' >> >>',inline)]
stream_lengths=[len(content.encode()),len(inline.encode()),len(inline.encode())]

regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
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
