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


ID='ISO-PNG-MIXED-ROW-RASTER-01';SLUG='png-mixed-row-raster';TEST='PngMixedRowRasterTests.cs';W,HT=272,96
import zlib
R=[255,0,0];G=[0,255,0];B=[0,0,255];K=BLACK;Z=WHITE;YELLOW=[255,255,0]
GRID=[[R,G,B,K,Z],[B,R,Z,G,K],[Z,B,G,K,R],[G,K,R,Z,B],[K,Z,B,R,G]]
ROWS=[bytes(v for rgb in row for v in rgb) for row in GRID];TAGS=[0,1,2,3,4]
def paeth(a,b,c):
 p=a+b-c;d=[abs(p-a),abs(p-b),abs(p-c)]
 return [a,b,c][d.index(min(d))]
def pred(tag,a,b,c):
 return [lambda:0,lambda:a,lambda:b,lambda:(a+b)//2,lambda:paeth(a,b,c)][tag]()
residuals=[];previous=bytes(15)
for tag,row in zip(TAGS,ROWS):
 residuals.append(bytes((v-pred(tag,row[i-3] if i>=3 else 0,previous[i],previous[i-3] if i>=3 else 0))%256 for i,v in enumerate(row)))
 previous=row
predicted=b''.join(bytes([tag])+row for tag,row in zip(TAGS,residuals));raw=b''.join(ROWS)
assert len(raw)==75 and len(predicted)==80
encoded=zlib.compress(predicted,9);assert zlib.decompress(encoded)==predicted
def decode(mode='correct'):
 previous=bytes(15);out=[]
 for n,(tag,residual) in enumerate(zip(TAGS,residuals)):
  row=bytearray();bpp=1 if mode=='bpp-one' else 3
  if mode=='always-none':tag=0
  elif mode=='always-up':tag=2
  for i,v in enumerate(residual):
   row.append((v+pred(tag,row[i-bpp] if i>=bpp else 0,previous[i],previous[i-bpp] if i>=bpp else 0))%256)
  out.append([list(row[i:i+3]) for i in range(0,15,3)])
  previous=residual if mode=='prior-residual' else bytes(row)
 return out
assert decode()==GRID
WRONG={m:decode(m) for m in ['always-none','always-up','prior-residual','bpp-one']}
def pixel(x,y,mode='correct'):
 if inside(x,y,(260,84,6,6)):return BLACK
 for panel,origin in enumerate([16,104,192]):
  if inside(x,y,(origin-4,12,68,68)):
   if inside(x,y,(origin,16,60,60)):
    col=int((x-origin)//12);row=4-int((y-16)//12)
    if panel==0 and mode=='skip-paint':return YELLOW
    return WRONG.get(mode,GRID)[row][col] if panel==0 else GRID[row][col]
   return YELLOW
 return WHITE
models=list(WRONG)+['skip-paint']
def makeguards():
 for label,origin in zip(['mixed-filters','raw-control','flat-control'],[16,104,192]):
  for row in range(5):
   for col in range(5):
    guard(f'{label}/row{row}-col{col}',(origin+col*12+2,16+(4-row)*12+2,8,8))
  guard(label+'/underpaint-left',(origin-3,20,2,52))
  guard(label+'/underpaint-bottom',(origin+4,13,52,2))
  guard(label+'/paper-left',(origin-10,20,4,52))
 guard('orientation',(261,85,4,4));guard('top-paper',(16,84,32,4))
content=''
for panel,origin in enumerate([16,104,192]):
 content+=f'1 1 0 rg {origin-4} 12 68 68 re f\n'
 if panel<2:content+=f'q 60 0 0 60 {origin} 16 cm /Im{panel} Do Q\n'
 else:
  for row in range(5):
   for col,rgb in enumerate(GRID[row]):
    content+=' '.join(str(v//255) for v in rgb)+f' rg {origin+col*12} {16+(4-row)*12} 12 12 re f\n'
content+='0 g 260 84 6 6 re f\n'
image='/Type /XObject /Subtype /Image /Width 5 /Height 5 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 272 96] /CropBox [0 0 272 96] /Resources << /XObject << /Im0 5 0 R /Im1 6 0 R >> >> /Contents 4 0 R >>',stream('',content),stream(image+' /Filter /FlateDecode /DecodeParms << /Predictor 15 /Colors 3 /BitsPerComponent 8 /Columns 5 >>',encoded),stream(image,raw)]
stream_lengths=[len(content.encode()),len(encoded),len(raw)]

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
