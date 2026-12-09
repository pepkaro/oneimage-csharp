# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,re
from pypdf import PdfReader
from pypdf.generic import ContentStream
P=Path(__file__).resolve().parent;b=(P/'original.pdf').read_bytes();m=json.loads((P/'model-proof.json').read_text());h=json.loads((P/'public-input-hashes.json').read_text())['files']['original.pdf']
assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'];assert b.startswith(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
assert all(len(line)<=255 for chunk in re.split(rb'\nstream\n.*?\nendstream',b,flags=re.S) for line in chunk.splitlines())
d=PdfReader(P/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,640,128]
f=pg['/Resources']['/Font']['/F'];assert f['/Subtype']=='/Type3' and list(f['/FontBBox'])==[0,0,800,1000] and list(f['/FontMatrix'])==[.001,0,0,.001,0,0]
assert f['/FirstChar']==7 and f['/LastChar']==90 and list(f['/Widths'])==[1200]*84 and not f['/Resources'];assert len(f['/CharProcs'])==7
for name,g in f['/CharProcs'].items():
 code=int(name[2:]);ops=ContentStream(g,d).operations
 assert list(ops[0][0])==[1200,0,0,0,800,1000] and ops[0][1]==b'd1'
 assert [op for a,op in ops[1:]]==[x for _ in m['glyph_shapes'][str(code)] for x in [b're',b'f']]
 assert [list(a) for a,op in ops if op==b're']==[[v*50 for v in rr] for rr in m['glyph_shapes'][str(code)]]
ops=ContentStream(pg.get_contents(),d).operations;strings=[a[0].original_bytes for a,op in ops if op==b'Tj']
assert [x.hex() for x in strings]==['075a215a41324237']*2
assert pg.get_contents().get_data().count(bytes.fromhex(m['literal_token_hex']))==1
assert [op for a,op in ops].count(b'BT')==[op for a,op in ops].count(b'ET')==2
assert not any(op in [b'gs',b'W',b'W*',b'BI',b'TJ'] for a,op in ops)
print(json.dumps(dict(strict_reader=True,objects=12,streams=8,binary_marker=True,short_nonstream_lines=True,literal_and_hex_decoded_hex=[x.hex() for x in strings],glyphs=7,valid_bounded_octal=True,structural_only=True)))
