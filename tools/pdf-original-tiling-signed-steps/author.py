# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Original geometry and numeric samples, with no external fixture inputs.
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
W,H=512,128
panels=[("negative-x",16,-24,20),("negative-y",140,24,-20),("positive",264,24,20),("flat",388,24,20)]
objects=[b"",b"",b""]
def add(b):
 objects.append(b.encode("ascii") if isinstance(b,str) else b);return len(objects)
def stream(b,entries=""):
 b=b.encode("ascii") if isinstance(b,str) else b
 return f"<< {entries} /Length {len(b)} >>\nstream\n".encode()+b+b"endstream"
content=["q","0 g 500 8 6 6 re f"]
patterns=[]
for name,x,xstep,ystep in panels[:3]:
 cell="0 g 0 0 4 12 re 4 0 8 4 re f\n"
 n=add(stream(cell,f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 12 12] /XStep {xstep} /YStep {ystep} /Matrix [1 0 0 1 {x} 24] /Resources << >>"))
 patterns.append(f"/{name} {n} 0 R")
 content.append(f"q /Pattern cs /{name} scn {x} 24 96 80 re f Q")
content.append("0 g")
for row in range(4):
 for col in range(4):
  x,y=388+24*col,24+20*row
  content.append(f"{x} {y} 4 12 re {x+4} {y} 8 4 re f")
content.append("Q")
content="\n".join(content)+"\n"
c=add(stream(content))
objects[0]=b"<< /Type /Catalog /Pages 2 0 R >>"
objects[1]=b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>"
objects[2]=f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Resources << /Pattern << {' '.join(patterns)} >> >> /Contents {c} 0 R >>".encode()
pdf=bytearray(b"%PDF-1.7\n% Original MIT signed tiling-step geometry\n");offsets=[]
for i,o in enumerate(objects,1):
 offsets.append(len(pdf));pdf.extend(f"{i} 0 obj\n".encode()+o+b"\nendobj\n")
xref=len(pdf);pdf.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
pdf.extend("".join(f"{n:010d} 00000 n \n" for n in offsets).encode())
pdf.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
(p/"original.pdf").write_bytes(pdf)
regions=[dict(id="page-marker",rect=[502,10,2,2],rgb=[0,0,0])]
for name,x,_,_ in panels:
 for col,row in [(0,0),(3,0),(1,2),(3,3)]:
  for tag,rect,black in [("stem",[1,6,2,4],True),("foot",[6,1,4,2],True),("corner",[7,7,3,3],False),("x-gap",[14,6,2,4],False),("y-gap",[6,14,4,2],False)]:
   a,b,w,h=rect
   regions.append(dict(id=f"{name}/{col}-{row}/{tag}",rect=[x+24*col+a,24+20*row+b,w,h],rgb=[0,0,0] if black else [255,255,255]))
def predicted(x,y,model):
 if 500<=x<506 and 8<=y<14:return True
 for name,origin,dx,dy in panels:
  if origin<=x<origin+96 and 24<=y<104:
   sx=12 if model=="bbox-step" and name=="negative-x" else 24
   sy=12 if model=="bbox-step" and name=="negative-y" else 20
   u,v=(x-origin)%sx,(y-24)%sy
   if model=="reflect" and name=="negative-x" and u<12:u=12-u
   if model=="reflect" and name=="negative-y" and v<12:v=12-v
   return (0<=u<4 and 0<=v<12) or (4<=u<12 and 0<=v<4)
 return False
models={}
for dpi,s in [(72,1),(144,2)]:
 d={}
 for model in ("literal","reflect","bbox-step"):
  visits=wrong=0
  for reg in regions:
   x,y,w,h=reg["rect"];black=reg["rgb"]==[0,0,0]
   for py in range(y*s,(y+h)*s):
    for px in range(x*s,(x+w)*s):
     visits+=1;wrong+=predicted((px+.5)/s,(py+.5)/s,model)!=black
  d[model]=dict(visits=visits,wrong=wrong)
 assert d["literal"]["wrong"]==0 and d["reflect"]["wrong"]>0 and d["bbox-step"]["wrong"]>0
 models[str(dpi)]=d
oracle=dict(id="ISO-TILING-SIGNED-STEPS-01",license="MIT",clause="ISO 32000-1:2008 8.7.3.1 Table 75",width=W,height=H,coordinates="PDF points, bottom-left",regions=regions,modelChecks=models)
(p/"oracle.json").write_text(json.dumps(oracle,indent=2)+"\n")
(p/"manifest.json").write_text(json.dumps(dict(cases=[dict(id=oracle["id"],file="original.pdf",sha256=sha(pdf),dpis=[72,144])]),indent=2)+"\n")
frozen={n:dict(bytes=(p/n).stat().st_size,sha256=sha((p/n).read_bytes()))for n in ("author.py","original.pdf","oracle.json","manifest.json")}
(p/"frozen-before-capture.json").write_text(json.dumps(dict(files=frozen,modelChecks=models,referenceCaptures=0,productExecutions=0),indent=2)+"\n")
print(json.dumps(dict(files=frozen,modelChecks=models,regions=len(regions)),indent=2))
