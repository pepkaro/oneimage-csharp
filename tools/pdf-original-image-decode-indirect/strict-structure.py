# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import IndirectObject
import hashlib,json
root=Path(__file__).resolve().parent
b=(root/"original.pdf").read_bytes()
assert len(b)==1524 and hashlib.sha256(b).hexdigest()=="837ccc57c1612dd1e5e516f745cc6f34d3b8a4cfce918075a462946166027b66"
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
pg=doc.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,336,128] and "/Annots" not in pg
xo=pg["/Resources"]["/XObject"];assert set(xo)=={"/D","/W","/E"}
rows=[]
for key in ["/D","/W","/E"]:
 im=xo[key].get_object()
 assert im["/Subtype"]=="/Image" and im["/ColorSpace"]=="/DeviceGray" and im["/BitsPerComponent"]==1
 assert im["/Width"]==2 and im["/Height"]==1 and im["/Interpolate"].value is False
 assert "/Mask" not in im and "/SMask" not in im and "/Filter" not in im and im.get_data()==b"@"
 raw=im.raw_get("/Decode")
 if key=="/W":assert isinstance(raw,IndirectObject) and raw.idnum==8
 elif key=="/E":assert all(isinstance(v,IndirectObject) for v in raw) and [v.idnum for v in raw]==[9,10]
 else:assert not isinstance(raw,IndirectObject) and all(not isinstance(v,IndirectObject) for v in raw)
 a=raw.get_object();assert len(a)==2
 assert [int(v.get_object()) for v in a]==[1,0]
 rows.append({"image":key,"decode":[1,0],"sample_bits":[0,1],"padding_bits":6})
(root/"structure-replay.json").write_text(json.dumps({"valid_bounded_original":True,"pages":1,"objects":10,"rows":rows},indent=2)+"\n")
print("Original raw image, finite Decode graph and page geometry verified")
