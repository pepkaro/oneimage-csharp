# SPDX-License-Identifier: MIT
# Must run on approved pinned runtime before rendering.
from pathlib import Path
import hashlib,json,re
from pypdf import PdfReader
root=Path(__file__).resolve().parent
pdf=(root/"original.pdf").read_bytes()
m=json.loads((root/"manifest.json").read_text());assert hashlib.sha256(pdf).hexdigest()==m["sha256"]
r=PdfReader(root/"original.pdf",strict=True);assert len(r.pages)==2
for i,p in enumerate(r.pages):
 assert list(p.mediabox)==[0,0,292,120] and list(p.cropbox)==[0,0,292,120]
 res=p["/Resources"];font=res["/Font"].raw_get("/F1")
 assert font.idnum==7
 f=font.get_object();assert f["/Subtype"]=="/Type3"
 assert list(f["/FontBBox"])==[0,0,600,400] and list(f["/Widths"])==[700]
 proc=f["/CharProcs"].raw_get("/ownedTile");assert proc.idnum==8
 assert proc.get_object().get_data()==b"700 0 d0\nq 600 0 0 400 0 0 cm /Tile Do Q"
 tile=f["/Resources"]["/XObject"].raw_get("/Tile");direct=res["/XObject"].raw_get("/DirectTile")
 assert tile.idnum==direct.idnum==9
 assert "/Tile" not in res["/XObject"] # no page fallback supplies the glyph name
 image=tile.get_object()
 assert image["/Width"]==3 and image["/Height"]==2 and image["/BitsPerComponent"]==8
 assert image["/ColorSpace"]=="/DeviceRGB" and image["/Interpolate"]==False
 assert image.get_data()==bytes.fromhex("ff000000ff000000ffffffff000000ffff00")
 assert not p.get("/Annots")
out=dict(input_sha256=m["sha256"],strict_parse=True,pages=2,shared_font_object=7,shared_charproc_object=8,shared_image_object=9,fully_authored=True,scope="Structure only; no render result")
(root/"structure-replay.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out))
