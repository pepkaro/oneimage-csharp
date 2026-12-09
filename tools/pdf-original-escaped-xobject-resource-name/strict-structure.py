# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes()
assert len(b)==1163 and hashlib.sha256(b).hexdigest()=='bb7af92611a123c5083d57c6f0475bf8ba5574958e512c51ec9e9592c6c51e79'
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,496,128]
assert '/Annots' not in pg and '/Rotate' not in pg and '/UserUnit' not in pg
assert set(pg['/Resources'])=={'/XObject'}
x=pg['/Resources']['/XObject'];assert set(x)=={'/MarkA','/MarkB'}
assert b'/XObject << /Mark#41 5 0 R /MarkB 6 0 R >>' in b
for name,expected in [('/MarkA',b'0 g\n0 0 16 64 re f\n16 0 48 16 re f\n'),('/MarkB',b'0 g\n48 0 16 64 re f\n0 48 48 16 re f\n')]:
 form=x[name];assert form['/Type']=='/XObject' and form['/Subtype']=='/Form' and form['/FormType']==1
 assert list(form['/BBox'])==[0,0,64,64] and not form['/Resources'] and '/Matrix' not in form and '/Group' not in form
 assert form.get_data()==expected
ops=ContentStream(pg.get_contents(),d).operations
assert [op for _,op in ops]==[b'g']+[v for _ in range(4) for v in [b'q',b'cm',b'Do',b'Q']]+[v for _ in range(5) for v in [b're',b'f']]
assert [args[0] for args,op in ops if op==b'Do']==['/MarkA','/MarkA','/MarkB','/MarkB']
assert b'/MarkA Do' in b and b'/Mark#41 Do' in b and b'/MarkB Do' in b and b'/Mark#42 Do' in b
assert [list(args) for args,op in ops if op==b'cm']==[[1,0,0,1,x,32] for x in [16,96,176,256]]
print(json.dumps(dict(strict_reader=True,page_count=1,form_count=2,invocations=4,decoded_keys=['MarkA','MarkB'],operands=['MarkA','MarkA','MarkB','MarkB'],status='structure only; not a render')))
