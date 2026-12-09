# SPDX-License-Identifier: MIT
"""Original bounded LZW clear/rebind raster; replay exact frozen authored inputs."""
from pathlib import Path
import json,base64,hashlib
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
M=json.loads((P/'model-proof.json').read_text())
expected=bytes([0,255,0,255,255,0,255,0])
codes=[256,0,255,258,256,255,0,258,257]
literal=[256,0,255,0,255,255,0,255,0,257]
def pack(v):
    bits=''.join(format(c,'09b') for c in v)
    assert all(0<=c<512 for c in v)
    bits+='0'*((-len(bits))%8)
    return bytes(int(bits[n:n+8],2) for n in range(0,len(bits),8))
def decode(v):
    table={};last=None;next_code=258;out=bytearray();trace=[]
    for i,c in enumerate(v):
        if c==256:
            table={n:bytes([n]) for n in range(256)}
            next_code=258;last=None
            continue
        if c==257:break
        item=table.get(c)
        if item is None:
            assert last is not None and c==next_code
            item=last+last[:1]
        out.extend(item)
        if last is not None:
            table[next_code]=last+item[:1]
            if next_code==258:trace.append(table[next_code])
            next_code+=1
        last=item
    assert trace==[b'\0\xff',b'\xff\0'] if v==codes else True
    return bytes(out)
a,b=pack(codes),pack(literal)
assert a==bytes([128,0,31,240,40,3,252,1,2,128,128])
assert decode(codes)==expected and decode(literal)==expected
# Independent high-order bit reader checks the bytes, code sequence and EOD padding.
for enc,v in [(a,codes),(b,literal)]:
    bitstring=''.join(format(x,'08b') for x in enc)
    assert [int(bitstring[k:k+9],2) for k in range(0,9*len(v),9)]==v
    assert set(bitstring[9*len(v):])<=set('0')
W,HT=640,128
bases=[16,176,336,496]
content='0 g\n'
for i,name in enumerate(['Reset','Literal','Raw']):
    content+=f'q 128 0 0 64 {bases[i]} 32 cm /{name} Do Q\n'
for k in [0,2,5,7]:
    content+=f'{bases[3]+k*16} 32 16 64 re f\n'
content+='16 112 24 8 re f\n'
def stream(s,extra=''):
    return f'<< {extra} /Length {len(s)} >>\nstream\n'.encode()+s+b'\nendstream'
image='/Type /XObject /Subtype /Image /Width 8 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false'
objects=[
b'<< /Type /Catalog /Pages 2 0 R >>',
b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 128] /CropBox [0 0 640 128] /Resources << /XObject << /Reset 5 0 R /Literal 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>',
stream(content.encode()),stream(a,image+' /Filter /LZWDecode'),
stream(b,image+' /Filter /LZWDecode'),stream(expected,image)]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):
    offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
xref=len(pdf)
pdf+=b'xref\n0 8\n0000000000 65535 f \n'
pdf+=b''.join(f'{x:010} 00000 n \n'.encode() for x in offsets)
pdf+=f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
assert H(pdf)=='b9f7a903e381829ae8d1347c0f507d3d7660cbd354b9f2588673a08d62f602d7'
assert offsets==M['xref_offsets'] and xref==M['startxref']
oracle=(P/'oracle.json').read_bytes()
assert H(oracle)=='bcd553cad0af7e7e1d2ef2f3707111feb7b52207ffada8e12b872b5441ddd394'
o=json.loads(oracle)
# Flat controls are independently enumerated from the declared black sample indices.
def rgb(x,y,seq=expected):
    if 16<=x<40 and 112<=y<120:return 0
    for j,base in enumerate(bases):
        k=int((x-base)//16)
        if 0<=k<8 and 32<=y<96:
            return seq[k] if j==0 else expected[k]
    return 255
visits=0
for r in o['regions']:
    x,y,w,h=r['rect']
    assert w>0 and h>0 and 0<=x<x+w<=W and 0<=y<y+h<=HT
    for xx in range(x,x+w):
        for yy in range(y,y+h):
            assert rgb(xx+.5,yy+.5)==r['rgb'][0]
            visits+=1
assert visits==44864 and len(o['regions'])==51
test=(P/'author-template.cs.txt').read_text()
for key,value in {
'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(oracle).decode(),
'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(oracle),'@@VISITS@@':str(visits)}.items():
    test=test.replace(key,value)
assert '@@' not in test
assert H(test.encode())=='794fc8b4fdc5d9124767f2632bcd56af9b8063fc011ef2ad34ca32d8086d5ad6'
manifest=J(dict(schema_version=1,batch='ISO-LZW-MIDSTREAM-CLEAR-RASTER-01',status='Authored in hosted JavaScript; no native validation',cases=[dict(id='lzw-midstream-clear-raster',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=640,height=128,user_unit=1,license='MIT')]))
for name,value in [('original.pdf',pdf),('LzwMidstreamClearImageTests.cs',test.encode()),('manifest.json',manifest)]:
    target=P/name
    if target.exists():assert target.read_bytes()==value,name
    target.write_bytes(value)
print(json.dumps(dict(mode='Authoring/model replay only; not rendering or product validation',pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(test.encode()),guards=51,visits72=44864)))
