# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json,math
p=Path(__file__).resolve().parent;b=(p/"original.pdf").read_bytes()
assert len(b)==978 and hashlib.sha256(b).hexdigest()=="909e8c20d77f810dc012ca111e15e36560c8f469dedcaefef32315f39c472c62"
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,416,112]
assert not pg["/Resources"] and "/Annots" not in pg
stream=pg["/Contents"];assert stream.get("/Filter") is None and len(stream.get_data())==456
ops=ContentStream(stream,d).operations
allowed={b"q",b"Q",b"g",b"rg",b"G",b"w",b"J",b"j",b"M",b"d",b"m",b"l",b"h",b"S",b"re",b"f"}
for operands,operator in ops:
 assert operator in allowed
 def check(x):
  if isinstance(x,list):
   for a in x:check(a)
  else:assert math.isfinite(float(x)) and abs(float(x))<=416
 for v in operands:check(v)
closes=[i for i,(_,op) in enumerate(ops) if op==b"h"];assert len(closes)==2
i,j=closes
assert ops[i+1][1]==b"l" and list(ops[i+1][0])==[100,30] and ops[i+2][1]==b"S"
assert ops[j+1][1]==b"m" and list(ops[j+1][0])==[156,30] and ops[j+2][1]==b"l" and list(ops[j+2][0])==[236,30]
assert b.count(b"\nendobj\n")==4
out=dict(valid_bounded_original=True,pdf_version="1.7",pages=1,objects=4,operators=len(ops),postclose_subject_endpoint=[100,30],explicit_move_control=[156,30],resources=[],annotations=False,external_assets=False)
(p/"structure-replay.json").write_text(json.dumps(out,indent=2)+"\n");print(json.dumps(out))
