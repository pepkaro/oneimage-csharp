# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib,base64
p=Path(__file__).resolve().parent;m=json.loads((p/'model-proof.json').read_text());f=json.loads((p/'frozen-inputs.json').read_text())
for n,h in f['files'].items():
 b=(p/n).read_bytes();assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'],n
b=(p/'original.pdf').read_bytes();assert b.startswith(b'%PDF-1.7\n') and all(x<128 for x in b) and max(map(len,b.splitlines()))<=255
for i,o in enumerate(m['xref_offsets'],1):assert b[o:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
r=PdfReader(p/'original.pdf',strict=True);assert len(r.pages)==1;pg=r.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,544,144] and '/Annots' not in pg and set(pg['/Resources'])=={'/XObject'}
ops=ContentStream(pg.get_contents(),r).operations
expected=[b'q',b'cm',b'INLINE IMAGE',b'Q',b'g',b're',b'f']*2+[b'q',b'cm',b'Do',b'Q',b'g',b're',b'f']*2+[b'g']+[b're',b'f']*8+[b'g',b're',b'f',b'g',b're',b'f']
assert [op for a,op in ops]==expected
assert [list(a) for a,op in ops if op==b'cm']==[[64,0,0,64,x,32] for x in [24,128,232,336]]
images=[a for a,op in ops if op==b'INLINE IMAGE'];assert len(images)==2
keys=[['/W','/H','/BPC','/CS','/F','/I'],['/Width','/Height','/BitsPerComponent','/ColorSpace','/Filter','/Interpolate']]
for i,a in enumerate(images):
 d=a['settings'];k=keys[i];assert set(d)==set(k) and [d[x] for x in k[:3]]==[4,4,8]
 assert d[k[3]]==['/G','/DeviceGray'][i] and d[k[4]]==['/A85','/ASCII85Decode'][i] and d[k[5]].value is False
 data=a['data'];assert data==m['ascii85'].encode() and len(data)==22 and data.endswith(b'~>') and b'EI' not in data
 assert base64.a85decode(data[:-2])==bytes(m['samples_top_down']) and len(base64.a85decode(data[:-2]))==16
 assert len(data)<4096 and len(data[:-2])==20
xobj=pg['/Resources']['/XObject'];assert set(xobj)=={'/Enc','/Raw'}
for name,filter_name in [('/Enc','/ASCII85Decode'),('/Raw','/ASCIIHexDecode')]:
 d=xobj[name];assert d['/Type']=='/XObject' and d['/Subtype']=='/Image' and d['/Width']==d['/Height']==4 and d['/BitsPerComponent']==8
 assert d['/ColorSpace']=='/DeviceGray' and d['/Filter']==filter_name and d['/Interpolate'].value is False and d.get_data()==bytes(m['samples_top_down'])
 assert '/Mask' not in d and '/SMask' not in d
rects=[list(a) for a,op in ops if op==b're']
assert rects==[[x,112,64,8] for x in [24,128,232,336]]+[[440+x,y,16,16] for x,y in m['flat_black_cells']]+[[440,112,64,8],[4,128,16,8]]
assert m['objects']==6 and m['streams']==3 and m['inline_count']==2
out=dict(strict_native_reader=True,ASCII_PDF17=True,objects=6,streams=3,inline_images=2,each_decoded_bytes=16,each_ascii85_bytes=22,complete_groups=4,partial_groups=0,embedded_EI=False,allowed_inline_keys_only=True,nonnested=True,ordinary_following_paint=True,default_DeviceGray_endpoints=True,frozen_inputs_verified=True,scope='Structure and ordinary sample identity; not reference/product render or scanner-ambiguity test')
print(json.dumps(out))
