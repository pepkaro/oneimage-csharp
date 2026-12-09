# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib,re
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text());h=json.loads((p/'public-input-hashes.json').read_text())['files']['original.pdf'];H=lambda b:hashlib.sha256(b).hexdigest()
assert len(b)==h['bytes'] and H(b)==h['sha256'] and b.startswith(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,416,160] and set(pg['/Resources'])=={'/Font'} and '/Annots' not in pg
f=pg['/Resources']['/Font']['/F'];assert f['/Subtype']=='/Type3' and list(f['/FontBBox'])==[125,125,875,375] and list(f['/FontMatrix'])==[.001,0,0,.001,0,0]
assert f['/FirstChar']==f['/LastChar']==65 and list(f['/Widths'])==[1000] and f.raw_get('/Widths').idnum==7 and list(f['/Encoding']['/Differences'])==[65,'/bar'] and len(f['/Resources'])==0
g=ContentStream(f['/CharProcs']['/bar'],d).operations
assert [op for a,op in g]==[b'd1',b'w',b'J',b'j',b'M',b'd',b'm',b'l',b'S']
assert list(g[0][0])==[1000,0,125,125,875,375] and list(g[1][0])==[250] and list(g[2][0])==[0] and list(g[3][0])==[0] and list(g[4][0])==[10]
assert list(g[5][0][0])==[250,250] and g[5][0][1]==0 and list(g[6][0])==[125,250] and list(g[7][0])==[875,250]
assert not any(op in [b'g',b'G',b'rg',b'RG',b'gs',b'q',b'Q'] for a,op in g)
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'Tj']==[['A'],['A']] and sum(op==b'BT' for a,op in ops)==sum(op==b'ET' for a,op in ops)==2
assert sum(op==b'q' for a,op in ops)==sum(op==b'Q' for a,op in ops)==2
assert [list(a) for a,op in ops if op==b'w']==[[4],[4],[4]]
assert [list(a) for a,op in ops if op==b'm']==[[0,48],[0,48]]
assert not any(op in [b'gs',b'Do',b'BI',b'W',b'W*'] for a,op in ops)
assert all(len(line)<=255 for chunk in re.split(rb'\nstream\n.*?\nendstream',b,flags=re.S) for line in chunk.splitlines())
print(json.dumps(dict(strict_reader=True,binary_header_comment=True,nonstream_lines_at_most_255=True,objects=7,streams=2,complete_glyph_stroke_initialization=True,correct_d1_metrics_and_bbox=True,no_glyph_colour_operators=True,no_explicit_glyph_qQ=True,subject_has_no_postglyph_stroke_reset=True,explicit_reset_and_flat_controls=True,status='Structure only; not reference render proof')))
