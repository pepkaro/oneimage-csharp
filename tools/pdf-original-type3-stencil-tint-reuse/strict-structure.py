# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib,re
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text());h=json.loads((p/'public-input-hashes.json').read_text())['files']['original.pdf']
assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'] and b.startswith(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n')
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
d=PdfReader(p/'original.pdf',strict=True);assert len(d.pages)==1;pg=d.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,400,160] and set(pg['/Resources'])=={'/Font','/XObject'}
f=pg['/Resources']['/Font']['/F'];assert f['/Subtype']=='/Type3' and list(f['/FontBBox'])==[0,0,1000,1000]
assert list(f['/FontMatrix'])==[.001,0,0,.001,0,0] and list(f['/Encoding']['/Differences'])==[65,'/stencilGlyph'] and list(f['/Widths'])==[1000]
assert f['/FirstChar']==f['/LastChar']==65
mask=f['/Resources']['/XObject']['/Stencil'];assert f['/Resources']['/XObject'].raw_get('/Stencil').idnum==pg['/Resources']['/XObject'].raw_get('/DirectMask').idnum==7
assert mask['/Subtype']=='/Image' and mask['/ImageMask'].value is True and mask['/Width']==mask['/Height']==2 and mask['/BitsPerComponent']==1 and list(mask['/Decode'])==[0,1] and mask['/Interpolate'].value is False and '/ColorSpace' not in mask
assert mask.get_data()==bytes([0x40,0x80])
glyph=f['/CharProcs']['/stencilGlyph'];ops=ContentStream(glyph,d).operations
assert [op for a,op in ops]==[b'd1',b'q',b'cm',b'Do',b'Q'] and list(ops[0][0])==[1000,0,0,0,1000,1000]
assert list(ops[2][0])==[1000,0,0,1000,0,0] and list(ops[3][0])==['/Stencil']
ops=ContentStream(pg.get_contents(),d).operations
assert [list(a) for a,op in ops if op==b'Tj']==[['A'],['A'],['A']]
assert [list(a) for a,op in ops if op==b'rg']==[[1,0,0],[0,0,1],[1,0,0],[1,0,0],[1,0,0],[0,0,1],[0,0,1],[1,0,0],[1,0,0]]
assert sum(op==b'BT' for a,op in ops)==sum(op==b'ET' for a,op in ops)==1
assert not any(op in [b'gs',b'W',b'W*',b'BI'] for a,op in ops)
assert all(len(line)<=255 for chunk in re.split(rb'\nstream\n.*?\nendstream',b,flags=re.S) for line in chunk.splitlines())
print(json.dumps(dict(binary_header_comment=True,nonstream_lines_at_most_255=True,strict_reader=True,objects=7,streams=3,uncolored_d1_font_owned_stencil=True,one_glyph_three_Tj_colors=['red','blue','red'],shared_original_mask_bytes='4080',no_glyph_color_operators=True,direct_mask_and_flat_controls=True,status='Structure only; not native raster proof')))
