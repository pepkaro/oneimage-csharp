# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib
p=Path(__file__).resolve().parent;m=json.loads((p/'model-proof.json').read_text());f=json.loads((p/'frozen-inputs.json').read_text())
for n,h in f['files'].items():
 b=(p/n).read_bytes();assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'],n
b=(p/'original.pdf').read_bytes();assert b.startswith(b'%PDF-1.7\n') and all(x<128 for x in b)
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n') and max(map(len,b.splitlines()))<=255
r=PdfReader(p/'original.pdf',strict=True);assert len(r.pages)==1;pg=r.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,416,160] and '/Annots' not in pg and set(pg['/Resources'])=={'/Shading'}
ops=ContentStream(pg.get_contents(),r).operations
assert [op for a,op in ops]==[b'q',b'cm',b'sh',b'Q',b'q',b'cm',b'sh',b'Q',b'g',b're',b'f',b'g',b're',b'f']
assert [list(a) for a,op in ops if op==b'cm']==[[1,0,0,1,16,0],[1,0,0,1,152,0]]
assert [list(a) for a,op in ops if op==b'sh']==[['/S'],['/C']]
assert [list(a) for a,op in ops if op==b're']==[[312,24,72,96],[16,144,24,8]]
sh=pg['/Resources']['/Shading'];assert set(sh)=={'/S','/C'}
def decode(q,expected_flags):
 assert q['/ShadingType']==6 and q['/ColorSpace']=='/DeviceGray'
 assert q['/BitsPerCoordinate']==q['/BitsPerComponent']==q['/BitsPerFlag']==8
 assert list(q['/Decode'])==[0,255,0,255,0,1] and q['/Filter']=='/ASCIIHexDecode' and '/Function' not in q and '/BBox' not in q
 data=q.get_data();records=[];pos=0
 for flag in expected_flags:
  assert data[pos]==flag;pos+=1;np=12 if flag==0 else 8;nc=4 if flag==0 else 2
  pts=[list(data[pos+2*i:pos+2*i+2]) for i in range(np)];pos+=np*2
  colors=list(data[pos:pos+nc]);pos+=nc;assert colors==[0]*nc;records.append((flag,pts,colors))
 assert pos==len(data);return data,records
subject,ss=decode(sh['/S'],[0,3]);control,cs=decode(sh['/C'],[0,0])
assert len(subject)==48 and len(control)==58
assert ss[0][1]==cs[0][1]==m['first_patch_points']
assert ss[1][1]==m['continued_supplied_points'] and cs[1][1]==m['explicit_second_patch_points']
implicit=[ss[0][1][i] for i in [9,10,11,0]];assert implicit==m['continued_implicit_points'] and implicit+ss[1][1]==cs[1][1]
assert all(0<=v<=255 for pts in [ss[0][1],ss[1][1],cs[1][1]] for xy in pts for v in xy)
assert m['objects']==6 and m['streams']==3 and m['jacobian_determinants']==[3456,-3456]
out=dict(strict_native_reader=True,ASCII_PDF17=True,objects=6,streams=3,decoded_subject_bytes=48,decoded_control_bytes=58,subject_flags=[0,3],control_flags=[0,0],implicit_previous_point_numbers=[10,11,12,1],complete_first_patches=True,exact_record_consumption=True,valid_8bit_fields=True,Function_absent=True,constant_black=True,no_fold_or_external_resources=True,frozen_inputs_verified=True,scope='Structure and explicit geometry only; not reference or product render')
print(json.dumps(out))
