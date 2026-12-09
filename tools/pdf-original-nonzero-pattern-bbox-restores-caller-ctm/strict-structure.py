# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text())
assert len(b)==4609 and hashlib.sha256(b).hexdigest()=='7c0363885067fa02bd0555b7e570dc04f58df11e6c96fbeb29bbb6c1b8e048c8' and b.startswith(b'%PDF-1.7\n')
for n,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{n} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,256,160] and set(pg['/Resources'])=={'/Pattern'}
ps=pg['/Resources']['/Pattern'];assert set(ps)=={'/Subject','/Control'} and ps.raw_get('/Subject').idnum==5 and ps.raw_get('/Control').idnum==6
for name,box,mat,xy in [('Subject',[4,6,20,22],[1,0,0,1,0,0],(4,6)),('Control',[0,0,16,16],[1,0,0,1,4,6],(0,0))]:
 f=ps['/'+name];assert f['/Type']=='/Pattern' and f['/PatternType']==f['/PaintType']==f['/TilingType']==1 and f['/XStep']==f['/YStep']==16
 assert list(f['/BBox'])==box and list(f['/Matrix'])==mat and not f['/Resources']
 ops=ContentStream(f,d).operations;assert [list(a) for a,op in ops if op==b'sc']==[[0,0,0],[1,0,0],[0,1,0],[0,0,1]]
 x,y=xy;assert [list(a) for a,op in ops if op==b're']==[[x,y,8,8],[x+8,y,8,8],[x,y+8,8,8],[x+8,y+8,8,8]]
 assert [op for a,op in ops]==[op for _ in range(4) for op in [b'cs',b'sc',b're',b'f']]
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'scn']==[['/Subject'],['/Control']]
rects=[list(a) for a,op in ops if op==b're'];assert rects[:4]==[[16,64,64,64],[24,32,40,8],[96,64,64,64],[104,32,40,8]]
assert rects[-2:]==[[184,32,40,8],[16,148,24,8]] and len(rects)==87
assert all(176<=r[0]<r[0]+r[2]<=240 and 64<=r[1]<r[1]+r[3]<=128 for r in rects[4:-2])
assert not any(op in [b'q',b'Q',b'cm',b'BT',b'Do',b'BI',b'W',b'W*'] for a,op in ops)
print(json.dumps(dict(strict_reader=True,objects=6,streams=3,nonzero_subject_BBox=True,equivalent_normalized_pattern=True,flat_quadrants=81,bare_markers=3,no_explicit_page_save_restore=True,status='Structure only; not native render')))
