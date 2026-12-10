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


ID='ISO-TILING-PATTERN-SHEAR-01';SLUG='tiling-pattern-shear';TEST='TilingPatternShearTests.cs';W,HT=480,184
def tile(x,y,shear):
 return ((x-shear*y)%16)<8 and (y%16)<8
def pixel(x,y,mode='correct'):
 if inside(x,y,(8,174,16,4)):return BLACK
 for panel in range(3):
  dx=panel*160;xx=x-dx
  if inside(xx,y,(16,24,128,96)):
   sh=0 if panel==2 else .5
   if panel==0:
    if mode=='ignore-shear':sh=0
    elif mode=='wrong-sign':sh=-.5
    elif mode=='double-shear':sh=1
    elif mode=='missing-pattern':return WHITE
   if tile(xx,y,sh):return BLACK
 return WHITE
models=['ignore-shear','wrong-sign','double-shear','missing-pattern']
def makeguards():
 for panel,label in enumerate(['sheared-pattern','flat-parallelograms','identity-negative-control']):
  for j in range(2,7):
   for i in [0,2,4]:
    base=16*i+8*j+panel*160;yy=16*j
    guard(f'{label}/row{j}/column{i}/ink',(base+5,yy+2,2,4))
    guard(f'{label}/row{j}/column{i}/horizontal-gap',(base+13,yy+2,2,4))
    guard(f'{label}/row{j}/column{i}/vertical-gap',(base+9,yy+10,2,4))
  guard(f'{label}/outside',(panel*160+148,24,8,96))
 guard('orientation',(10,175,12,2));guard('marker-paper',(28,175,20,2))
content='/Pattern cs /Shear scn 16 24 128 96 re f\n'
content+='q 176 24 128 96 re W n 0 g\n'
for j in range(1,8):
 for i in range(-5,11):
  x=160+16*i+8*j;y=16*j
  content+=f'{x} {y} m {x+8} {y} l {x+12} {y+8} l {x+4} {y+8} l h f\n'
content+='Q\n/Pattern cs /Identity scn 336 24 128 96 re f\n0 g 8 174 16 4 re f\n'
cell='0 g 0 0 8 8 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 480 184] /CropBox [0 0 480 184] /Resources << /Pattern << /Shear 5 0 R /Identity 6 0 R >> >> /Contents 4 0 R >>',stream('',content),stream('/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 2 /BBox [0 0 16 16] /XStep 16 /YStep 16 /Matrix [1 0 0.5 1 0 0] /Resources << >>',cell),stream('/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 2 /BBox [0 0 16 16] /XStep 16 /YStep 16 /Matrix [1 0 0 1 0 0] /Resources << >>',cell)]
stream_lengths=[len(content.encode()),len(cell.encode()),len(cell.encode())]

regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 assert {tuple(pixel((a+.5)/2,(b+.5)/2)) for b in range(y*2,(y+h)*2) for a in range(x*2,(x+w)*2)}==values,(name,'144DPIguard')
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
