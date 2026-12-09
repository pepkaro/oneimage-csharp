# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
import hashlib,json
root=Path(__file__).resolve().parent
b=(root/"original.pdf").read_bytes()
assert len(b)==1737 and hashlib.sha256(b).hexdigest()=="37baf2fafc408e61b6a03738488a10e3c4b4a8b70d49a15385c3481075d56c8b"
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
p=doc.pages[0];assert list(p.mediabox)==list(p.cropbox)==[0,0,280,176] and "/Annots" not in p
r=p["/Resources"];assert set(r)=={"/XObject"}
images=r["/XObject"];assert set(images)=={"/A","/B","/C","/D"}
rows=[]
for key,bpc,decode,data in [("/A",8,[-1,5],b"!c"),("/B",8,[2,-4],b"!c"),("/C",1,None,b"@"),("/D",1,[1,0],b"@")]:
 d=images[key].get_object()
 assert d["/Subtype"]=="/Image" and d["/ColorSpace"]=="/DeviceGray"
 assert d["/Width"]==2 and d["/Height"]==1 and d["/BitsPerComponent"]==bpc and not d["/Interpolate"].value
 assert "/Filter" not in d and "/Mask" not in d and "/SMask" not in d
 assert (None if "/Decode" not in d else list(d["/Decode"]))==decode
 assert d.get_data()==data and len(data)==(2*bpc+7)//8
 rows.append(dict(image=key,bpc=bpc,decode=decode,raw_hex=data.hex()))
(root/"structure-replay.json").write_text(json.dumps(dict(valid_bounded_original=True,pages=1,objects=8,images=rows,external_assets=False),indent=2)+"\n")
print("Original finite four-image graph and exact sample bounds verified")
