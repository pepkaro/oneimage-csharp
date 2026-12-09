# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/"original.pdf").read_bytes()
assert len(b)==801 and hashlib.sha256(b).hexdigest()=="5f85dd2d68e6943cf757743b01f8c21a4c44761318c47640b0c1069d0689c2bf"
assert b.startswith(b"%PDF-1.7\n")
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,640,160]
assert not pg["/Resources"] and "/Annots" not in pg
ops=ContentStream(pg.get_contents(),d).operations
assert sum(op==b"BMC" for _,op in ops)==sum(op==b"EMC" for _,op in ops)==1
assert next(args for args,op in ops if op==b"BMC")==["/Artifact"]
assert sum(op==b"q" for _,op in ops)==sum(op==b"Q" for _,op in ops)==1
assert sum(op==b"S" for _,op in ops)==6
assert sum(op==b"re" for _,op in ops)==5
depth=0;path_open=False
for args,op in ops:
 if op in [b"BMC",b"EMC"]:
  assert not path_open
  depth+=1 if op==b"BMC" else -1
  assert depth in [0,1]
 if op in [b"m",b"re"]:path_open=True
 if op in [b"S",b"f"]:path_open=False
assert depth==0 and not path_open
assert b"4 w /Artifact BMC 12 w" in pg.get_contents().get_data()
print(json.dumps(dict(strict_reader=True,page_count=1,resources=0,tag="Artifact",balanced_marked_content=True,balanced_q_Q=True,strokes=6,flat_rectangles=5,status="structure only, not a render")))
