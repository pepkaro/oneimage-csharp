# SPDX-License-Identifier: MIT
"""Original bounded RGB4 colour-key integration; only authored numeric samples."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
W,HT=640,112
rows=[[(6,0,15),(7,0,15),(8,0,15),(9,0,15),(10,0,15),(8,1,15),(8,0,14)],[(8,0,14),(9,0,15),(0,0,15),(7,0,15),(15,0,15),(8,0,15),(8,1,15)]]
key=[7,9,0,0,15,15]
# Independent literal semantic oracle, enumerated before the packer.
masked=[[False,True,True,True,False,False,False],[False,True,False,True,False,True,False]]
assert [[7<=r<=9 and g==0 and b==15 for r,g,b in row] for row in rows]==masked
raw=bytearray()
for row in rows:
 ns=[c for rgb in row for c in rgb]+[0]
 raw.extend((ns[i]<<4)|ns[i+1] for i in range(0,len(ns),2))
assert len(raw)==22 and bytes(raw).hex()=='60f70f80f90fa0f81f80e080e90f00f70ff0f80f81f0'
raw8=bytes(c*17 for row in rows for rgb in row for c in rgb)
# Single safe uncompressed image stream per route; no decoder/filter rule is claimed.
def stream(b,entries=''):return f'<< {entries} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
content=''
for panel in range(4):
 x=16+panel*160;content+=f'0 g {x} 32 112 32 re f\n'
 if panel<3:content+=f'q 112 0 0 32 {x} 32 cm /I{panel} Do Q\n'
 else:
  content+='1 g\n'
  for row in range(2):
   for col in range(7):
    if not masked[row][col]:content+=f'{x+col*16} {32+(1-row)*16} 16 16 re f\n'
content+='0 g 16 88 24 8 re f\n'
regions=[]
for panel,label in enumerate(['RGB4-key','RGB8-key-control','RGB4-no-key-control','flat-control']):
 off=16+panel*160
 for row in range(2):
  for col in range(7):
   val=0 if panel!=2 and masked[row][col] else 255
   regions.append(dict(name=f'{label}/r{row}c{col}',rect=[off+16*col+2,32+(1-row)*16+2,12,12],rgb=[val]*3))
 for name,r in [('below',[off,16,112,8]),('above',[off,72,112,8]),('left',[off-8,32,4,32]),('right',[off+116,32,4,32])]:regions.append(dict(name=label+'/'+name,rect=r,rgb=[255]*3))
regions.extend([dict(name='orientation-marker',rect=[18,90,20,4],rgb=[0]*3),dict(name='marker-paper',rect=[44,90,20,4],rgb=[255]*3)])
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
o=J(dict(id='ISO-RGB4-COLORKEY-PREDECODE-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards; edges excluded',regions=regions,literal_masked=masked))
entries='/Type /XObject /Subtype /Image /Width 7 /Height 2 /ColorSpace /DeviceRGB /Interpolate false /Decode [1 1 1 1 1 1]'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 112] /CropBox [0 0 640 112] /Resources << /XObject << /I0 5 0 R /I1 6 0 R /I2 7 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),stream(bytes(raw),entries+' /BitsPerComponent 4 /Mask [7 9 0 0 15 15]'),stream(raw8,entries+' /BitsPerComponent 8 /Mask [119 153 0 0 255 255]'),stream(bytes(raw),entries+' /BitsPerComponent 4')]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 8\n0000000000 65535 f \n'+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
# Wrong models alter only the subject; explicit controls stay literal.
models={}
ns=[c for row in rows for rgb in row for c in rgb]
swapped=[]
for row in rows:
 n=[c for rgb in row for c in rgb]+[0];v=[]
 for i in range(0,len(n),2):v.extend([n[i+1],n[i]])
 swapped.append([tuple(v[i:i+3]) for i in range(0,21,3)])
for name,mm in [('decoded-values',[[False]*7 for _ in range(2)]),('raw-byte-thresholds',[[119<=r<=153 and g==0 and b==255 for r,g,b in row] for row in rows]),('component-union',[[7<=r<=9 or g==0 or b==15 for r,g,b in row] for row in rows]),('reversed-nibble-order',[[7<=r<=9 and g==0 and b==15 for r,g,b in row] for row in swapped])]:
 wrong=sum(mm[r][c]!=masked[r][c] for r in range(2) for c in range(7))*144
 assert wrong>0;models[name]=dict(wrong72=wrong,wrong144=wrong*4)
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'PackedRgbFourColorKeyTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='packed-rgb4-colorkey-predecode',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,raw4_hex=bytes(raw).hex(),raw4_sha256=H(raw),raw8_sha256=H(raw8),rows=rows,literal_masked=masked,key=key,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),len(raw),len(raw8),len(raw)],wrong_models=models,scope='Packed RGB4 key predicate before Decode; no new generic key/decoder coverage'))}
for n,b in outputs.items():
 f=P/n
 if f.exists():assert f.read_bytes()==b,n
 else:f.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),visits72=visits,guards=len(regions),wrong_models=models),indent=2))
