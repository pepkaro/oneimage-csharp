# SPDX-License-Identifier: MIT
# Prepared structure check; execute only on approved runtime.
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import IndirectObject,NameObject
import json,hashlib
root=Path(__file__).resolve().parent
pdf=(root/"original.pdf").read_bytes()
assert hashlib.sha256(pdf).hexdigest()=="6b3d0a491e818772b8a574cf2fe6a192f6a7d17f05ab68d3080915ca414dbaa5"
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
p=doc.pages[0];assert list(p.mediabox)==[0,0,384,104] and list(p.cropbox)==[0,0,384,104]
fonts=p["/Resources"]["/Font"]
subject=fonts["/Indirect"];direct=fonts["/Direct"]
a=subject["/Encoding"]["/Differences"];b=direct["/Encoding"]["/Differences"]
assert a[0]==65 and isinstance(a[1],IndirectObject) and a[1].idnum==9 and a[1].get_object()==NameObject("/L") and a[2]==NameObject("/I")
assert b==[65,NameObject("/L"),NameObject("/I")]
for f in [subject,direct]:
 assert f["/Subtype"]=="/Type3" and list(f["/FontBBox"])==[0,0,600,600]
 assert list(f["/FontMatrix"])==[.001,0,0,.001,0,0]
 assert f["/FirstChar"]==65 and f["/LastChar"]==66 and list(f["/Widths"])==[700,700]
 assert f.raw_get("/Widths").idnum==10 and len(f["/Resources"])==0
 assert f["/CharProcs"]["/L"].get_data()==b"700 0 0 0 600 600 d1\n0 0 120 600 re 120 0 480 120 re f"
 assert f["/CharProcs"]["/I"].get_data()==b"700 0 0 0 600 600 d1\n0 480 600 120 re 240 120 120 360 re 0 0 600 120 re f"
assert not p.get("/Annots") and "/StructTreeRoot" not in doc.trailer["/Root"]
(root/"structure-replay.json").write_text(json.dumps(dict(strict_parse=True,pages=1,terminal_name_object=9,terminal_name="/L",complete_code_range=[65,66],source="original MIT Type3 vector streams only"),indent=2)+"\n")
print("Strict structure verified")
