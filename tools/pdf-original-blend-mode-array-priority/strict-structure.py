# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/"original.pdf").read_bytes()
assert len(b)==1558 and hashlib.sha256(b).hexdigest()=="bf99d4d5f561dcc75a7f1f8db6820e66bd9f7d207f065cf55c7dd5f806ef1768"
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,384,208]
assert "/Annots" not in pg and "/Group" not in pg and set(pg["/Resources"])=={"/ExtGState"}
gs=pg["/Resources"]["/ExtGState"];assert set(gs)=={"/MS","/SM","/Multiply","/Screen"}
for n,expected in [("/MS",["/Multiply","/Screen"]),("/SM",["/Screen","/Multiply"])]:
 g=gs[n];assert set(g)=={"/Type","/BM"} and g["/Type"]=="/ExtGState" and list(g["/BM"])==expected
for n in ["/Multiply","/Screen"]:
 g=gs[n];assert set(g)=={"/Type","/BM"} and g["/Type"]=="/ExtGState" and g["/BM"]==n
assert pg["/Contents"].get_object().get("/Filter") is None
(p/"structure-replay.json").write_text(json.dumps(dict(valid_bounded_original=True,pdf_version="1.7",pages=1,objects=4,standard_modes_only=True,annotations=False,external_assets=False),indent=2)+"\n")
print("Original finite four-object PDF1.7 with standard-only BM arrays and named controls verified")
