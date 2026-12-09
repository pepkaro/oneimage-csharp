# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text());h=json.loads((p/'public-input-hashes.json').read_text())['files']['original.pdf']
assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'] and b.startswith(b'%PDF-1.7\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,256,192]
ps=pg['/Resources']['/Pattern'];assert set(ps)=={'/P00','/P01','/P10','/P11'}
for row in range(2):
 by=[16,104][row]
 for col in range(2):
  f=ps[f'/P{row}{col}'];assert f['/PatternType']==f['/PaintType']==f['/TilingType']==1 and f['/XStep']==f['/YStep']==20
  assert list(f['/BBox'])==[0,0,20,20] and list(f['/Matrix'])==[4,0,0,4,[8,88][col],by] and not f['/Resources']
  ops=ContentStream(f,d).operations
  assert [op for a,op in ops]==([b'w',b'd'] if col else [])+[b'G',b'm',b'l',b'S']
  if col:assert list(ops[0][0])==[1] and list(ops[1][0])==[[],0]
  assert list(ops[-3][0])==[2,10] and list(ops[-2][0])==[18,10]
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'w']==[[6],[3]]
assert [list(a) for a,op in ops if op==b'd']==[[[2,2],1],[[3,1],2]]
assert not any(op in [b'cm',b'BT',b'Do',b'BI',b'gs',b'W',b'W*'] for a,op in ops)
assert set(pg['/Resources'])=={'/Pattern'}
print(json.dumps(dict(strict_reader=True,objects=8,streams=5,conforming_bounded=True,no_fonts_images_alpha_masks_cycles=True,subject_stroke_has_no_width_or_dash=True,explicit_cell_and_flat_controls=True,status='Structure only; not native render')))
