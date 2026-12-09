# SPDX-License-Identifier: MIT
"""One nonfolding constant-black Coons patch with independently specified guards."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
W,HT=480,176
points=[(24,24),(24,48),(24,72),(24,96),(56,144),(88,144),(120,96),(120,72),(120,48),(120,24),(88,24),(56,24)]
raw=bytes([0]+[v for p in points for v in p]+[0,0,0,0]);assert len(raw)==29
# x=24+96u, y=24+v*(72+144u(1-u)); Jacobian >=6912.
# Exact region boundary is y=96+144u(1-u); no edge pixels are scored.
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,156,24,8)):return 0
 panel=int(x//160);u=x-panel*160
 if panel==2:return 0 if inside(u,y,(24,24,96,72)) or inside(u,y,(48,96,48,24)) else 255
 if panel==0 and mode=='missing':return 255
 if not 24<=u<120 or y<24:return 255
 t=(u-24)/96
 top=96+144*t*(1-t)
 if panel==0 and mode=='straight':top=96
 if panel==0 and mode=='control-polygon':top=min(144,96+1.5*(u-24),96+1.5*(120-u))
 return 0 if y<top else 255
regions=[]
def guard(n,r):
 x,y,w,h=r;v={pixel(a+.5,b+.5) for b in range(y,y+h) for a in range(x,x+w)};assert len(v)==1,(n,v);v=v.pop();regions.append(dict(name=n,rect=list(r),rgb=[v]*3))
for panel,label in enumerate(['coons-patch','cubic-path','flat-guard-control']):
 for n,r in [('base',(28,28,88,64)),('curved-bulge',(50,104,44,12)),('above-true-curve',(60,136,24,4)),('left',(8,24,8,112)),('right',(128,24,16,112)),('below',(24,8,96,8)),('above',(24,148,96,4))]:guard(label+'/'+n,(panel*160+r[0],r[1],r[2],r[3]))
guard('orientation-marker',(18,158,20,4));guard('marker-paper',(44,158,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['missing','straight','control-polygon']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'][0] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]));assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-CURVED-COONS-BOUNDARY-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; integer half-open guards separated from curved edges; flat control matches declared guards only',regions=regions))
content='q /Patch sh Q\n0 g\n184 24 m 280 24 l 280 96 l 248 144 216 144 184 96 c 184 24 l h f\n344 24 96 72 re f 368 96 48 24 re f\n16 156 24 8 re f\n'
def stream(b,entries=''):return f'<< {entries} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 480 176] /CropBox [0 0 480 176] /Resources << /Shading << /Patch 5 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),stream(raw,'/ShadingType 6 /ColorSpace /DeviceGray /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 255 0 255 0 1]')]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);size=len(objects)+1;pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'CurvedCoonsBoundaryTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='curved-coons-boundary',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),29],points=points,surface='x=24+96u; y=24+v*(72+144u*(1-u))',jacobian_min=6912,corner_colors=[0,0,0,0],flat_control='Matches only frozen guards; no full-image equivalence claim'))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
