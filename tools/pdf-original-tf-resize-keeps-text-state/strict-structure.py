# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes()
assert len(b)==1353 and hashlib.sha256(b).hexdigest()=='5ca1ebea2dc37303ca1a5299c643a28ac63852c103dd496318763a91d438d1e6'
assert b.startswith(b'%PDF-1.7\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,384,128]
assert '/Annots' not in pg and '/Rotate' not in pg and '/UserUnit' not in pg and set(pg['/Resources'])=={'/Font'}
fonts=pg['/Resources']['/Font'];assert set(fonts)=={'/F'};f=fonts['/F']
assert f['/Type']=='/Font' and f['/Subtype']=='/Type3' and list(f['/FontBBox'])==[0,0,1000,1000]
assert [float(x) for x in f['/FontMatrix']]==[.001,0,0,.001,0,0] and f['/FirstChar']==f['/LastChar']==65 and list(f['/Widths'])==[1000]
assert not f['/Resources'] and list(f['/Encoding']['/Differences'])==[65,'/square'] and set(f['/CharProcs'])=={'/square'}
g=f['/CharProcs']['/square'];assert g.get_data()==b'1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f\n'
ops=ContentStream(pg.get_contents(),d).operations
subject=[b'BT',b'Tf',b'Tc',b'Tw',b'Tz',b'Ts',b'Tr',b'Tm',b'Tj',b'Tf',b'Tj',b'Tf',b'Tj',b'ET']
control=[b'BT',b'Tf',b'Tc',b'Tw',b'Tz',b'Ts',b'Tr',b'Tm',b'Tj',b'ET']
assert [op for _,op in ops]==[b'cs',b'sc']+subject+control*3+[b'cs',b'sc']+[v for _ in range(4) for v in [b're',b'f']]
assert [list(a) for a,op in ops if op==b'Tf']==[['/F',x] for x in [20,40,20,20,40,20]]
assert [list(a) for a,op in ops if op==b'Tc']==[[6],[0],[0],[0]]
assert [list(a) for a,op in ops if op==b'Tm']==[[1,0,0,1,x,32] for x in [16,144,170,216]]
assert sum(op==b'Tj' for _,op in ops)==6
print(json.dumps(dict(strict_reader=True,pages=1,type3_fonts=1,glyphs=1,text_objects=4,subject_sizes=[20,40,20],subject_character_space=6,literal_subject_origins=[16,42,88],status='structure only; not a render')))
