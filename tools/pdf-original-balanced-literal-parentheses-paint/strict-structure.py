# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent
b=(p/"original.pdf").read_bytes()
assert len(b)==1906 and hashlib.sha256(b).hexdigest()=="de52da5f05a389dec964e9c07f15465ab4b2c6c6e13ac1e2bfc3d1f0bcfc42ec"
assert b.startswith(b"%PDF-2.0\n")
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,512,192]
assert "/Annots" not in pg and set(pg["/Resources"])=={"/Font"}
font=pg["/Resources"]["/Font"]["/F1"]
assert font["/Subtype"]=="/Type3" and list(font["/FontBBox"])==[0,0,750,1000]
assert [float(v) for v in font["/FontMatrix"]]==[.001,0,0,.001,0,0]
assert font["/FirstChar"]==40 and font["/LastChar"]==88
assert list(font["/Widths"])==[1000]*49 and not font["/Resources"]
diff=font["/Encoding"]["/Differences"];mapping={};code=None
for item in diff:
 if isinstance(item,int):code=item
 else:mapping[code]=str(item);code+=1
assert mapping=={40:"/leftMark",41:"/rightMark",76:"/leftMark",82:"/rightMark",88:"/centerMark"}
assert set(font["/CharProcs"])=={"/leftMark","/centerMark","/rightMark"}
expected={"/leftMark":b"1000 0 0 0 500 1000 d1","/centerMark":b"1000 0 0 0 750 1000 d1","/rightMark":b"1000 0 250 0 750 1000 d1"}
for name,metric in expected.items():
 stream=font["/CharProcs"][name].get_object()
 assert stream.get_data().splitlines()[0]==metric and stream.get("/Filter") is None
ops=ContentStream(pg.get_contents(),d).operations
shown=[]
for args,operator in ops:
 if operator==b"Tj":
  v=args[0]
  shown.append(v.original_bytes if hasattr(v,"original_bytes") else bytes(v))
assert shown==[b"(X)",b"LXR",b"L",b"X",b"R"]
assert sum(op==b"BT" for _,op in ops)==sum(op==b"ET" for _,op in ops)==3
assert b"((X)) Tj" in pg.get_contents().get_data()
print(json.dumps(dict(strict_reader=True,page_count=1,shown_hex=[v.hex() for v in shown],font_assets="authored Type3 only",status="structure only, not a render")))
