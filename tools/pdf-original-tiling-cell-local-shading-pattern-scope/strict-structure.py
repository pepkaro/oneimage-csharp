# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream,IndirectObject
import json,hashlib
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text())
assert len(b)==2356 and hashlib.sha256(b).hexdigest()=='e23c27c6837205705f2ff33db05e803d6e5b17d35a98127b7416ba26c445f7a8' and b.startswith(b'%PDF-1.7\n')
for n,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{n} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,656,128] and set(pg['/Resources'])=={'/Pattern'}
patterns=pg['/Resources']['/Pattern'];assert set(patterns)=={'/Sh0','/OuterA','/OuterB'}
for name,obj in [('Sh0',7),('OuterA',5),('OuterB',6)]:assert patterns.raw_get('/'+name).idnum==obj
bodies=[]
for name,inner in [('OuterA',8),('OuterB',9)]:
 x=patterns['/'+name];assert x['/Type']=='/Pattern' and x['/PatternType']==x['/PaintType']==x['/TilingType']==1
 assert list(x['/BBox'])==[0,0,16,16] and x['/XStep']==x['/YStep']==16 and list(x['/Matrix'])==[1,0,0,1,0,0]
 assert set(x['/Resources'])=={'/Pattern'} and set(x['/Resources']['/Pattern'])=={'/Sh0'}
 ref=x['/Resources']['/Pattern'].raw_get('/Sh0');assert isinstance(ref,IndirectObject) and ref.idnum==inner
 bodies.append(x.get_data());i=ref.get_object();assert i['/PatternType']==2 and list(i['/Matrix'])==[1,0,0,1,0,0]
 s=i['/Shading'];f=s['/Function'];assert s['/ShadingType']==2 and s['/ColorSpace']=='/DeviceRGB' and list(s['/Coords'])==[0,0,16,0]
 assert [bool(v.value) for v in s['/Extend']]==[True,True] and f['/FunctionType']==2 and f['/N']==1 and list(f['/Domain'])==[0,1]
 assert list(f['/C0'])==list(f['/C1'])==([1,0,0] if name=='OuterA' else [0,0,1])
assert bodies[0]==bodies[1]==b'/Pattern cs /Sh0 scn 0 0 16 16 re f\n' and hashlib.sha256(bodies[0]).hexdigest()==m['outer_body_sha256']
page_s=patterns['/Sh0']['/Shading'];assert list(page_s['/Function']['/C0'])==list(page_s['/Function']['/C1'])==[0,1,0]
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'scn']==[['/Sh0'],['/OuterA'],['/OuterB'],['/OuterA'],['/Sh0']]
assert sum(op==b're' for a,op in ops)==sum(op==b'f' for a,op in ops)==9
assert not any(op in [b'BT',b'Do',b'BI',b'W',b'W*',b'q',b'Q',b'cm'] for a,op in ops)
print(json.dumps(dict(strict_reader=True,objects=12,streams=3,identical_outer_bodies=True,distinct_complete_local_Pattern_dictionaries=True,nested_shading_patterns=2,page_shading_pattern=1,flat_controls=3,status='Structure only; not native render')))
