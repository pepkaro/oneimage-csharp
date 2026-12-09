# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes()
assert len(b)==2912 and hashlib.sha256(b).hexdigest()=='5eb513ebeb7ccc81218168d4138f9d32ebdeb1d33ada85c83df9b8c47d71d0ab'
assert b.startswith(b'%PDF-1.7\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,656,128]
assert '/Annots' not in pg and '/Rotate' not in pg and '/UserUnit' not in pg
r=pg['/Resources'];assert set(r)=={'/XObject','/Pattern'} and set(r['/XObject'])=={'/A','/B'} and set(r['/Pattern'])=={'/P'}
forms=[r['/XObject']['/A'],r['/XObject']['/B']]
assert forms[0].get_data()==forms[1].get_data()==b'/Pattern cs /P scn\n0 0 64 64 re f\n'
for x,n in zip(forms,[7,8]):
 assert x['/Type']=='/XObject' and x['/Subtype']=='/Form' and x['/FormType']==1 and list(x['/BBox'])==[0,0,64,64]
 assert '/Matrix' not in x and '/Group' not in x and set(x['/Resources'])=={'/Pattern'} and set(x['/Resources']['/Pattern'])=={'/P'}
 assert x['/Resources']['/Pattern'].raw_get('/P').idnum==n
assert r['/Pattern'].raw_get('/P').idnum==9
patterns=[forms[0]['/Resources']['/Pattern']['/P'],forms[1]['/Resources']['/Pattern']['/P'],r['/Pattern']['/P']]
expected=[b'/DeviceGray cs 0 sc\n0 0 8 16 re f\n',b'/DeviceGray cs 0 sc\n0 0 16 8 re f\n',b'/DeviceGray cs 0 sc\n0 0 8 8 re f\n8 8 8 8 re f\n']
for pat,cell in zip(patterns,expected):
 assert pat['/Type']=='/Pattern' and pat['/PatternType']==1 and pat['/PaintType']==1 and pat['/TilingType']==1
 assert list(pat['/BBox'])==[0,0,16,16] and pat['/XStep']==pat['/YStep']==16 and not pat['/Resources'] and '/Matrix' not in pat
 assert pat.get_data()==cell
ops=ContentStream(pg.get_contents(),d).operations
assert [op for _,op in ops]==[b'cs',b'scn',b're',b'f']+[v for _ in range(3) for v in [b'q',b'cm',b'Do',b'Q']]+[b'cs',b'scn',b're',b'f',b'cs',b'sc']+[v for _ in range(65) for v in [b're',b'f']]
assert [args[0] for args,op in ops if op==b'Do']==['/A','/B','/A']
assert [list(args) for args,op in ops if op==b'cm']==[[1,0,0,1,x,32] for x in [96,176,256]]
print(json.dumps(dict(strict_reader=True,pages=1,forms=2,patterns=3,identical_form_content=True,form_pattern_objects=[7,8],page_pattern_object=9,invocation_order=['A','B','A'],status='structure only; not a render')))
