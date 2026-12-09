# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text());fr=json.loads((p/'public-input-hashes.json').read_text())['files']['original.pdf']
assert len(b)==fr['bytes'] and hashlib.sha256(b).hexdigest()==fr['sha256'] and b.startswith(b'%PDF-1.7\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,528,192] and set(pg['/Resources'])=={'/Font'}
font=pg['/Resources']['/Font']['/F'];assert font['/Subtype']=='/Type3'
assert list(font['/FontBBox'])==[0,0,1000,1000] and list(font['/FontMatrix'])==[.001,0,0,.001,0,0]
assert list(font['/Encoding']['/Differences'])==[10,'/lower',13,'/upper',65,'/full']
assert font['/FirstChar']==10 and font['/LastChar']==65
assert list(font['/Widths'])==[1000 if c in [10,13,65] else 0 for c in range(10,66)] and not font['/Resources']
for n,box,rect in [('full',[0,0,1000,1000],[0,0,1000,1000]),('lower',[0,0,1000,500],[0,0,1000,500]),('upper',[0,500,1000,1000],[0,500,1000,500])]:
 ops=ContentStream(font['/CharProcs']['/'+n],d).operations;assert [op for a,op in ops]==[b'd1',b're',b'f'];assert list(ops[0][0])==[1000,0]+box and list(ops[1][0])==rect
raw=pg.get_contents().get_data()
for token in [b'<4 1 0 A 4 1>',b'<4\t1\t0\fA\t4\f1>',b'<4\r1\n0\r\nA\n4\r1>']:assert raw.count(token)==1
for v in m['subject_hex_tokens']:
 token=bytes.fromhex(v);digits=bytes(c for c in token[1:-1] if c not in [0,9,10,12,13,32]);assert len(digits)==6 and bytes.fromhex(digits.decode())==b'A\nA'
assert raw.count(b'<410A41>')==3 and raw.count(b'<410D41>')==3
ops=ContentStream(pg.get_contents(),d).operations
tokens=[bytes(a[0].original_bytes) for a,op in ops if op==b'Tj']
assert tokens==[v for _ in range(3) for v in [b'A\nA',b'A\nA',b'A\rA']]
assert not any(op in [b'BI',b'Do',b'gs',b'W',b'W*'] for a,op in ops)
print(json.dumps(dict(strict_reader=True,objects=8,streams=4,legal_complete_hex_pairs=True,whitespace_inside_pairs_ignored=True,pypdf_raw_literal_hex=[x.hex() for x in tokens],parser_check_separate_from_rendering=True,spec_expected_hex='410a41',distinct_hex_CR_control='410d41',original_Type3_glyphs=3,no_external_assets=True,status='Structural/parser control only; not native raster proof')))
