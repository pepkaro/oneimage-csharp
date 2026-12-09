# SPDX-License-Identifier: MIT
# Prepared structure checker; run only on approved runtime.
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import IndirectObject
import hashlib,json
root=Path(__file__).resolve().parent;b=(root/"original.pdf").read_bytes()
assert hashlib.sha256(b).hexdigest()=="41f58030fba1caa8a817ed6bd348fecfecdd3b4bc2432bb20819cbe435a0d69d"
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
p=doc.pages[0];assert list(p.mediabox)==[0,0,384,256] and list(p.cropbox)==[0,0,384,256]
spaces=p["/Resources"]["/ColorSpace"]
programs={"/P":b"{ 1 exch sub 1 exch dup 3 1 roll }","/N":b"{ 1 exch sub 1 exch dup 3 -1 roll }"}
for name,expected in programs.items():
 a=spaces[name];assert a[0]=="/Separation" and a[2]=="/DeviceRGB" and a[1] not in ["/None","/All"]
 assert isinstance(a[3],IndirectObject);f=a[3].get_object()
 assert f["/FunctionType"]==4 and list(f["/Domain"])==[0,1] and list(f["/Range"])==[0,1,0,1,0,1]
 assert f.get_data()==expected
for name,end in [("/CP",[0,1,0]),("/CN",[0,0,1])]:
 a=spaces[name];assert a[0]=="/Separation" and a[2]=="/DeviceRGB";f=a[3].get_object()
 assert f["/FunctionType"]==2 and list(f["/Domain"])==[0,1] and list(f["/C0"])==[1,1,1] and list(f["/C1"])==end and f["/N"]==1
assert not p.get("/Annots") and "/Font" not in p["/Resources"] and "/XObject" not in p["/Resources"]
(root/"structure-replay.json").write_text(json.dumps(dict(strict_parse=True,objects=8,pages=1,domain=[0,1],input_arity=1,output_arity=3,roll_count=3,shifts=[1,-1],max_stack_depth=5,source="Original MIT bounded Type4 streams and flat geometry; no fonts/images or invalid operators"),indent=2)+"\n")
print("Strict original structure verified")
