# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream
import hashlib,json
p=Path(__file__).resolve().parent;b=(p/"original.pdf").read_bytes()
assert len(b)==1024 and hashlib.sha256(b).hexdigest()=="efcfb9666fb059f4c7f20bd5894ac896d5f90a83d6bbc56c31ed48a5a29ccbe9"
assert b.startswith(b"%PDF-1.7\n")
d=PdfReader(p/"original.pdf",strict=True);assert len(d.pages)==1
pg=d.pages[0];assert list(pg.mediabox)==list(pg.cropbox)==[0,0,640,160]
assert "/Annots" not in pg and set(pg["/Resources"])=={"/Pattern"}
pat=pg["/Resources"]["/Pattern"]["/P"]
assert pat["/Type"]=="/Pattern" and pat["/PatternType"]==1 and pat["/PaintType"]==1 and pat["/TilingType"]==1
assert list(pat["/BBox"])==[0,0,16,16] and pat["/XStep"]==pat["/YStep"]==16
assert not pat["/Resources"] and "/Matrix" not in pat
assert pat.get_data()==b"/DeviceGray cs 0 sc\n0 0 8 16 re f\n"
ops=ContentStream(pg.get_contents(),d).operations
assert [op for _,op in ops[:13]]==[b"cs",b"scn",b"re",b"f",b"g",b"re",b"f",b"cs",b"scn",b"re",b"f",b"cs",b"sc"]
assert ops[0][0]==["/Pattern"] and ops[1][0]==["/P"]
assert list(ops[4][0])==[0] and list(ops[5][0])==[144,48,96,64]
assert ops[11][0]==["/DeviceGray"] and list(ops[12][0])==[0]
assert sum(op==b"g" for _,op in ops)==1
assert sum(op==b"re" for _,op in ops)==11 and sum(op==b"f" for _,op in ops)==11
print(json.dumps(dict(strict_reader=True,page_count=1,colored_tiling_patterns=1,page_g_shortcuts=1,cell_uses_explicit_cs_sc=True,status="structure only, not a render")))
