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



ID='ISO-ANNOTATION-AP-SOFTMASK-NONE-01';SLUG='annotation-smask-none';TEST='AnnotationSoftMaskBoundaryTests.cs';W,HT=512,128
YELLOW=[255,255,0]
def ink(x,y):
 return inside(x,y,(0,0,80,12)) or inside(x,y,(0,0,20,48))
def pixel(x,y,mode='correct'):
 if inside(x,y,(488,112,8,6)):return WHITE if mode=='mask-as-luminosity' else BLACK
 for panel,origin in enumerate([24,144,264,384]):
  if inside(x,y,(origin-4,20,88,56)):
   painted=(panel<3 or mode=='mask-disabled')
   if panel==0 and mode=='annotation-inherits-mask':painted=False
   return BLACK if painted and ink(x-origin,y-24) else YELLOW
 return WHITE
models=['annotation-inherits-mask','mask-disabled','mask-as-luminosity']
def makeguards():
 for label,origin in zip(['normal-AP','unmasked-Form-control','flat-control','masked-Form-control'],[24,144,264,384]):
  for n,r in [('foot',(origin+4,28,72,4)),('upright',(origin+4,40,12,28)),('open-interior',(origin+26,42,48,24)),('top-frame',(origin+4,74,72,2)),('left-frame',(origin-3,28,2,40)),('right-frame',(origin+81,28,2,40)),('paper-left',(origin-12,28,4,40))]:guard(label+'/'+n,r)
 guard('opaque-mask-strip-marker',(490,114,4,2));guard('marker-paper',(472,114,8,2))
content=''.join(f'1 1 0 rg {x-4} 20 88 56 re f\n' for x in [24,144,264,384])
content+='q 1 0 0 1 144 24 cm /L Do Q\n0 g 264 24 80 12 re f 264 24 20 48 re f\n'
content+='/GS0 gs q 1 0 0 1 384 24 cm /L Do Q\n0 g 488 112 8 6 re f\n'
ap='0 g 0 0 80 12 re f 0 0 20 48 re f\n'
mask='0 g 0 96 512 32 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 128] /CropBox [0 0 512 128] /Resources << /XObject << /L 5 0 R >> /ExtGState << /GS0 6 0 R >> >> /Contents 4 0 R /Annots [8 0 R] >>',stream('',content),stream('/Type /XObject /Subtype /Form /BBox [0 0 80 48] /Matrix [1 0 0 1 0 0] /Resources << >>',ap),b'<< /Type /ExtGState /SMask << /S /Alpha /G 7 0 R >> /ca 1 /CA 1 /BM /Normal >>',stream('/Type /XObject /Subtype /Form /BBox [0 0 512 128] /Resources << >> /Group << /S /Transparency /CS /DeviceRGB /I true /K false >>',mask),b'<< /Type /Annot /Subtype /Stamp /Rect [24 24 104 72] /F 4 /AP << /N 5 0 R >> /Border [0 0 0] >>']
stream_lengths=[len(content.encode()),len(ap.encode()),len(mask.encode())]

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
