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


ID='ISO-STITCH-INTERIOR-BOUND-RASTER-01';SLUG='stitch-interior-bound';TEST='StitchInteriorBoundaryRasterTests.cs';W,HT=432,192
TINTS=['0.25','0.5','0.75'];EXPECT=[1,0,0]
def pixel(x,y,mode='correct'):
 if inside(x,y,(416,176,8,8)):return BLACK
 for panel in range(3):
  for row,g in enumerate(EXPECT):
   base=16+row*48;dx=panel*144
   if inside(x,y,(16+dx,base,112,32)):v=1-g
   else:continue
   if inside(x,y,(24+dx,base+8,96,16)):
    v=g
    if panel==0:
     if mode=='lower-child-on-equality' and row==1:v=1
     elif mode=='always-first-child':v=1
     elif mode=='always-last-child':v=0
     elif mode=='skip-patch':v=1-g
   return WHITE if v else BLACK
 return WHITE
models=['lower-child-on-equality','always-first-child','always-last-child','skip-patch']
def makeguards():
 for panel,label in enumerate(['stitch-subject','direct-constant','flat-control']):
  for row in range(3):
   x=panel*144;y=16+row*48
   guard(f'{label}/tint{TINTS[row]}/interior',(32+x,y+11,80,10))
   guard(f'{label}/tint{TINTS[row]}/left-underpaint',(18+x,y+5,4,22))
   guard(f'{label}/tint{TINTS[row]}/right-underpaint',(122+x,y+5,4,22))
   guard(f'{label}/tint{TINTS[row]}/paper-gap',(20+x,y+34,108,10))
 guard('orientation',(418,178,4,4));guard('marker-paper',(400,178,8,4))
content=''
for panel in range(3):
 for row,(t,g) in enumerate(zip(TINTS,EXPECT)):
  dx=panel*144;y=16+48*row
  content+=f'{1-g} g {16+dx} {y} 112 32 re f\n'
  if panel==0:content+=f'/Boundary cs {t} scn '
  elif panel==1:content+=f'/{"White" if g else "Black"} cs 0.5 scn '
  else:content+=f'{g} g '
  content+=f'{24+dx} {y+8} 96 16 re f\n'
content+='0 g 416 176 8 8 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 192] /CropBox [0 0 432 192] /Resources << /ColorSpace << /Boundary [/Separation /OriginalInteriorBoundary /DeviceGray 5 0 R] /White [/Separation /OriginalBoundaryWhite /DeviceGray 6 0 R] /Black [/Separation /OriginalBoundaryBlack /DeviceGray 7 0 R] >> >> /Contents 4 0 R >>',stream('',content),b'<< /FunctionType 3 /Domain [0 1] /Range [0 1] /Functions [6 0 R 7 0 R] /Bounds [0.5] /Encode [0 1 0 1] >>',b'<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [1] /C1 [1] /N 1 >>',b'<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [0] /N 1 >>']
stream_lengths=[len(content.encode())]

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
