# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib,re
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text())
assert len(b)==1708 and hashlib.sha256(b).hexdigest()=='54f6a90c4dfb780323cec5b1c5c9087a6d8030a110fecd25a2132c953803349a'
assert b.startswith(b'%PDF-1.7\n')
for n,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{n} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,400,192]
assert set(pg['/Resources'])=={'/Font'} and not any(x in pg for x in ['/Annots','/Rotate','/UserUnit'])
f=pg['/Resources']['/Font']['/F'];assert f['/Subtype']=='/Type3' and list(f['/FontBBox'])==[0,0,1000,1000] and [float(x) for x in f['/FontMatrix']]==[.001,0,0,.001,0,0]
assert f['/FirstChar']==10 and f['/LastChar']==92 and len(f['/Widths'])==83
assert all(int(w)==(1000 if c in [10,13,65,92] else 0) for c,w in enumerate(f['/Widths'],10))
assert list(f['/Encoding']['/Differences'])==[10,'/square',13,'/square',65,'/square',92,'/square'] and not f['/Resources']
assert f['/CharProcs']['/square'].get_data()==b'1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f\n'
data=pg.get_contents().get_data()
for hx in m['subject_literal_hex']:assert bytes.fromhex(hx) in data
ops=ContentStream(pg.get_contents(),d).operations;shown=[list(a) for a,op in ops if op==b'Tj'];assert len(shown)==6 and all(str(a[0])=='AAA' for a in shown)
assert sum(op==b'BT' for a,op in ops)==sum(op==b'ET' for a,op in ops)==6
assert [list(a) for a,op in ops if op==b'Tm']==[[1,0,0,1,x,y] for y in [24,80,136] for x in [16,144]]
assert all(list(a)==['/F',16] for a,op in ops if op==b'Tf') and all(list(a)==[8] for a,op in ops if op==b'Tc')
assert len([op for a,op in ops if op==b're'])==10
print(json.dumps(dict(strict_reader=True,objects=6,streams=2,subjects=3,hex_controls=3,all_six_decoded_strings='414141',font_glyphs=1,source='Structure/semantic decode check, not native render')))
