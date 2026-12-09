# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
import hashlib,json
root=Path(__file__).resolve().parent
b=(root/"original.pdf").read_bytes()
assert len(b)==1424 and hashlib.sha256(b).hexdigest()=="27a9c33d0bfb4bbf85c9f0fe6e0a9d7b777da4e9771d9ab6e877a17bb921ceac"
assert b.startswith(b"%PDF-1.7\n")
doc=PdfReader(root/"original.pdf",strict=True);assert len(doc.pages)==1
p=doc.pages[0];assert list(p.mediabox)==list(p.cropbox)==[0,0,456,128]
assert len(p["/Resources"])==0 and len(p["/Annots"])==3
rows=[]
for ref,x,bs,legacy in zip(p["/Annots"],[16,104,192],[12,12,None],[4,None,4]):
 d=ref.get_object();assert d["/Type"]=="/Annot" and d["/Subtype"]=="/Square" and d["/F"]==4
 assert list(d["/Rect"])==[x,40,x+64,88] and list(d["/C"])==[0] and list(d["/RD"])==[0,0,0,0]
 assert "/AP" not in d and "/IC" not in d and "/BE" not in d and "/OC" not in d
 assert d["/P"].get_object()==p
 if bs is None:assert "/BS" not in d
 else:
  a=d["/BS"];assert a["/Type"]=="/Border" and a["/W"]==bs and a["/S"]=="/S" and "/D" not in a
 assert (None if "/Border" not in d else list(d["/Border"]))==(None if legacy is None else [0,0,legacy])
 rows.append(dict(rect=[x,40,x+64,88],bs_width=bs,legacy_border_width=legacy,normal_appearance="generated from legal PDF1.7 entries"))
(root/"structure-replay.json").write_text(json.dumps(dict(valid_bounded_original=True,pdf_version="1.7",pages=1,objects=7,annotations=rows,external_assets=False),indent=2)+"\n")
print("Original finite seven-object PDF1.7 Square graph and style dictionaries verified")
