# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib
p=Path(__file__).resolve().parent;m=json.loads((p/'model-proof.json').read_text());f=json.loads((p/'frozen-inputs.json').read_text())
for n,h in f['files'].items():
 b=(p/n).read_bytes();assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'],n
b=(p/'original.pdf').read_bytes();assert b.startswith(b'%PDF-1.7\n') and all(x<128 for x in b) and max(map(len,b.splitlines()))<=255
for i,o in enumerate(m['xref_offsets'],1):assert b[o:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
r=PdfReader(p/'original.pdf',strict=True);assert len(r.pages)==1 and r.trailer['/Size']==7;pg=r.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,512,128] and '/Annots' not in pg and set(pg['/Resources'])=={'/Font'}
font=pg['/Resources']['/Font']['/F'];assert font['/Type']=='/Font' and font['/Subtype']=='/Type3'
assert list(font['/FontBBox'])==[0,0,400,200] and list(map(float,font['/FontMatrix']))==[.001,0,0,.001,0,0]
assert set(font['/Resources'])==set() and list(font['/Widths'])==[600] and font['/FirstChar']==font['/LastChar']==65
assert list(font['/Encoding']['/Differences'])==[65,'/A'] and set(font['/CharProcs'])=={'/A'}
glyph=ContentStream(font['/CharProcs']['/A'],r).operations;assert [(list(a),op) for a,op in glyph]==[([600,0,0,0,400,200],b'd1'),([0,0,400,200],b're'),([],b'f')]
ops=ContentStream(pg.get_contents(),r).operations
assert set(op for a,op in ops)=={b'g',b'BT',b'Tf',b'Tc',b'Tw',b'Tz',b'Tr',b'Ts',b'Tm',b'Tj',b'ET',b're',b'f'}
assert [list(a) for a,op in ops if op==b'Tm']==[[0,1,-1,0,88,24],[0,1,-1,0,204,24],[0,1,-1,0,204,48],[0,1,-1,0,216,72],[0,1,-1,0,344,24]]
assert [list(a) for a,op in ops if op==b'Ts']==[[12],[0],[0],[0]]
assert [list(a) for a,op in ops if op==b're']==[[452,24,8,16],[452,48,8,16],[464,72,8,16],[8,112,16,8]]
assert [str(a[0]) for a,op in ops if op==b'Tj']==['AA','A','A','A','A','AAA']
assert all(list(a)==['/F',40] for a,op in ops if op==b'Tf') and all(list(a)==[0] for a,op in ops if op in [b'g',b'Tc',b'Tw',b'Tr'])
depth=0
for a,op in ops:
 if op==b'BT':assert depth==0;depth=1
 if op==b'ET':assert depth==1;depth=0
 if op in [b'Tf',b'Tc',b'Tw',b'Tz',b'Tr',b'Ts',b'Tm',b'Tj']:assert depth==1
assert depth==0 and sum(op==b'BT' for a,op in ops)==3
print(json.dumps(dict(strict_native_reader=True,ASCII_PDF17=True,objects=6,streams=2,one_new_Type3_glyph=True,complete_font_entries=True,correct_d1_width_bbox=True,ordinary_text_sequence=True,frozen_inputs_verified=True,scope='Structure only; not reference or product rendering')))
