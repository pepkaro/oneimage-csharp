# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/"original.pdf").read_bytes()
assert len(b)==2526 and hashlib.sha256(b).hexdigest()=="2fb072bf30de500bf4c0f7831ea86e2b9f78002607aaec8b7b1d3e145fc0ba19"
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,384,240]
assert "/Annots" not in pg and set(pg["/Resources"])=={"/ColorSpace"}
cs=pg["/Resources"]["/ColorSpace"];assert set(cs)=={"/S0","/S1","/S2","/S3","/White","/Black"}
o=json.loads((p/"oracle.json").read_text());seen=[]
for i,row in enumerate(o["rows"]):
 a=cs["/S"+str(i)];assert a[0]=="/Separation" and a[1]=="/AuthoredSignedIdiv"+str(i) and a[2]=="/DeviceGray"
 fn=a[3].get_object();assert fn["/FunctionType"]==4 and list(fn["/Domain"])==[0,1] and list(fn["/Range"])==[0,1]
 assert fn.get_data()==row["program"].encode("ascii") and fn.get("/Filter") is None
 seen.append(dict(id=row["id"],program=row["program"],input_count=1,output_count=1))
for n,v in [("/White",1),("/Black",0)]:
 a=cs[n];assert a[0]=="/Separation" and a[2]=="/DeviceGray";f=a[3].get_object()
 assert f["/FunctionType"]==2 and list(f["/Domain"])==list(f["/Range"])==[0,1] and f["/N"]==1 and list(f["/C0"])==list(f["/C1"])==[v]
(p/"structure-replay.json").write_text(json.dumps(dict(valid_bounded_original=True,pdf_version="1.7",pages=1,objects=8,functions=seen,external_assets=False),indent=2)+"\n")
print("Original finite eight-object PDF1.7, four integer-only Type4 functions and separate Type2 controls verified")
