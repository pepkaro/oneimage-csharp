# SPDX-License-Identifier: MIT
"""Original image-owned optional-content visibility under one default View config."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
W,HT=384,192;positions=[24,112,200,288]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,176,24,8)):return 0
 for row in [0,1]:
  for k,x0 in enumerate(positions):
   if inside(x,y,(x0,40+80*row,48,40)):
    visible=k!=1
    if row==0:
     if mode=='ignore-OC' and k==1:visible=True
     if mode=='hide-ON' and k==0:visible=False
     if mode=='hide-unassociated' and k==2:visible=False
     if mode=='leak-hidden-state' and k==3:visible=False
    return 0 if visible else 255
 return 255
regions=[]
def guard(n,r):
 x,y,w,h=r;v={pixel(a+.5,b+.5) for b in range(y,y+h) for a in range(x,x+w)};assert len(v)==1,(n,v);v=v.pop();regions.append(dict(name=n,rect=list(r),rgb=[v]*3))
for row,label in enumerate(['image-owned-OC','flat-control']):
 for k,(x,n) in enumerate(zip(positions,['ON','OFF','unassociated','following-path'])):
  y=40+80*row
  for name,r in [('interior',(x+6,y+6,36,28)),('left',(x-6,y+8,4,24)),('right',(x+50,y+8,4,24)),('below',(x+8,y-8,32,4)),('above',(x+8,y+44,32,4))]:guard(label+'/'+n+'/'+name,r)
guard('orientation-marker',(18,178,20,4));guard('marker-paper',(44,178,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['ignore-OC','hide-ON','hide-unassociated','leak-hidden-state']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'][0] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]));assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-IMAGE-OPTIONAL-CONTENT-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; integer half-open guards inset from image borders',regions=regions))
content='0 g\n'
for x,n in zip(positions[:3],['On','Off','Plain']):content+=f'q 48 0 0 40 {x} 40 cm /{n} Do Q\n'
content+='288 40 48 40 re f\n'
for x in [24,200,288]:content+=f'{x} 120 48 40 re f\n'
content+='16 176 24 8 re f\n'
def stream(b,entries=''):return f'<< {entries} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
image='/Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false'
objects=[b'<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [8 0 R 9 0 R] /D << /BaseState /ON /ON [8 0 R] /OFF [9 0 R] /Intent /View /Order [8 0 R 9 0 R] >> >> >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 192] /CropBox [0 0 384 192] /Resources << /XObject << /On 5 0 R /Off 6 0 R /Plain 7 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),stream(bytes([0]),image+' /OC 8 0 R'),stream(bytes([0]),image+' /OC 9 0 R'),stream(bytes([0]),image),b'<< /Type /OCG /Name (Original ON image) /Intent /View >>',b'<< /Type /OCG /Name (Original OFF image) /Intent /View >>']
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);size=len(objects)+1;pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'ImageOptionalContentTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='image-optional-content',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),1,1,1],expected_view_states={'8':True,'9':False},override=None,OCMD=False,new_decoder_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
