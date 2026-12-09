# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json,hashlib,re
p=Path(__file__).resolve().parent;b=(p/'original.pdf').read_bytes();m=json.loads((p/'model-proof.json').read_text());f=json.loads((p/'frozen-inputs.json').read_text())
for n,h in f['files'].items():
 d=(p/n).read_bytes();assert len(d)==h['bytes'] and hashlib.sha256(d).hexdigest()==h['sha256'],n
assert b.startswith(b'%PDF-1.7\n') and all(x<128 for x in b)
for i,off in enumerate(m['xref_offsets'],1):assert b[off:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
r=PdfReader(p/'original.pdf',strict=True);assert len(r.pages)==1;pg=r.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,416,160] and len(pg['/Resources'])==0 and '/Annots' not in pg
stream=pg.get_contents().get_data();assert len(stream)==m['stream_length'];ops=ContentStream(pg.get_contents(),r).operations
assert [op for a,op in ops]==[b'q',b'cm',b'G',b'w',b'J',b'j',b'M',b'd',b'BX',b'w',b'm',b'l',b'S',b'EX',b'm',b'l',b'S',b'Q',b'q',b'cm',b'G',b'w',b'J',b'j',b'M',b'd',b'm',b'l',b'S',b'm',b'l',b'S',b'Q',b'g',b're',b'f',b're',b'f',b'g',b're',b'f']
assert [list(a) for a,op in ops if op==b'w']==[[4],[12],[12]]
assert [list(a) for a,op in ops if op==b'cm']==[[1,0,0,1,16,0],[1,0,0,1,152,0]]
assert [list(a) for a,op in ops if op==b'm']==[[0,104],[0,56],[0,104],[0,56]]
assert [list(a) for a,op in ops if op==b'l']==[[96,104],[96,56],[96,104],[96,56]]
assert [list(a) for a,op in ops if op==b're']==[[288,98,96,12],[288,50,96,12],[16,144,24,8]]
assert all(list(a)==[[],0] for a,op in ops if op==b'd')
q=compat=0;path_open=False;stroke_width=None;inside_widths=[];outside_widths=[]
for a,op in ops:
 if op==b'q':assert not path_open;q+=1
 if op==b'Q':assert not path_open and compat==0;q-=1
 if op==b'BX':assert q==1 and not path_open;compat+=1
 if op==b'EX':assert q==1 and not path_open and compat==1;compat-=1
 if op==b'w':stroke_width=int(a[0])
 if op==b'm':assert not path_open;path_open=True
 if op==b'S':
  assert path_open and stroke_width==12;path_open=False
  (inside_widths if compat else outside_widths).append(stroke_width)
assert q==compat==0 and not path_open and inside_widths==[12] and outside_widths==[12,12,12]
assert max(map(len,b.splitlines()))<=255 and m['objects']==4 and m['streams']==1
out=dict(strict_native_reader=True,ASCII_PDF17=True,objects=4,streams=1,complete_resources=True,known_operators_only=True,properly_nested_compatibility_and_qQ=True,all_paths_complete_at_compatibility_boundaries=True,inside_stroke_widths=inside_widths,outside_stroke_widths=outside_widths,no_fonts_images_transparency_or_unknown_operators=True,frozen_input_hashes_verified=True,scope='Native structure and literal sequence only, not reference qualification')
print(json.dumps(out))
