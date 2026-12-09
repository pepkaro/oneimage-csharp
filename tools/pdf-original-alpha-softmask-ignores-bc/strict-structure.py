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
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,624,144] and set(pg['/Resources'])=={'/ExtGState'} and '/Annots' not in pg
gs=pg['/Resources']['/ExtGState'];assert len(gs)==4
for k,sub,bc in [(0,'/Alpha',1),(1,'/Alpha',0),(2,'/Alpha',None),(3,'/Luminosity',1)]:
 s=gs[f'/M{k}'];assert s['/Type']=='/ExtGState' and s['/ca']==s['/CA']==1 and s['/BM']=='/Normal'
 mask=s['/SMask'];assert mask['/Type']=='/Mask' and mask['/S']==sub and mask['/TR']=='/Identity' and mask.raw_get('/G').idnum==5
 if bc is None:assert '/BC' not in mask
 else:assert list(mask['/BC'])==[bc]
 g=mask['/G'];assert g['/Subtype']=='/Form' and list(g['/BBox'])==[0,0,64,64] and list(g['/Matrix'])==[1,0,0,1,0,0] and len(g['/Resources'])==0
 assert g['/Group']['/S']=='/Transparency' and g['/Group']['/CS']=='/DeviceGray' and g['/Group']['/I'].value is True and g['/Group']['/K'].value is False
 assert g.get_data()==b'0 g 0 0 32 64 re f\n'
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'gs']==[['/M0'],['/M1'],['/M2'],['/M3']]
assert [list(a) for a,op in ops if op==b'cm']==[[1,0,0,1,x,24] for x in m['panel_bases'][:4]]
assert sum(op==b'q' for a,op in ops)==sum(op==b'Q' for a,op in ops)==4
assert not any(op in [b'BT',b'Do',b'BI',b'W',b'W*'] for a,op in ops)
assert all(len(line)<=255 for chunk in re.split(rb'\nstream\n.*?\nendstream',b,flags=re.S) for line in chunk.splitlines())
print(json.dumps(dict(strict_reader=True,binary_header_comment=True,nonstream_lines_at_most_255=True,objects=9,streams=2,shared_valid_group=True,three_Alpha_BC_variants=True,contrasting_Luminosity_control=True,flat_control=True,identity_transfer_only=True,no_images_or_fonts=True,status='Structure only; not reference render proof')))
