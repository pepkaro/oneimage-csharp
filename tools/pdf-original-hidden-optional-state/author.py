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


ID='ISO-HIDDEN-OC-STATE-RASTER-01';SLUG='hidden-optional-state';TEST='HiddenOptionalContentStateTests.cs';W,HT=480,160
RED=[255,0,0];BLUE=[0,0,255]
def pixel(x,y,mode='correct'):
 if inside(x,y,(8,148,16,4)):return BLACK
 panel=int(x//160);u=x-160*panel
 if not 0<=panel<3:return WHITE
 # Independent flat model of the final page, not the content interpreter.
 if panel==0:
  if mode=='skip-state':
   if inside(u,y,(0,76,160,68)):return BLUE
  elif mode=='skip-clip':
   if inside(u,y,(0,76,160,68)):return RED
  elif mode=='skip-color':
   if inside(u,y,(20,76,80,48)):return BLUE
  else:
   if inside(u,y,(20,76,80,48)):return RED
  if mode=='draw-hidden' and (inside(u,y,(20,36,80,16)) or inside(u,y,(20,56,80,16))):return RED
  if mode=='inner-on-overrides-outer' and inside(u,y,(20,56,80,16)):return RED
 else:
  if inside(u,y,(20,76,80,48)):return RED
 if inside(u,y,(112,28,28,24)) and not(panel==0 and mode=='clip-leaks-after-Q'):return BLUE
 return WHITE
models=['skip-state','skip-clip','skip-color','draw-hidden','inner-on-overrides-outer','clip-leaks-after-Q']
def makeguards():
 for panel,label in enumerate(['hidden-state','explicit-state-control','flat-control']):
  for name,r in [('red-core',(24,80,72,40)),('clip-left',(4,82,12,32)),('clip-right',(104,82,12,32)),('clip-top',(24,128,72,8)),('hidden-direct-white',(24,40,72,8)),('hidden-inner-white',(24,60,72,8)),('before-paint-white',(24,72,72,2)),('restored-blue',(116,32,20,16)),('outside-clip-white',(116,60,20,8)),('bottom-paper',(24,12,72,8))]:
   guard(label+'/'+name,(r[0]+160*panel,r[1],r[2],r[3]))
 guard('orientation',(10,149,12,2));guard('marker-paper',(28,149,20,2))
content='0 0 1 rg\nq\n/OC /Off BDC\n1 0 0 rg\n20 36 80 88 re W n\n20 36 80 16 re f\n/OC /On BDC\n20 56 80 16 re f\nEMC\nEMC\n0 76 160 68 re f\nQ\n112 28 28 24 re f\n'
content+='0 0 1 rg q 1 0 0 rg 180 36 80 88 re W n 160 76 160 68 re f Q 272 28 28 24 re f\n'
content+='1 0 0 rg 340 76 80 48 re f 0 0 1 rg 432 28 28 24 re f\n0 g 8 148 16 4 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R 6 0 R] /D << /BaseState /ON /ON [5 0 R] /OFF [6 0 R] /Order [5 0 R 6 0 R] /Intent /View >> >> >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 480 160] /CropBox [0 0 480 160] /Resources << /Properties << /On 5 0 R /Off 6 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /OCG /Name (Visible control) /Intent /View >>',b'<< /Type /OCG /Name (Hidden state) /Intent /View >>']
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
