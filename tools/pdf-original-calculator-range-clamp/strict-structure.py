# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
import hashlib,json
root=Path(__file__).resolve().parent
b=(root/"original.pdf").read_bytes()
assert len(b)==2735 and hashlib.sha256(b).hexdigest()=="c6538923a7f0c5aac48c6d5e3abdf1866b71901b06a3307f4ce8bd8a2d4a6f0a"
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
p=doc.pages[0];assert list(p.mediabox)==list(p.cropbox)==[0,0,368,176] and "/Annots" not in p
r=p["/Resources"];assert set(r)=={"/Shading"}
sh=r["/Shading"];assert set(sh)=={"/SU","/BU","/CU","/SL","/BL","/CL"}
rows=[]
for key,bounds,program in [("/SU",[0,0],b"{ pop 1 }"),("/BU",[0,1],b"{ pop 1 }"),("/SL",[1,1],b"{ pop 0 }"),("/BL",[0,1],b"{ pop 0 }")]:
 d=sh[key].get_object();assert d["/ShadingType"]==2 and d["/ColorSpace"]=="/DeviceGray" and list(d["/Coords"])==[0,0,64,0] and list(d["/Domain"])==[0,1]
 f=d["/Function"].get_object();assert f["/FunctionType"]==4 and list(f["/Domain"])==[0,1] and list(f["/Range"])==bounds and f.get_data()==program
 rows.append({"shading":key,"domain":[0,1],"range":bounds,"program":program.decode()})
for key,v in [("/CU",0),("/CL",1)]:
 d=sh[key].get_object();f=d["/Function"].get_object()
 assert f["/FunctionType"]==2 and list(f["/Domain"])==[0,1] and list(f["/C0"])==[v] and list(f["/C1"])==[v] and f["/N"]==1
(root/"structure-replay.json").write_text(json.dumps({"valid_bounded_original":True,"pages":1,"objects":16,"rows":rows,"independent_type2_controls":2},indent=2)+"\n")
print("Original shallow shading/function graph and finite legal bounds verified")
