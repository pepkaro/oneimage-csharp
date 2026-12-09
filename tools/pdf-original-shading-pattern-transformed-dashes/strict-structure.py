# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,re
from pypdf import PdfReader
from pypdf.generic import ContentStream
P=Path(__file__).resolve().parent;b=(P/'original.pdf').read_bytes();m=json.loads((P/'model-proof.json').read_text());h=json.loads((P/'public-input-hashes.json').read_text())['files']['original.pdf']
assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'] and b.startswith(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
assert all(len(line)<=255 for chunk in re.split(rb'\nstream\n.*?\nendstream',b,flags=re.S) for line in chunk.splitlines())
d=PdfReader(P/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,448,128]
assert set(pg['/Resources'])=={'/Pattern'};pat=pg['/Resources']['/Pattern']['/P'];assert pat['/PatternType']==2 and list(pat['/Matrix'])==[1,0,0,1,0,0] and '/ExtGState' not in pat
sh=pat['/Shading'];assert sh['/ShadingType']==2 and sh['/ColorSpace']=='/DeviceGray' and list(sh['/Coords'])==[0,0,256,0] and list(sh['/Domain'])==[0,1] and all(x.value is True for x in sh['/Extend']) and '/BBox' not in sh
fn=sh['/Function'];assert fn['/FunctionType']==2 and list(fn['/C0'])==list(fn['/C1'])==[0] and fn['/N']==1 and list(fn['/Domain'])==[0,1]
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'cm']==[[2,0,0,3,16,16],[2,0,0,3,160,16]]
assert [(list(a[0]),a[1]) for a,op in ops if op==b'd']==[([6,4],2),([],0)]*2
assert [list(a) for a,op in ops if op==b'w']==[[6],[6]]
assert [list(a) for a,op in ops if op==b'J']==[[0],[0]]
assert [list(a) for a,op in ops if op==b'CS']==[['/Pattern']] and [list(a) for a,op in ops if op==b'SCN']==[['/P']]
assert [list(a) for a,op in ops if op==b'm']==[[4,10],[4,22]]*2 and [list(a) for a,op in ops if op==b'l']==[[62,10],[10,22]]*2
assert sum(op==b'S' for a,op in ops)==4
active=False
for a,op in ops:
 if op in [b'm',b're']:active=True
 if active:assert op in [b'm',b'l',b're',b'S',b'f'],op
 if op in [b'S',b'f']:active=False
assert not active and not any(op in [b'gs',b'sh',b'W',b'W*',b'BT',b'Do',b'BI'] for a,op in ops)
rects=[list(a) for a,op in ops if op==b're'];assert rects==[[20,112,16,4]]+[[304+lo,37,hi-lo,18] for lo,hi in m['ink_device']]+[[312,73,12,18]]
print(json.dumps(dict(strict_reader=True,objects=6,streams=1,binary_marker=True,short_nonstream_lines=True,pattern_type=2,constant_black=True,caller_ctm=[2,0,0,3],width=6,dash=[6,4],phase=2,legal_object_sequence=True,no_qQ_or_cm_before_bare_marker=True,structural_only=True)))
